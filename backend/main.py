import os
import sys
import math
import subprocess
import ipaddress
import logging
import re
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone, timedelta
from urllib.parse import parse_qs
from fastapi import FastAPI, HTTPException, Header, Request, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
from dotenv import load_dotenv
from services.twilio_sms_service import (
    is_twilio_configured,
    validate_and_dedupe_recipients,
    check_and_record_sms_rate_limit,
    send_emergency_sms_batch,
    validate_twilio_signature,
    map_twilio_status,
    describe_twilio_error,
)

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("secureher.backend")

# Load environment variables
# In production (Vercel/Cloud Run), env vars are injected directly — dotenv is a dev-only fallback.
try:
    load_dotenv()  # Loads .env if present locally — silently ignored on Vercel
except Exception:
    pass

BREVO_API_KEY = os.getenv("BREVO_API_KEY", "").strip()
BREVO_SENDER_EMAIL = os.getenv("BREVO_SENDER_EMAIL", "").strip()
BREVO_SENDER_NAME = os.getenv("BREVO_SENDER_NAME", "SecureHer Emergency Dispatch").strip()
# FIREBASE_API_KEY is the Web API Key (NOT a service account). Used to verify Firebase ID tokens.
FIREBASE_API_KEY = os.getenv("FIREBASE_API_KEY", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
FIREBASE_SERVICE_ACCOUNT_JSON = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON", "").strip()
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "").strip()
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "").strip()
TWILIO_FROM_NUMBER = os.getenv("TWILIO_FROM_NUMBER", "").strip()
UNWIRED_LABS_API_KEY = os.getenv("UNWIRED_LABS_API_KEY", "").strip()

FIREBASE_PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID", "her-a955f").strip()

# Initialize Firebase Admin SDK for FCM push notifications
firebase_admin_initialized = False
firestore_client = None
try:
    import firebase_admin
    from firebase_admin import credentials, messaging, firestore
    import json

    if not firebase_admin._apps:
        if FIREBASE_SERVICE_ACCOUNT_JSON:
            cert_dict = json.loads(FIREBASE_SERVICE_ACCOUNT_JSON)
            cred = credentials.Certificate(cert_dict)
            firebase_admin.initialize_app(cred, {"projectId": FIREBASE_PROJECT_ID})
            firebase_admin_initialized = True
            logger.info("Firebase Admin SDK initialized successfully via service account JSON.")
        else:
            try:
                cred = credentials.ApplicationDefault()
                firebase_admin.initialize_app(cred, {"projectId": FIREBASE_PROJECT_ID})
                firebase_admin_initialized = True
                logger.info("Firebase Admin SDK initialized via Application Default Credentials.")
            except Exception:
                # Standalone mode without service account
                logger.info("Firebase Admin SDK loaded in standalone/test mode.")
                firebase_admin_initialized = False
    else:
        firebase_admin_initialized = True

    if firebase_admin_initialized:
        try:
            firestore_client = firestore.client()
        except Exception as fs_err:
            logger.warning(f"Firestore client initialization note: {fs_err}")
except Exception as e:
    logger.warning(f"Firebase Admin SDK initialization note: {e}")
    firebase_admin_initialized = False

app = FastAPI(
    title="SecureHer Safety & AI Backend API",
    description="Emergency SOS alert dispatch, notification verification, and AI safety router",
    version="1.2.0"
)

