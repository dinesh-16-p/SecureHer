"""
Twilio Programmable Messaging Service for SecureHer Emergency SOS.

Uses the official Twilio Python SDK when installed (e.g. Vercel/Linux production)
with a safe HTTP/HMAC fallback for environments where Twilio's deep package paths
hit Windows MAX_PATH limits. Never stores or logs credentials.
"""

import base64
import hashlib
import hmac
import logging
import os
import re
import time
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional, Tuple
import requests

try:
    from twilio.rest import Client as TwilioClient
    from twilio.request_validator import RequestValidator as TwilioRequestValidator
    from twilio.base.exceptions import TwilioRestException
    TWILIO_SDK_AVAILABLE = True
except ImportError:
    TwilioClient = None
    TwilioRequestValidator = None
    TWILIO_SDK_AVAILABLE = False

    class TwilioRestException(Exception):
        def __init__(self, status=400, uri="", msg="", code=None):
            super().__init__(msg)
            self.status = status
            self.uri = uri
            self.msg = msg
            self.code = code


logger = logging.getLogger("secureher.twilio")

# In-memory per-user cooldown to mitigate accidental duplicate bursts (never blocks legitimate retries > 10s apart)
_USER_SMS_TIMESTAMPS: Dict[str, List[float]] = {}
SMS_COOLDOWN_SECONDS = 10
SMS_MAX_PER_HOUR = 20

# Strict allowed delivery statuses
VALID_DELIVERY_STATUSES = {
    "QUEUED",
    "SENT",
    "DELIVERED",
    "FAILED",
    "UNDELIVERED",
    "BLOCKED",
    "UNKNOWN",
}

TWILIO_ERROR_GUIDANCE: Dict[int, Tuple[str, str]] = {
    20003: ("FAILED", "Twilio authentication failed. Verify TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN."),
    20008: ("FAILED", "Insufficient Twilio account balance or suspended trial funds."),
    20429: ("FAILED", "Twilio API rate limit exceeded. Please retry shortly."),
    21211: ("FAILED", "Invalid recipient phone number format (E.164 required)."),
    21408: ("BLOCKED", "SMS destination country permissions or India DLT registration not enabled in Twilio."),
    21606: ("FAILED", "Invalid Twilio sender phone number (TWILIO_PHONE_NUMBER)."),
    21608: ("BLOCKED", "Recipient number is not verified on your Twilio Trial account."),
    21610: ("BLOCKED", "Recipient number has opted out / replied STOP."),
    21611: ("FAILED", "Insufficient account balance or sender queue capacity exceeded."),
    21612: ("BLOCKED", "Message blocked for this sender/recipient route."),
    21614: ("FAILED", "Recipient number is not a valid mobile number."),
    30003: ("UNDELIVERED", "Recipient handset unreachable or switched off."),
    30005: ("UNDELIVERED", "Unknown destination handset or invalid number."),
    30006: ("UNDELIVERED", "Landline or unreachable carrier."),
    30007: ("BLOCKED", "Message filtered by carrier spam/DLT rules."),
    30008: ("FAILED", "Unknown carrier delivery failure."),
    572006: ("BLOCKED", "Twilio Trial account restricts SMS body to predefined templates."),
}


def get_twilio_config() -> Dict[str, str]:
    account_sid = os.getenv("TWILIO_ACCOUNT_SID", "").strip()
    auth_token = os.getenv("TWILIO_AUTH_TOKEN", "").strip()
    phone_number = (os.getenv("TWILIO_PHONE_NUMBER", "") or os.getenv("TWILIO_FROM_NUMBER", "")).strip()
    return {
        "account_sid": account_sid,
        "auth_token": auth_token,
        "phone_number": phone_number,
    }


def is_twilio_configured() -> bool:
    cfg = get_twilio_config()
    return bool(cfg["account_sid"] and cfg["auth_token"] and cfg["phone_number"])