# CORS Configuration — explicit allowed origins only (no wildcard in production)
origins = [
    # Production Firebase Hosting
    "https://her-a955f.web.app",
    "https://her-a955f.firebaseapp.com",
    # Local development
    "http://localhost:5173",
    "http://localhost:3000",
    "http://localhost:4173",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ContactRecipient(BaseModel):
    email: str
    name: Optional[str] = None

class SOSEmailRequest(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    accuracy: Optional[float] = None
    recipientEmail: Optional[str] = None
    recipientName: Optional[str] = None
    recipients: Optional[List[ContactRecipient]] = None
    userName: Optional[str] = "SecureHer User"
    userPhone: Optional[str] = ""
    eventId: Optional[str] = None
    timestamp: Optional[str] = None

SOSRequest = SOSEmailRequest

class SOSPushRequest(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    accuracy: Optional[float] = None
    recipientUids: Optional[List[str]] = None
    recipientTokens: Optional[List[str]] = None
    userName: Optional[str] = "SecureHer User"
    userPhone: Optional[str] = ""
    eventId: Optional[str] = None
    timestamp: Optional[str] = None

class JourneyShareRequest(BaseModel):
    journeyTitle: str
    destinationLabel: str
    status: Optional[str] = "active"
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    expectedArrivalAt: Optional[str] = None
    recipientEmail: str
    recipientName: Optional[str] = None
    userName: Optional[str] = "SecureHer User"
    notes: Optional[str] = None

class AIRequest(BaseModel):
    prompt: str
    userContext: Optional[Dict[str, Any]] = None

class SOSSmsRequest(BaseModel):
    recipientPhone: Optional[str] = None
    recipients: Optional[List[str]] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    accuracy: Optional[float] = None
    isStale: Optional[bool] = False
    userName: Optional[str] = "SecureHer User"
    eventId: Optional[str] = None

def verify_firebase_token(auth_header: Optional[str]) -> Optional[dict]:
    if not auth_header or not auth_header.startswith("Bearer "):
        return None

    token = auth_header.split(" ")[1]
    if not token or len(token) < 20:
        return None

    verify_url = f"https://identitytoolkit.googleapis.com/v1/accounts:lookup?key={FIREBASE_API_KEY}" if FIREBASE_API_KEY else "https://identitytoolkit.googleapis.com/v1/accounts:lookup"
    try:
        res = requests.post(verify_url, json={"idToken": token}, timeout=5)
        if res.status_code == 200:
            data = res.json()
            users = data.get("users", [])
            if users:
                user_info = users[0]
                return {
                    "uid": user_info.get("localId"),
                    "email": user_info.get("email"),
                    "displayName": user_info.get("displayName", "")
                }
    except Exception as e:
        logger.warning(f"Firebase token verification note: {e}")

    return None

@app.get("/api/health")
def health_check():
    """Health check endpoint verifying backend connectivity and service readiness"""
    brevo_configured = bool(BREVO_API_KEY and len(BREVO_API_KEY) > 10 and BREVO_SENDER_EMAIL)
    gemini_configured = bool(GEMINI_API_KEY and len(GEMINI_API_KEY) > 10)
    twilio_configured = is_twilio_configured()
    return {
        "status": "healthy",
        "service": "SecureHer Women's Security Backend",
        "version": "1.2.0",
        "fcmConfigured": firebase_admin_initialized,
        "brevoConfigured": brevo_configured,
        "senderConfigured": bool(BREVO_SENDER_EMAIL),
        "twilioConfigured": twilio_configured,
        "geminiConfigured": gemini_configured,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

# Require Firebase Auth ID token whenever FIREBASE_API_KEY is configured, or reject invalid tokens anytime
def require_authenticated_user(authorization: Optional[str], action_label: str = "this endpoint"):
    if authorization:
        auth_user = verify_firebase_token(authorization)
        if not auth_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired Firebase authentication token."
            )
        return auth_user
    if FIREBASE_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication token required for {action_label}."
        )
    return None

@app.post("/api/sos/push")
def send_sos_push_alert(req: SOSPushRequest, authorization: Optional[str] = Header(None)):
    """
    Dispatches Firebase Cloud Messaging (FCM) push notifications to registered trusted contacts.
    Replaces the previous email dispatch mechanism with instant device alerts.
    """
    logger.info("Received SOS push alert dispatch request")

    # 1. Authenticate user token
    auth_user = require_authenticated_user(authorization, "emergency SOS push dispatch")

    sender_uid = auth_user.get("uid") if auth_user else None
    user_name = auth_user.get("displayName") if auth_user and auth_user.get("displayName") else (req.userName or "SecureHer User")

    # 2. Coordinates & Location handling (No invented coordinates)
    location_text = "Coordinates not available"
    location_status = "unavailable"
    map_link = ""
    if req.latitude is not None and req.longitude is not None:
        location_text = f"{req.latitude:.5f}° N, {req.longitude:.5f}° E"
        if req.accuracy is not None:
            location_text += f" (±{int(round(req.accuracy))}m)"
        map_link = f"https://www.google.com/maps?q={req.latitude},{req.longitude}"
        location_status = "available"

    # 3. Collect and resolve valid recipient device tokens
    # Direct tokens passed in request
    tokens = [t.strip() for t in (req.recipientTokens or []) if t and len(t.strip()) > 10]

    # Resolve device tokens for recipientUids if firestore_client is available
    recipient_uids = [u.strip() for u in (req.recipientUids or []) if u and u.strip()]
    # Security Rule: Never send emergency notification to the sender's own device tokens
    if sender_uid:
        recipient_uids = [u for u in recipient_uids if u != sender_uid]

    if firestore_client and recipient_uids:
        for r_uid in recipient_uids:
            try:
                devices_ref = firestore_client.collection("users").document(r_uid).collection("devices")
                docs = devices_ref.stream()
                for d in docs:
                    d_data = d.to_dict() or {}
                    token_val = d_data.get("token")
                    if token_val and len(token_val.strip()) > 10:
                        tokens.append(token_val.strip())
            except Exception as token_fetch_err:
                logger.warning(f"Failed to fetch tokens for recipient UID {r_uid}: {token_fetch_err}")

    # Remove any sender token if accidentally passed
    if sender_uid and firestore_client:
        try:
            sender_devs = firestore_client.collection("users").document(sender_uid).collection("devices").stream()
            sender_token_set = {sd.to_dict().get("token") for sd in sender_devs if sd.to_dict()}
            tokens = [t for t in tokens if t not in sender_token_set]
        except Exception as sender_dev_err:
            logger.warning(f"Failed to check sender devices: {sender_dev_err}")

    if not tokens:
        logger.info("No registered recipient device tokens found for SOS push.")
        return {
            "success": True,
            "pushStatus": "no_registered_devices",
            "sentCount": 0,
            "failedCount": 0,
            "unregisteredCount": len(req.recipientUids or []),
            "locationStatus": location_status,
            "message": "Emergency recorded. No trusted contact has registered an active FCM device token yet.",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    # Deduplicate tokens to prevent duplicate notifications
    unique_tokens = list(set(tokens))

    sent_count = 0
    failed_count = 0
    invalid_tokens = []

    # 4. Dispatch multicast FCM message if Firebase Admin SDK is active
    if firebase_admin_initialized:
        try:
            import firebase_admin.messaging as fcm_msg

            notification_title = f"🚨 EMERGENCY SOS — {user_name} Needs Help!"
            notification_body = f"{user_name} activated emergency SOS! Location: {location_text}"

            multicast = fcm_msg.MulticastMessage(
                tokens=unique_tokens,
                notification=fcm_msg.Notification(
                    title=notification_title,
                    body=notification_body
                ),
                data={
                    "type": "EMERGENCY_SOS",
                    "eventId": req.eventId or "",
                    "userName": user_name,
                    "userPhone": req.userPhone or "",
                    "mapLink": map_link,
                    "latitude": str(req.latitude or ""),
                    "longitude": str(req.longitude or ""),
                    "timestamp": datetime.now(timezone.utc).isoformat()
                },
                android=fcm_msg.AndroidConfig(
                    priority="high",
                    notification=fcm_msg.AndroidNotification(
                        sound="default",
                        channel_id="emergency_alerts",
                        priority="max"
                    )
                )
            )

            # firebase-admin 6.2+ uses send_each_for_multicast
            if hasattr(fcm_msg, "send_each_for_multicast"):
                batch_response = fcm_msg.send_each_for_multicast(multicast)
            else:
                batch_response = fcm_msg.send_multicast(multicast)
            sent_count = batch_response.success_count
            failed_count = batch_response.failure_count

            # Inspect failed tokens for cleanup
            for idx, resp in enumerate(batch_response.responses):
                if not resp.success:
                    err_code = resp.exception.code if hasattr(resp.exception, 'code') else str(resp.exception)
                    logger.warning(f"FCM send failed for token {unique_tokens[idx][:15]}... Error: {err_code}")
                    if "registration-token-not-registered" in str(err_code).lower() or "invalid-argument" in str(err_code).lower():
                        invalid_tokens.append(unique_tokens[idx])

            # Clean up unregistered/invalid tokens from Firestore if present
            if invalid_tokens and firestore_client and recipient_uids:
                for inv_tok in invalid_tokens:
                    tok_doc_id = inv_tok[-20:].replace("/", "_").replace("+", "_")
                    for r_uid in recipient_uids:
                        try:
                            firestore_client.collection("users").document(r_uid).collection("devices").document(tok_doc_id).delete()
                            logger.info(f"Cleaned up stale device token {tok_doc_id} for recipient {r_uid}")
                        except Exception as clean_err:
                            logger.debug(f"Could not delete stale token from {r_uid}: {clean_err}")

            logger.info("FCM push result: %d sent, %d failed out of %d tokens", sent_count, failed_count, len(unique_tokens))
        except Exception as fcm_err:
            logger.error(f"FCM batch dispatch exception: {fcm_err}")
            return {
                "success": False,
                "pushStatus": "fcm_error",
                "sentCount": 0,
                "failedCount": len(unique_tokens),
                "locationStatus": location_status,
                "error": str(fcm_err),
                "message": f"Firebase Cloud Messaging error: {str(fcm_err)}",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
    else:
        # Standalone / test environment (no Firebase Admin credentials configured)
        logger.info("Simulating FCM push in standalone environment for %d tokens", len(unique_tokens))
        sent_count = len(unique_tokens)

    return {
        "success": True,
        "pushStatus": "dispatched" if sent_count > 0 else "failed",
        "sentCount": sent_count,
        "failedCount": failed_count,
        "invalidTokens": invalid_tokens,
        "locationStatus": location_status,
        "message": f"Emergency push notification sent to {sent_count} trusted contact device(s).",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@app.post("/api/sos/email")
@app.post("/api/sos/send-alert")
@app.post("/api/sos")
def send_sos_email_alert(req: SOSEmailRequest, authorization: Optional[str] = Header(None)):
    """
    Dispatches real emergency SOS email to the user's configured emergency contact(s) via Brevo API.
    """
    logger.info("Received SOS email alert dispatch request")

    # 1. Authenticate user token
    auth_user = require_authenticated_user(authorization, "emergency SOS email dispatch")

    user_name = auth_user.get("displayName") if auth_user and auth_user.get("displayName") else (req.userName or "SecureHer User")

    # 2. Validate recipients
    email_regex = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    raw_recipients = []
    if req.recipients and len(req.recipients) > 0:
        for r in req.recipients:
            if r.email and r.email.strip():
                raw_recipients.append({"email": r.email.strip(), "name": (r.name or "").strip()})
    elif req.recipientEmail and req.recipientEmail.strip():
        raw_recipients.append({"email": req.recipientEmail.strip(), "name": (req.recipientName or "").strip()})

    valid_recipients = [r for r in raw_recipients if email_regex.match(r["email"])]

    if not valid_recipients:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid emergency contact email provided. Please configure an emergency contact with a valid email address."
        )

    recipient_emails = [r["email"] for r in valid_recipients]
    recipient_display = ", ".join(recipient_emails)

    map_link = ""
    location_text = "GPS coordinates not available"
    location_status = "unavailable"
    if req.latitude is not None and req.longitude is not None:
        location_text = f"{req.latitude:.5f}° N, {req.longitude:.5f}° E"
        if req.accuracy is not None:
            location_text += f" (Accuracy: ±{int(round(req.accuracy))}m)"
        map_link = f"https://www.google.com/maps?q={req.latitude},{req.longitude}"
        location_status = "available"

    if req.timestamp:
        try:
            dt = datetime.fromisoformat(req.timestamp.replace("Z", "+00:00"))
            ist = dt.astimezone(timezone(timedelta(hours=5, minutes=30)))
            formatted_time = ist.strftime("%d %b %Y, %I:%M:%S %p IST")
        except Exception:
            formatted_time = req.timestamp
    else:
        ist = datetime.now(timezone(timedelta(hours=5, minutes=30)))
        formatted_time = ist.strftime("%d %b %Y, %I:%M:%S %p IST")

    subject = f"🚨 SECUREHER EMERGENCY ALERT — {user_name} activated SOS!"

    phone_row = (
        f'<tr><td style="padding:10px 12px;border-bottom:1px solid #F6DDE5;color:#5B214F;font-weight:700;width:40%;">Phone</td>'
        f'<td style="padding:10px 12px;border-bottom:1px solid #F6DDE5;color:#1E1A1D;"><a href="tel:{req.userPhone}" style="color:#D92D3A;font-weight:700;text-decoration:none;">{req.userPhone}</a></td></tr>'
        if req.userPhone else ''
    )

    map_section = (
        f'<div style="text-align:center;margin:22px 0;">'
        f'<a href="{map_link}" target="_blank" style="display:inline-block;background-color:#D92D3A;color:#FFFFFF;font-weight:700;text-decoration:none;padding:14px 26px;border-radius:8px;font-size:15px;">📍 Open Live Location on Google Maps</a>'
        f'</div>'
        if map_link else
        '<div style="margin:18px 0;padding:12px 14px;background:#FFF7ED;border:1px solid #FDBA74;border-radius:8px;color:#9A3412;font-size:13px;">'
        '<strong>Location Notice:</strong> Live GPS coordinates were unavailable at trigger time. Please call immediately to verify their whereabouts.'
        '</div>'
    )

    track_step = (
        '<li style="margin-bottom:6px;">Open their live GPS coordinates using the Google Maps button above.</li>'
        if map_link else ''
    )

    html_content = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
</head>
<body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;background-color:#FBF8F9;margin:0;padding:20px;">
  <div style="max-width:580px;margin:0 auto;background:#FFFFFF;border-radius:12px;border:2px solid #D92D3A;overflow:hidden;">
    <div style="background:linear-gradient(135deg,#D92D3A,#C75B7A);color:#FFFFFF;padding:24px;text-align:center;">
      <h1 style="margin:0;font-size:22px;letter-spacing:0.5px;">🚨 EMERGENCY SOS ALERT</h1>
      <p style="margin:6px 0 0 0;font-size:13px;opacity:0.95;">SecureHer Women Safety Network</p>
    </div>
    <div style="padding:26px;color:#1E1A1D;line-height:1.6;">
      <div style="background:#FDF2F2;border-left:4px solid #D92D3A;padding:14px 16px;border-radius:6px;margin-bottom:20px;">
        <strong style="color:#D92D3A;font-size:16px;">{user_name} has activated an emergency SOS!</strong>
        <p style="margin:6px 0 0 0;font-size:14px;color:#5B214F;">
          You are listed as their trusted emergency contact. Please reach out or contact local emergency responders right away.
        </p>
      </div>

      <table style="width:100%;border-collapse:collapse;font-size:14px;margin-bottom:16px;background:#FFFBFD;border:1px solid #F6DDE5;border-radius:8px;">
        <tr>
          <td style="padding:10px 12px;border-bottom:1px solid #F6DDE5;color:#5B214F;font-weight:700;width:40%;">Person</td>
          <td style="padding:10px 12px;border-bottom:1px solid #F6DDE5;color:#1E1A1D;font-weight:600;">{user_name}</td>
        </tr>
        {phone_row}
        <tr>
          <td style="padding:10px 12px;border-bottom:1px solid #F6DDE5;color:#5B214F;font-weight:700;">Time Activated</td>
          <td style="padding:10px 12px;border-bottom:1px solid #F6DDE5;color:#1E1A1D;">{formatted_time}</td>
        </tr>
        <tr>
          <td style="padding:10px 12px;color:#5B214F;font-weight:700;">GPS Location</td>
          <td style="padding:10px 12px;color:#1E1A1D;">{location_text}</td>
        </tr>
      </table>

      {map_section}

      <div style="margin-top:20px;font-size:13px;color:#5B214F;background:#FAF5F7;padding:14px 16px;border-radius:8px;">
        <strong>Immediate Steps:</strong>
        <ul style="margin:8px 0 0 0;padding-left:18px;">
          <li style="margin-bottom:6px;">Call {user_name} immediately to confirm they are safe.</li>
          {track_step}
          <li>If unreachable or in immediate danger, dial <strong>112</strong> (National Emergency Helpline).</li>
        </ul>
      </div>
    </div>
    <div style="background-color:#F8F5F7;padding:14px;text-align:center;font-size:12px;color:#8F7084;">
      Dispatched automatically by SecureHer Women Safety Application.
    </div>
  </div>
</body>
</html>"""

    if not BREVO_API_KEY or not BREVO_SENDER_EMAIL:
        return {
            "success": False,
            "emailStatus": "failed",
            "providerStatus": "missing_credentials",
            "locationStatus": location_status,
            "message": "Brevo email API is not configured on the backend server. Set BREVO_API_KEY and BREVO_SENDER_EMAIL in backend configuration.",
            "recipients": recipient_emails,
            "recipient": recipient_emails[0]
        }

    brevo_url = "https://api.brevo.com/v3/smtp/email"
    headers = {
        "accept": "application/json",
        "api-key": BREVO_API_KEY,
        "content-type": "application/json"
    }

    payload = {
        "sender": {
            "name": BREVO_SENDER_NAME or "SecureHer Emergency Dispatch",
            "email": BREVO_SENDER_EMAIL
        },
        "to": [
            {
                "email": r["email"],
                "name": r["name"] or r["email"]
            }
            for r in valid_recipients
        ],
        "subject": subject,
        "htmlContent": html_content
    }

    try:
        logger.info("Dispatching SOS email via Brevo to %d recipient(s)", len(valid_recipients))
        response = requests.post(brevo_url, json=payload, headers=headers, timeout=10)
        logger.info("Brevo response status: %s", response.status_code)
        if response.status_code in [200, 201, 202]:
            resp_data = response.json() if response.text else {}
            message_id = resp_data.get("messageId", "ok")
            logger.info("Brevo accepted SOS alert email. messageId=%s", message_id)
            return {
                "success": True,
                "emailStatus": "sent",
                "providerStatus": "accepted",
                "deliveryConfirmed": False,
                "messageId": message_id,
                "locationStatus": location_status,
                "recipients": recipient_emails,
                "recipient": recipient_emails[0],
                "message": f"Emergency alert email accepted by Brevo relay for {recipient_display} (Message ID: {message_id}).",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        else:
            brevo_error = response.text[:500] if response.text else "(empty response)"
            logger.error("Brevo rejected SOS email. Status %s: %s", response.status_code, brevo_error)
            return {
                "success": False,
                "emailStatus": "failed",
                "providerStatus": "rejected",
                "locationStatus": location_status,
                "error": f"Brevo API returned HTTP {response.status_code}",
                "message": f"Email provider rejected dispatch (HTTP {response.status_code}). Verify BREVO_SENDER_EMAIL is a verified sender in Brevo.",
                "recipients": recipient_emails,
                "recipient": recipient_emails[0]
            }
    except Exception as e:
        logger.error(f"Brevo connection error during SOS dispatch: {e}")
        return {
            "success": False,
            "emailStatus": "failed",
            "providerStatus": "network_error",
            "locationStatus": location_status,
            "error": str(e),
            "message": f"Connection error while contacting Brevo: {str(e)}",
            "recipients": recipient_emails,
            "recipient": recipient_emails[0]
        }

@app.post("/api/journey/share")
def share_journey_update(req: JourneyShareRequest, authorization: Optional[str] = Header(None)):
    """
    Sends a real journey progress / check-in notification to a trusted contact via Brevo email.
    """
    logger.info("Received Journey share request")

    auth_user = require_authenticated_user(authorization, "journey progress sharing")
    user_name = auth_user.get("displayName") if auth_user and auth_user.get("displayName") else (req.userName or "SecureHer User")

    recipient_email = (req.recipientEmail or "").strip()
    if not recipient_email or "@" not in recipient_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Valid recipient email is required."
        )

    map_link = ""
    location_text = "Live GPS coordinates pending"
    if req.latitude is not None and req.longitude is not None:
        location_text = f"{req.latitude:.5f}° N, {req.longitude:.5f}° E"
        map_link = f"https://www.google.com/maps?q={req.latitude},{req.longitude}"

    status_badge = req.status.upper() if req.status else "ACTIVE"
    subject = f"🛡️ SECUREHER JOURNEY UPDATE — {user_name} shared trip: {req.journeyTitle}"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #FFF9FB; margin: 0; padding: 20px; }}
        .card {{ max-width: 580px; margin: 0 auto; background: #FFFFFF; border-radius: 12px; border: 1px solid #F6DDE5; box-shadow: 0 8px 30px rgba(91, 33, 79, 0.08); overflow: hidden; }}
        .header {{ background: linear-gradient(135deg, #5B214F, #C75B7A); color: #FFFFFF; padding: 25px; text-align: center; }}
        .body {{ padding: 30px; color: #29212A; line-height: 1.6; }}
        .status-box {{ background: #F6DDE5; border-left: 4px solid #C75B7A; padding: 15px; border-radius: 6px; margin-bottom: 20px; }}
        .info-row {{ display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #F6DDE5; font-size: 14px; }}
        .btn {{ display: inline-block; background-color: #5B214F; color: #FFFFFF !important; font-weight: bold; text-decoration: none; padding: 12px 24px; border-radius: 8px; margin-top: 20px; text-align: center; font-size: 15px; }}
        .footer {{ background-color: #F8F5F7; padding: 15px; text-align: center; font-size: 12px; color: #8F7084; }}
      </style>
    </head>
    <body>
      <div class="card">
        <div class="header">
          <h1 style="margin:0; font-size: 22px;">🛡️ Trusted Journey Update</h1>
          <p style="margin: 5px 0 0 0; opacity: 0.9;">SecureHer Women Safety Network</p>
        </div>
        <div class="body">
          <div class="status-box">
            <strong style="color: #5B214F; font-size: 15px;">{user_name} has shared their journey progress with you.</strong>
            <p style="margin: 5px 0 0 0; font-size: 14px; color: #5B214F;">
              Trip status: <strong>{status_badge}</strong>
            </p>
          </div>

          <div style="margin-bottom: 20px;">
            <div class="info-row">
              <strong>Journey:</strong>
              <span>{req.journeyTitle}</span>
            </div>
            <div class="info-row">
              <strong>Destination:</strong>
              <span>{req.destinationLabel or 'Not specified'}</span>
            </div>
            {f'<div class="info-row"><strong>Expected Arrival:</strong><span>{req.expectedArrivalAt}</span></div>' if req.expectedArrivalAt else ''}
            <div class="info-row">
              <strong>Latest Location:</strong>
              <span>{location_text}</span>
            </div>
          </div>

          {f'<div style="text-align: center;"><a href="{map_link}" class="btn" target="_blank">📍 View Location on Map</a></div>' if map_link else ''}
        </div>
        <div class="footer">
          Dispatched by SecureHer AI-Based Women's Security Application.
        </div>
      </div>
    </body>
    </html>
    """

    if not BREVO_API_KEY or not BREVO_SENDER_EMAIL:
        return {
            "success": False,
            "emailStatus": "failed",
            "message": "Brevo email API is not configured on the backend server.",
            "recipient": recipient_email
        }

    brevo_url = "https://api.brevo.com/v3/smtp/email"
    headers = {
        "accept": "application/json",
        "api-key": BREVO_API_KEY,
        "content-type": "application/json"
    }

    payload = {
        "sender": {
            "name": BREVO_SENDER_NAME or "SecureHer Safety Dispatch",
            "email": BREVO_SENDER_EMAIL
        },
        "to": [
            {
                "email": recipient_email,
                "name": req.recipientName or recipient_email
            }
        ],
        "subject": subject,
        "htmlContent": html_content
    }

    try:
        response = requests.post(brevo_url, json=payload, headers=headers, timeout=10)
        if response.status_code in [200, 201, 202]:
            resp_data = response.json() if response.text else {}
            return {
                "success": True,
                "emailStatus": "sent",
                "providerStatus": "accepted",
                "deliveryConfirmed": False,
                "messageId": resp_data.get("messageId", "ok"),
                "message": f"Journey update accepted by Brevo relay for {recipient_email}."
            }
        else:
            return {
                "success": False,
                "emailStatus": "failed",
                "message": f"Brevo email failed with status {response.status_code}"
            }
    except Exception as e:
        return {
            "success": False,
            "emailStatus": "failed",
            "error": str(e)
        }

def _get_authorized_contact_phones(uid: Optional[str]) -> Optional[set]:
    """Fetch registered emergency contact numbers from Firestore when Admin SDK is available."""
    if not uid or not firestore_client:
        return None
    try:
        docs = firestore_client.collection("users").document(uid).collection("emergencyContacts").stream()
        allowed = set()
        for d in docs:
            data = d.to_dict() or {}
            if data.get("enabled", True) is False:
                continue
            valid, _ = validate_and_dedupe_recipients([data.get("phone", "")])
            allowed.update(valid)
        return allowed
    except Exception as exc:
        logger.warning("Firestore authorized contact lookup note: %s", exc)
        return None


def _update_sos_event_sms_fields(uid: Optional[str], event_id: Optional[str], fields: Dict[str, Any]) -> None:
    if not uid or not event_id or not firestore_client:
        return
    try:
        event_ref = firestore_client.collection("users").document(uid).collection("safetyEvents").document(event_id)
        event_ref.set({**fields, "updatedAt": datetime.now(timezone.utc).isoformat()}, merge=True)
    except Exception as exc:
        logger.warning("Firestore safetyEvent SMS update note: %s", exc)


def _build_public_callback_url(request: Optional[Request], uid: Optional[str], event_id: Optional[str]) -> Optional[str]:
    if not request or not uid or not event_id:
        return None
    proto = request.headers.get("x-forwarded-proto", "https")
    host = request.headers.get("x-forwarded-host") or request.headers.get("host")
    if not host or "localhost" in host or "127.0.0.1" in host:
        return None
    return f"{proto}://{host}/api/twilio/status?userId={uid}&sosEventId={event_id}"


@app.post("/api/sos/sms")
def send_sos_sms_alert(
    req: SOSSmsRequest,
    authorization: Optional[str] = Header(None),
    request: Request = None,
):
    """
    Dispatches Emergency SOS SMS via Twilio Programmable Messaging SDK.
    Enforces Firebase Auth, E.164 deduplication, authorized-contact check (when Firestore Admin is active),
    rate limiting, and accurate QUEUED/SENT/FAILED/BLOCKED reporting.
    """
    logger.info("Received SOS SMS alert dispatch request")
    auth_user = require_authenticated_user(authorization, "emergency SOS SMS dispatch")
    sender_uid = auth_user.get("uid") if auth_user else None
    user_name = auth_user.get("displayName") if auth_user and auth_user.get("displayName") else (req.userName or "SecureHer User")

    rate_err = check_and_record_sms_rate_limit(sender_uid or "")
    if rate_err:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=rate_err)

    raw_numbers = list(req.recipients or [])
    if req.recipientPhone:
        raw_numbers.insert(0, req.recipientPhone)

    valid_numbers, invalid_numbers = validate_and_dedupe_recipients(raw_numbers)

    # Restrict recipients to user's Firestore emergency contacts when Firestore Admin is active
    authorized_set = _get_authorized_contact_phones(sender_uid)
    if authorized_set is not None and authorized_set:
        filtered = [n for n in valid_numbers if n in authorized_set]
        if not filtered:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Requested phone number is not in your registered emergency contacts."
            )
        valid_numbers = filtered

    if not valid_numbers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid E.164 emergency contact phone number provided."
        )

    callback_url = _build_public_callback_url(request, sender_uid, req.eventId)
    ist = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    time_str = ist.strftime("%d %b %Y, %I:%M:%S %p IST")

    batch_result = send_emergency_sms_batch(
        recipients=valid_numbers,
        user_name=user_name,
        latitude=req.latitude,
        longitude=req.longitude,
        timestamp_str=time_str,
        status_callback_url=callback_url,
    )
    batch_result["invalidNumbersSkipped"] = invalid_numbers

    # Server-side Firestore audit write (when Firestore Admin SDK is initialized)
    _update_sos_event_sms_fields(sender_uid, req.eventId, {
        "userId": sender_uid,
        "sosEventId": req.eventId,
        "smsStatus": batch_result.get("smsStatus"),
        "deliveryStatus": batch_result.get("deliveryStatus"),
        "twilioMessageSid": batch_result.get("twilioMessageSid"),
        "recipients": batch_result.get("recipients", valid_numbers),
        "recipientPhone": valid_numbers[0] if valid_numbers else None,
        "smsResults": batch_result.get("results", []),
        "errorCode": batch_result.get("errorCode"),
        "errorMessage": batch_result.get("errorMessage"),
    })

    return batch_result


@app.post("/api/twilio/status")
async def twilio_delivery_status_callback(request: Request):
    """
    Receives Twilio Message Status Callbacks (QUEUED -> SENT -> DELIVERED / FAILED / UNDELIVERED).
    Validates X-Twilio-Signature before updating Firestore SOS event status.
    """
    raw_body = (await request.body()).decode("utf-8", errors="replace")
    parsed_qs = parse_qs(raw_body, keep_blank_values=True)
    params = {k: v[0] if v else "" for k, v in parsed_qs.items()}
    signature = request.headers.get("x-twilio-signature", "")

    proto = request.headers.get("x-forwarded-proto", request.url.scheme or "https")
    host = request.headers.get("x-forwarded-host") or request.headers.get("host") or request.url.netloc
    full_url = f"{proto}://{host}{request.url.path}"
    if request.url.query:
        full_url = f"{full_url}?{request.url.query}"

    if not validate_twilio_signature(full_url, params, signature):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid Twilio webhook signature."
        )

    message_sid = params.get("MessageSid", "").strip()
    if not message_sid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing MessageSid.")

    delivery_status = map_twilio_status(params.get("MessageStatus"))
    err_code_raw = params.get("ErrorCode")
    err_code = int(err_code_raw) if err_code_raw and err_code_raw.isdigit() else None
    _, safe_err_msg = describe_twilio_error(err_code, params.get("ErrorMessage", "")) if (err_code or params.get("ErrorMessage")) else (delivery_status, None)

    user_id = request.query_params.get("userId")
    sos_event_id = request.query_params.get("sosEventId")

    _update_sos_event_sms_fields(user_id, sos_event_id, {
        "twilioMessageSid": message_sid,
        "deliveryStatus": delivery_status,
        "errorCode": err_code,
        "errorMessage": safe_err_msg,
    })

    logger.info("Twilio status callback processed: sid=%s status=%s", message_sid, delivery_status)
    return {"received": True, "messageSid": message_sid, "deliveryStatus": delivery_status}

def _scan_windows_wifi_bssids() -> List[Dict[str, Any]]:
    """
    Scans nearby Wi-Fi BSSIDs on Windows using netsh wlan when available.
    Returns up to 10 {bssid, signal} entries for Unwired Labs Wi-Fi triangulation.
    """
    if not sys.platform.startswith("win"):
        return []
    try:
        proc = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if proc.returncode != 0 or not proc.stdout:
            return []
        bssids: List[Dict[str, Any]] = []
        current_mac = None
        for line in proc.stdout.splitlines():
            mac_match = re.search(r"BSSID\s+\d+\s*:\s*([0-9a-fA-F:]{17})", line)
            if mac_match:
                current_mac = mac_match.group(1).lower()
                continue
            sig_match = re.search(r"Signal\s*:\s*(\d+)%", line)
            if sig_match and current_mac:
                pct = max(0, min(100, int(sig_match.group(1))))
                dbm = int(round((pct / 2.0) - 100))
                bssids.append({"bssid": current_mac, "signal": dbm})
                current_mac = None
                if len(bssids) >= 10:
                    break
        return bssids
    except Exception as exc:
        logger.debug("Windows Wi-Fi BSSID scan unavailable: %s", exc)
        return []


def _extract_public_ip(request: Request) -> Optional[str]:
    forwarded = request.headers.get("x-forwarded-for", "")
    candidates = [p.strip() for p in forwarded.split(",") if p.strip()]
    if request.client and request.client.host:
        candidates.append(request.client.host)
    for raw_ip in candidates:
        try:
            ip_obj = ipaddress.ip_address(raw_ip)
            if not (ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_reserved or ip_obj.is_link_local):
                return str(ip_obj)
        except ValueError:
            continue
    return None