def normalize_e164_phone(raw_phone: str) -> str:
    cleaned = re.sub(r"[\s\-\(\)\.]", "", (raw_phone or "").strip())
    if not cleaned:
        return ""
    if cleaned.startswith("+"):
        return cleaned if re.match(r"^\+[1-9][0-9]{6,14}$", cleaned) else ""
    if len(cleaned) == 10 and cleaned.isdigit():
        return f"+91{cleaned}"
    if cleaned.isdigit() and 7 <= len(cleaned) <= 15:
        return f"+{cleaned}"
    return ""


def validate_and_dedupe_recipients(raw_numbers: List[str]) -> Tuple[List[str], List[str]]:
    valid: List[str] = []
    invalid: List[str] = []
    seen = set()
    for raw in raw_numbers:
        if not raw or not str(raw).strip():
            continue
        norm = normalize_e164_phone(str(raw))
        if norm:
            if norm not in seen:
                seen.add(norm)
                valid.append(norm)
        else:
            invalid.append(str(raw).strip())
    return valid, invalid


def map_twilio_status(raw_status: Optional[str]) -> str:
    s = (raw_status or "").strip().lower()
    if s in {"queued", "accepted", "scheduled"}:
        return "QUEUED"
    if s in {"sending", "sent"}:
        return "SENT"
    if s == "delivered":
        return "DELIVERED"
    if s in {"failed", "canceled"}:
        return "FAILED"
    if s == "undelivered":
        return "UNDELIVERED"
    if s == "blocked":
        return "BLOCKED"
    return "UNKNOWN"


def describe_twilio_error(error_code: Optional[int], raw_message: str = "") -> Tuple[str, str]:
    if error_code is not None and error_code in TWILIO_ERROR_GUIDANCE:
        return TWILIO_ERROR_GUIDANCE[error_code]
    msg = raw_message or "Twilio SMS dispatch failed."
    if "21608" in msg or "unverified" in msg.lower():
        return TWILIO_ERROR_GUIDANCE[21608]
    if "572006" in msg:
        return TWILIO_ERROR_GUIDANCE[572006]
    return ("FAILED", msg[:240])


def format_sos_sms_body(
    user_name: str,
    latitude: Optional[float],
    longitude: Optional[float],
    timestamp_str: Optional[str] = None,
) -> str:
    if not timestamp_str:
        ist = datetime.now(timezone(timedelta(hours=5, minutes=30)))
        timestamp_str = ist.strftime("%d %b %Y, %I:%M:%S %p IST")

    if latitude is not None and longitude is not None:
        lat_str = f"{latitude:.5f}"
        lng_str = f"{longitude:.5f}"
        maps_line = f"https://www.google.com/maps?q={lat_str},{lng_str}"
    else:
        lat_str = "Unavailable"
        lng_str = "Unavailable"
        maps_line = "Location unavailable at trigger time"

    safe_name = (user_name or "SecureHer User").strip()[:60]
    return (
        "SECUREHER EMERGENCY ALERT!\n\n"
        "An emergency SOS has been activated.\n\n"
        f"User: {safe_name}\n"
        "Message: I need immediate assistance. Please contact me.\n\n"
        "Current Location:\n"
        f"Latitude: {lat_str}\n"
        f"Longitude: {lng_str}\n\n"
        "Google Maps Location:\n"
        f"{maps_line}\n\n"
        f"Time: {timestamp_str}\n\n"
        "Please respond immediately and contact the user."
    )


def check_and_record_sms_rate_limit(user_id: str) -> Optional[str]:
    if not user_id:
        return None
    now = time.time()
    history = [ts for ts in _USER_SMS_TIMESTAMPS.get(user_id, []) if now - ts < 3600]
    if history and (now - history[-1]) < SMS_COOLDOWN_SECONDS:
        _USER_SMS_TIMESTAMPS[user_id] = history
        return f"Duplicate SOS SMS suppressed within {SMS_COOLDOWN_SECONDS}s cooldown."
    if len(history) >= SMS_MAX_PER_HOUR:
        _USER_SMS_TIMESTAMPS[user_id] = history
        return "Hourly SOS SMS rate limit reached. Please call 112 directly."
    history.append(now)
    _USER_SMS_TIMESTAMPS[user_id] = history
    return None


def _send_single_twilio_message(
    cfg: Dict[str, str],
    to_number: str,
    body: str,
    status_callback: Optional[str] = None,
) -> Dict[str, Any]:
    if TWILIO_SDK_AVAILABLE and TwilioClient is not None:
        client = TwilioClient(cfg["account_sid"], cfg["auth_token"])
        kwargs: Dict[str, Any] = {
            "body": body,
            "from_": cfg["phone_number"],
            "to": to_number,
        }
        if status_callback:
            kwargs["status_callback"] = status_callback
        msg = client.messages.create(**kwargs)
        return {
            "sid": getattr(msg, "sid", None),
            "status": getattr(msg, "status", "queued"),
            "error_code": getattr(msg, "error_code", None),
            "error_message": getattr(msg, "error_message", None),
        }

    # Fallback via Twilio REST API when SDK is unavailable in local Windows test env
    twilio_url = f"https://api.twilio.com/2010-04-01/Accounts/{cfg['account_sid']}/Messages.json"
    form_data: Dict[str, str] = {"To": to_number, "From": cfg["phone_number"], "Body": body}
    if status_callback:
        form_data["StatusCallback"] = status_callback
    resp = requests.post(
        twilio_url,
        auth=(cfg["account_sid"], cfg["auth_token"]),
        data=form_data,
        timeout=10,
    )
    payload = resp.json() if resp.text else {}
    if resp.status_code in (200, 201):
        return {
            "sid": payload.get("sid"),
            "status": payload.get("status", "queued"),
            "error_code": payload.get("error_code"),
            "error_message": payload.get("error_message"),
        }
    raise TwilioRestException(
        status=resp.status_code,
        uri=twilio_url,
        msg=payload.get("message") or resp.text[:250] or f"HTTP {resp.status_code}",
        code=payload.get("code"),
    )