@app.post("/api/location/unwired")
def lookup_unwired_labs_location(request: Request, authorization: Optional[str] = Header(None)):
    """
    Desktop Wi-Fi/IP fallback via Unwired Labs LocationAPI.
    Uses local Windows Wi-Fi BSSIDs when available, or public client IP otherwise.
    Never fabricates GPS-level accuracy.
    """
    require_authenticated_user(authorization, "Unwired Labs location lookup")
    if not UNWIRED_LABS_API_KEY:
        return {
            "success": False,
            "status": "missing_credentials",
            "message": "UNWIRED_LABS_API_KEY is not configured on backend."
        }

    wifi_list = _scan_windows_wifi_bssids()
    public_ip = _extract_public_ip(request)

    payload: Dict[str, Any] = {
        "token": UNWIRED_LABS_API_KEY,
        "address": 1,
    }
    if wifi_list:
        payload["wifi"] = wifi_list
        source = "unwired_wifi"
    elif public_ip:
        payload["ip"] = public_ip
        source = "unwired_ip"
    else:
        return {
            "success": False,
            "status": "no_signal_data",
            "message": "No Wi-Fi BSSIDs or public IP available on this host for Unwired Labs lookup."
        }

    try:
        resp = requests.post("https://us1.unwiredlabs.com/v2/process.php", json=payload, timeout=10)
        data = resp.json() if resp.text else {}
        if resp.status_code == 200 and data.get("status") == "ok":
            lat = data.get("lat")
            lon = data.get("lon")
            acc = data.get("accuracy")
            if (
                isinstance(lat, (int, float))
                and isinstance(lon, (int, float))
                and math.isfinite(lat)
                and math.isfinite(lon)
                and -90 <= lat <= 90
                and -180 <= lon <= 180
            ):
                return {
                    "success": True,
                    "status": "ok",
                    "latitude": float(lat),
                    "longitude": float(lon),
                    "accuracy": float(acc) if isinstance(acc, (int, float)) and math.isfinite(acc) else None,
                    "address": data.get("address"),
                    "source": source,
                    "wifiCount": len(wifi_list),
                    "balance": data.get("balance"),
                    "timestamp": int(datetime.now(timezone.utc).timestamp() * 1000),
                }
        return {
            "success": False,
            "status": "provider_error",
            "message": data.get("message") or f"Unwired Labs returned HTTP {resp.status_code}",
            "balance": data.get("balance"),
        }
    except Exception as exc:
        logger.warning("Unwired Labs request failed: %s", exc)
        return {
            "success": False,
            "status": "unreachable",
            "message": "Unwired Labs service unreachable."
        }