def send_emergency_sms_batch(
    recipients: List[str],
    user_name: str,
    latitude: Optional[float],
    longitude: Optional[float],
    timestamp_str: Optional[str] = None,
    status_callback_url: Optional[str] = None,
) -> Dict[str, Any]:
    cfg = get_twilio_config()
    if not cfg["account_sid"] or not cfg["auth_token"] or not cfg["phone_number"]:
        return {
            "success": False,
            "smsStatus": "missing_credentials",
            "deliveryStatus": "FAILED",
            "sentCount": 0,
            "results": [],
            "recipients": recipients,
            "message": "Twilio SMS credentials are not configured on the backend.",
        }

    sms_body = format_sos_sms_body(user_name, latitude, longitude, timestamp_str)
    results: List[Dict[str, Any]] = []
    accepted_recipients: List[str] = []
    sids: List[str] = []

    for dest in recipients:
        try:
            res = _send_single_twilio_message(cfg, dest, sms_body, status_callback=status_callback_url)
            d_status = map_twilio_status(res.get("status"))
            if res.get("sid"):
                sids.append(res["sid"])
            accepted_recipients.append(dest)
            results.append({
                "phone": dest,
                "sid": res.get("sid"),
                "deliveryStatus": d_status,
                "errorCode": res.get("error_code"),
                "errorMessage": res.get("error_message"),
                "trialTemplateUsed": False,
            })
        except TwilioRestException as exc:
            err_code = getattr(exc, "code", None)
            err_msg = getattr(exc, "msg", str(exc))

            # Handle Twilio Trial 572006 template restriction cleanly
            if err_code == 572006 or "572006" in str(err_msg):
                env_tpl = os.getenv("TWILIO_TRIAL_TEMPLATE", "").strip()
                candidates = [env_tpl] if env_tpl else []
                for fb in ["sms_internal_alerts", "sms_internal_alert", "internal_alerts", "sms_appointment_reminders"]:
                    if fb not in candidates:
                        candidates.append(fb)

                tpl_sent = False
                last_tpl_err = err_msg
                last_tpl_code = 572006
                for tpl in candidates:
                    try:
                        retry_res = _send_single_twilio_message(cfg, dest, tpl, status_callback=status_callback_url)
                        d_status = map_twilio_status(retry_res.get("status"))
                        if retry_res.get("sid"):
                            sids.append(retry_res["sid"])
                        accepted_recipients.append(dest)
                        results.append({
                            "phone": dest,
                            "sid": retry_res.get("sid"),
                            "deliveryStatus": d_status,
                            "errorCode": None,
                            "errorMessage": f"Sent using Twilio Trial template '{tpl}' (custom SOS body restricted on Trial).",
                            "trialTemplateUsed": True,
                            "templateName": tpl,
                        })
                        tpl_sent = True
                        break
                    except TwilioRestException as retry_exc:
                        last_tpl_code = getattr(retry_exc, "code", None)
                        last_tpl_err = getattr(retry_exc, "msg", str(retry_exc))
                        if last_tpl_code != 572006 and "572006" not in str(last_tpl_err):
                            break

                if not tpl_sent:
                    mapped_status, safe_msg = describe_twilio_error(last_tpl_code, str(last_tpl_err))
                    results.append({
                        "phone": dest,
                        "sid": None,
                        "deliveryStatus": mapped_status,
                        "errorCode": last_tpl_code,
                        "errorMessage": safe_msg,
                        "trialTemplateUsed": False,
                    })
            else:
                mapped_status, safe_msg = describe_twilio_error(err_code, str(err_msg))
                results.append({
                    "phone": dest,
                    "sid": None,
                    "deliveryStatus": mapped_status,
                    "errorCode": err_code,
                    "errorMessage": safe_msg,
                    "trialTemplateUsed": False,
                })
        except Exception as exc:
            logger.error("Unexpected Twilio dispatch error for %s: %s", dest, type(exc).__name__)
            results.append({
                "phone": dest,
                "sid": None,
                "deliveryStatus": "FAILED",
                "errorCode": None,
                "errorMessage": "Unexpected SMS provider connection error.",
                "trialTemplateUsed": False,
            })

    if accepted_recipients:
        overall_status = results[0]["deliveryStatus"] if len(results) == 1 else "QUEUED"
        trial_used = any(r.get("trialTemplateUsed") for r in results)
        return {
            "success": True,
            "smsStatus": "dispatched_to_carrier",
            "deliveryStatus": overall_status,
            "platform": "twilio",
            "sentCount": len(accepted_recipients),
            "recipients": accepted_recipients,
            "sids": sids,
            "twilioMessageSid": sids[0] if sids else None,
            "trialTemplateUsed": trial_used,
            "results": results,
            "message": (
                f"SOS SMS submitted to Twilio for {len(accepted_recipients)} contact(s) ({overall_status})."
                + (" Trial template used due to Twilio Trial 572006." if trial_used else "")
            ),
        }

    first_err = results[0] if results else {}
    return {
        "success": False,
        "smsStatus": "failed",
        "deliveryStatus": first_err.get("deliveryStatus", "FAILED"),
        "platform": "twilio",
        "sentCount": 0,
        "recipients": recipients,
        "sids": [],
        "twilioMessageSid": None,
        "errorCode": first_err.get("errorCode"),
        "errorMessage": first_err.get("errorMessage"),
        "results": results,
        "message": first_err.get("errorMessage") or "Twilio SMS dispatch failed.",
    }


def validate_twilio_signature(url: str, params: Dict[str, Any], signature: str) -> bool:
    cfg = get_twilio_config()
    if not cfg["auth_token"] or not signature:
        return False
    if TWILIO_SDK_AVAILABLE and TwilioRequestValidator is not None:
        return bool(TwilioRequestValidator(cfg["auth_token"]).validate(url, params, signature))

    # RFC-compliant Twilio HMAC-SHA1 fallback
    s = url + "".join(f"{k}{params[k]}" for k in sorted(params.keys()))
    digest = hmac.new(cfg["auth_token"].encode("utf-8"), s.encode("utf-8"), hashlib.sha1).digest()
    expected = base64.b64encode(digest).decode("utf-8")
    return hmac.compare_digest(expected, signature)