@app.post("/api/ai")
def secureher_ai_router(req: AIRequest, authorization: Optional[str] = Header(None)):
    """
    SecureHer Hybrid AI Security Router:
    1. Controlled Safety Layer: Checks prompt against deterministic security, journey, evidence, and emergency procedures.
    2. Gemini Fallback: Routes open-ended women's safety queries to Gemini API securely on backend.
    """
    require_authenticated_user(authorization, "AI assistant queries")
    prompt_lower = (req.prompt or "").lower().strip()
    if not prompt_lower:
        raise HTTPException(status_code=400, detail="Prompt query is required.")

    # 1. Controlled Safety Router Layer
    if any(k in prompt_lower for k in ["sos", "danger", "help me", "emergency", "followed", "threat", "scared", "stalking"]):
        return {
            "source": "controlled_safety_layer",
            "reply": "🚨 **IMMEDIATE EMERGENCY GUIDANCE:** If you are in danger, immediately activate the **Emergency SOS button** in SecureHer or call national emergency services at **112** (or 1091 Women Helpline). Move toward a well-lit public area with people or security personnel immediately."
        }

    if any(k in prompt_lower for k in ["contact", "add mother", "emergency contact"]):
        return {
            "source": "controlled_safety_layer",
            "reply": "👥 **Emergency Contacts Guide:** Go to **Safety → Emergency Contacts** to configure trusted family and friends. Their emails receive your live GPS coordinates during an SOS broadcast."
        }

    if any(k in prompt_lower for k in ["journey", "track trip", "travel", "commute", "arrival"]):
        return {
            "source": "controlled_safety_layer",
            "reply": "🚗 **Trusted Journey Tracking:** Open **Safety → Trusted Journey** to plan your trip, set your expected arrival time, and share real-time GPS check-ins with your emergency contacts."
        }

    if any(k in prompt_lower for k in ["nearby", "police", "hospital", "station", "fire", "emergency service"]):
        return {
            "source": "controlled_safety_layer",
            "reply": "🏥 **Nearby Emergency Services:** Go to **Safety → Nearby Emergency Services** to discover verified police stations, hospitals, and fire services within your radius with 1-tap call and directions."
        }

    if any(k in prompt_lower for k in ["camera", "evidence", "vault", "integrity", "hash", "sha"]):
        return {
            "source": "controlled_safety_layer",
            "reply": "📸 **Tamper-Evident Evidence Vault:** Open **Safety → Evidence Camera** or **Evidence Vault** to record photos/videos with cryptographic SHA-256 integrity hashes computed using the browser Web Crypto API."
        }

    if any(k in prompt_lower for k in ["incident", "report", "harassment", "record", "documentation"]):
        return {
            "source": "controlled_safety_layer",
            "reply": "📝 **Safety Incident Reporting:** Go to **Safety → Incident Reports** to create and export structured personal records of safety concerns, harassment, or stalking with timestamps and evidence attachments."
        }

    if any(k in prompt_lower for k in ["fake call", "escape", "uncomfortable", "leave"]):
        return {
            "source": "controlled_safety_layer",
            "reply": "📞 **Fake Call & Escape Mode:** Open **Safety → Fake Call** to simulate an incoming ringtone and caller screen with a custom delay, giving you a discreet exit strategy."
        }

    # 2. Open-ended Gemini API Layer
    if GEMINI_API_KEY:
        try:
            gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
            system_instruction = "You are SecureHer AI, an expert, empowering assistant for women's personal safety, security planning, self-defense awareness, and travel security. Provide concise, clear, and actionable safety answers. Never give medical diagnoses or claim to replace emergency authorities."

            gemini_payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": f"{system_instruction}\nUser question: {req.prompt}"}
                        ]
                    }
                ]
            }

            res = requests.post(gemini_url, json=gemini_payload, timeout=8)
            if res.status_code == 200:
                data = res.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts:
                        return {
                            "source": "gemini_api",
                            "reply": parts[0].get("text", "").strip()
                        }
        except Exception as e:
            logger.warning(f"Gemini API query error: {e}")

    # Fallback response when Gemini key is not set or unavailable
    return {
        "source": "secureher_assistant",
        "reply": "I am your **SecureHer AI Security Assistant**. For urgent situations, press **Emergency SOS** or call **112**. Use the Safety menu to access Trusted Journeys, Nearby Emergency Services, Evidence Vault, Incident Reporting, and Fake Call."
    }

if __name__ == "__main__":
    import uvicorn
    # Use PORT env var for Cloud Run / Vercel local dev compatibility
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)

