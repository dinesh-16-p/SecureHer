"""
Backend Endpoint Integration Tests for SecureHer
Tests FastAPI endpoints directly:
- /api/health
- /api/sos/push (auth validation, token handling, recipient handling, FCM push dispatch)
- /api/journey/share (recipient validation, journey progress)
"""

import os
import sys
import unittest
from unittest.mock import patch, MagicMock
from fastapi import HTTPException
from fastapi.testclient import TestClient

# Add backend directory to sys.path
sys.path.insert(0, 'backend')
from main import (
    app, health_check, send_sos_push_alert, share_journey_update,
    send_sos_email_alert, send_sos_sms_alert, lookup_unwired_labs_location, secureher_ai_router,
    SOSPushRequest, JourneyShareRequest, SOSEmailRequest, SOSSmsRequest, AIRequest
)
from services import twilio_sms_service

class TestBackendEndpoints(unittest.TestCase):

    def test_health_check(self):
        """Verify /api/health returns structured status and timestamp"""
        res = health_check()
        self.assertEqual(res.get("status"), "healthy")
        self.assertEqual(res.get("service"), "SecureHer Women's Security Backend")
        self.assertIn("fcmConfigured", res)
        self.assertIn("timestamp", res)

    def test_sos_push_invalid_token_rejected_with_401(self):
        """Verify invalid or expired token raises 401 Unauthorized"""
        req = SOSPushRequest(
            latitude=12.9716,
            longitude=77.5946,
            accuracy=10.0,
            recipientTokens=["device_token_abc_123456789"]
        )
        with patch("main.verify_firebase_token", return_value=None):
            with self.assertRaises(HTTPException) as ctx:
                send_sos_push_alert(req, authorization="Bearer invalid_token_12345")
            self.assertEqual(ctx.exception.status_code, 401)
            self.assertIn("Invalid or expired", ctx.exception.detail)

    def test_sos_push_no_registered_devices(self):
        """Verify when no devices are registered, returns clean no_registered_devices without crashing"""
        req = SOSPushRequest(
            latitude=12.9716,
            longitude=77.5946,
            recipientTokens=[],
            recipientUids=["contact_uid_1"]
        )
        with patch("main.verify_firebase_token", return_value={"uid": "user123"}):
            res = send_sos_push_alert(req, authorization="Bearer valid_token_12345")
            self.assertTrue(res.get("success"))
            self.assertEqual(res.get("pushStatus"), "no_registered_devices")
            self.assertEqual(res.get("sentCount"), 0)
            self.assertEqual(res.get("unregisteredCount"), 1)

    def test_sos_push_with_valid_device_tokens(self):
        """Verify successful dispatch with registered FCM tokens"""
        req = SOSPushRequest(
            latitude=19.0760,
            longitude=72.8777,
            accuracy=15.0,
            recipientTokens=["device_token_abc_1234567890", "device_token_xyz_9876543210"],
            userName="Ananya"
        )
        mock_batch = MagicMock()
        mock_batch.success_count = 2
        mock_batch.failure_count = 0
        mock_batch.responses = [MagicMock(success=True), MagicMock(success=True)]

        with patch("main.verify_firebase_token", return_value={"uid": "user123", "displayName": "Ananya"}), \
             patch("firebase_admin.messaging.send_each_for_multicast", return_value=mock_batch, create=True):
            res = send_sos_push_alert(req, authorization="Bearer valid_token_12345")
            self.assertTrue(res.get("success"))
            self.assertEqual(res.get("pushStatus"), "dispatched")
            self.assertEqual(res.get("sentCount"), 2)
            self.assertEqual(res.get("locationStatus"), "available")

    def test_sos_push_excludes_sender_own_devices(self):
        """Security test: Verify that emergency SOS does not alert the sender's own devices"""
        sender_uid = "sender_victim_123"
        req = SOSPushRequest(
            latitude=12.9716,
            longitude=77.5946,
            recipientTokens=["sender_device_tok_1111", "trusted_contact_device_tok_2222"],
            recipientUids=[sender_uid, "trusted_contact_456"]
        )

        mock_fs = MagicMock()
        # Mock sender's devices collection returning sender_device_tok_1111
        sender_device_doc = MagicMock()
        sender_device_doc.to_dict.return_value = {"token": "sender_device_tok_1111"}
        sender_doc_mock = MagicMock()
        sender_doc_mock.collection("devices").stream.return_value = [sender_device_doc]

        # Mock trusted contact device resolution
        trusted_contact_doc = MagicMock()
        trusted_contact_doc.to_dict.return_value = {"token": "trusted_contact_device_tok_2222"}
        contact_doc_mock = MagicMock()
        contact_doc_mock.collection("devices").stream.return_value = [trusted_contact_doc]

        def get_doc(uid):
            if uid == sender_uid:
                return sender_doc_mock
            return contact_doc_mock

        mock_fs.collection("users").document.side_effect = get_doc

        mock_batch = MagicMock()
        mock_batch.success_count = 1
        mock_batch.failure_count = 0
        mock_batch.responses = [MagicMock(success=True)]

        with patch("main.verify_firebase_token", return_value={"uid": sender_uid, "displayName": "Sender"}), \
             patch("main.firestore_client", mock_fs), \
             patch("firebase_admin.messaging.send_each_for_multicast", return_value=mock_batch, create=True) as mock_send:
            res = send_sos_push_alert(req, authorization="Bearer valid_sender_token")
            self.assertTrue(res.get("success"))
            self.assertEqual(res.get("sentCount"), 1)

            # Assert that send was called with ONLY the trusted contact token, NOT sender's own token
            call_args = mock_send.call_args[0][0]
            self.assertIn("trusted_contact_device_tok_2222", call_args.tokens)
            self.assertNotIn("sender_device_tok_1111", call_args.tokens)

    def test_sos_push_handles_invalid_expired_tokens(self):
        """Verify invalid/expired tokens are recorded and cleaned up gracefully"""
        req = SOSPushRequest(
            latitude=12.9716,
            longitude=77.5946,
            recipientTokens=["expired_device_token_99999999"],
            recipientUids=["contact_uid_888"]
        )
        mock_batch = MagicMock()
        mock_batch.success_count = 0
        mock_batch.failure_count = 1
        fail_resp = MagicMock(success=False)
        fail_resp.exception = MagicMock(code="registration-token-not-registered")
        mock_batch.responses = [fail_resp]

        mock_fs = MagicMock()
        mock_fs.collection("users").document("contact_uid_888").collection("devices").stream.return_value = []

        with patch("main.verify_firebase_token", return_value={"uid": "user123", "displayName": "Victim"}), \
             patch("main.firestore_client", mock_fs), \
             patch("firebase_admin.messaging.send_each_for_multicast", return_value=mock_batch, create=True):
            res = send_sos_push_alert(req, authorization="Bearer valid_token_12345")
            self.assertTrue(res.get("success"))
            self.assertEqual(res.get("sentCount"), 0)
            self.assertEqual(res.get("failedCount"), 1)
            self.assertIn("expired_device_token_99999999", res.get("invalidTokens", []))

    def test_journey_share_invalid_recipient_rejected_with_400(self):
        """Verify journey share rejects invalid email"""
        req = JourneyShareRequest(
            journeyTitle="Night Commute",
            destinationLabel="Home",
            recipientEmail="not_an_email"
        )
        with patch("main.verify_firebase_token", return_value={"uid": "user123"}):
            with self.assertRaises(HTTPException) as ctx:
                share_journey_update(req, authorization="Bearer valid_token_12345")
            self.assertEqual(ctx.exception.status_code, 400)

    def test_sos_email_invalid_recipient_rejected_with_400(self):
        """Verify SOS email rejects invalid recipient email"""
        req = SOSEmailRequest(
            latitude=12.9716,
            longitude=77.5946,
            recipientEmail="invalid_email"
        )
        with patch("main.verify_firebase_token", return_value={"uid": "user123"}):
            with self.assertRaises(HTTPException) as ctx:
                send_sos_email_alert(req, authorization="Bearer valid_token")
            self.assertEqual(ctx.exception.status_code, 400)

    def test_sos_email_successful_dispatch(self):
        """Verify SOS email dispatch succeeds when Brevo returns 201"""
        req = SOSEmailRequest(
            latitude=19.0760,
            longitude=72.8777,
            accuracy=12.0,
            recipientEmail="guardian@example.com",
            userName="Ananya"
        )
        mock_resp = MagicMock()
        mock_resp.status_code = 201
        mock_resp.text = '{"messageId": "<test_msg_12345@smtp-relay.brevo.com>"}'
        mock_resp.json.return_value = {"messageId": "<test_msg_12345@smtp-relay.brevo.com>"}

        with patch("main.verify_firebase_token", return_value={"uid": "user123", "displayName": "Ananya"}), \
             patch("main.BREVO_API_KEY", "mock_brevo_key_12345678"), \
             patch("main.BREVO_SENDER_EMAIL", "alerts@secureher.test"), \
             patch("requests.post", return_value=mock_resp):
            res = send_sos_email_alert(req, authorization="Bearer valid_token")
            self.assertTrue(res.get("success"))
            self.assertEqual(res.get("emailStatus"), "sent")
            self.assertEqual(res.get("locationStatus"), "available")
            self.assertIn("guardian@example.com", res.get("recipients", []))

    def test_sos_email_missing_credentials(self):
        """Verify SOS email reports missing_credentials when Brevo API key is missing"""
        req = SOSEmailRequest(
            latitude=19.0760,
            longitude=72.8777,
            recipientEmail="guardian@example.com"
        )
        with patch("main.verify_firebase_token", return_value={"uid": "user123"}), \
             patch("main.BREVO_API_KEY", ""):
            res = send_sos_email_alert(req, authorization="Bearer valid_token")
            self.assertFalse(res.get("success"))
            self.assertEqual(res.get("emailStatus"), "failed")
            self.assertEqual(res.get("providerStatus"), "missing_credentials")

    def test_sos_email_requires_auth_when_firebase_key_set(self):
        """Security test: /api/sos/email must reject missing/invalid auth with 401"""
        req = SOSEmailRequest(latitude=12.9716, longitude=77.5946, recipientEmail="guardian@example.com")
        with patch("main.FIREBASE_API_KEY", "configured_key"):
            with self.assertRaises(HTTPException) as ctx:
                send_sos_email_alert(req, authorization=None)
            self.assertEqual(ctx.exception.status_code, 401)
            with patch("main.verify_firebase_token", return_value=None):
                with self.assertRaises(HTTPException) as ctx2:
                    send_sos_email_alert(req, authorization="Bearer invalid")
                self.assertEqual(ctx2.exception.status_code, 401)

    def test_journey_share_requires_auth_when_firebase_key_set(self):
        """Security test: /api/journey/share must reject missing/invalid auth with 401"""
        req = JourneyShareRequest(journeyTitle="Commute", destinationLabel="Home", recipientEmail="g@example.com")
        with patch("main.FIREBASE_API_KEY", "configured_key"):
            with self.assertRaises(HTTPException) as ctx:
                share_journey_update(req, authorization=None)
            self.assertEqual(ctx.exception.status_code, 401)

    def test_ai_router_requires_auth_when_firebase_key_set(self):
        """Security test: /api/ai must reject missing/invalid auth with 401"""
        req = AIRequest(prompt="How do I use SOS?")
        with patch("main.FIREBASE_API_KEY", "configured_key"):
            with self.assertRaises(HTTPException) as ctx:
                secureher_ai_router(req, authorization=None)
            self.assertEqual(ctx.exception.status_code, 401)

    def test_sos_sms_requires_auth_when_firebase_key_set(self):
        """Security test: /api/sos/sms must reject missing auth with 401"""
        req = SOSSmsRequest(recipientPhone="+918767877925", latitude=19.076, longitude=72.877)
        with patch("main.FIREBASE_API_KEY", "configured_key"):
            with self.assertRaises(HTTPException) as ctx:
                send_sos_sms_alert(req, authorization=None)
            self.assertEqual(ctx.exception.status_code, 401)

    def test_sos_sms_missing_credentials(self):
        """Verify /api/sos/sms handles missing Twilio credentials gracefully"""
        twilio_sms_service._USER_SMS_TIMESTAMPS.clear()
        req = SOSSmsRequest(recipientPhone="8767877925", latitude=19.076, longitude=72.877)
        with patch("main.verify_firebase_token", return_value={"uid": "user_sms_1"}), \
             patch("services.twilio_sms_service.get_twilio_config", return_value={"account_sid": "", "auth_token": "", "phone_number": ""}):
            res = send_sos_sms_alert(req, authorization="Bearer valid_token")
            self.assertFalse(res.get("success"))
            self.assertEqual(res.get("smsStatus"), "missing_credentials")
            self.assertEqual(res.get("deliveryStatus"), "FAILED")
            self.assertIn("+918767877925", res.get("recipients", []))

    def test_sos_sms_twilio_dispatch_success_and_format(self):
        """Verify /api/sos/sms dispatches via Twilio with exact Section 4 format and QUEUED status"""
        twilio_sms_service._USER_SMS_TIMESTAMPS.clear()
        body = twilio_sms_service.format_sos_sms_body("Dinesh", 19.076, 72.8777, "05 Dec 2026, 12:00 AM IST")
        self.assertIn("SECUREHER EMERGENCY ALERT!", body)
        self.assertIn("https://www.google.com/maps?q=19.07600,72.87770", body)

        req = SOSSmsRequest(recipientPhone="+918767877925", latitude=19.076, longitude=72.8777, userName="Dinesh")
        mock_resp = MagicMock()
        mock_resp.status_code = 201
        mock_resp.text = '{"sid": "SM123456", "status": "queued"}'
        mock_resp.json.return_value = {"sid": "SM123456", "status": "queued"}
        with patch("main.verify_firebase_token", return_value={"uid": "user_sms_2", "displayName": "Dinesh"}), \
             patch("services.twilio_sms_service.get_twilio_config", return_value={"account_sid": "AC_test", "auth_token": "auth_test", "phone_number": "+17372212163"}), \
             patch("services.twilio_sms_service.TWILIO_SDK_AVAILABLE", False), \
             patch("requests.post", return_value=mock_resp):
            res = send_sos_sms_alert(req, authorization="Bearer valid_token")
            self.assertTrue(res.get("success"))
            self.assertEqual(res.get("smsStatus"), "dispatched_to_carrier")
            self.assertEqual(res.get("deliveryStatus"), "QUEUED")
            self.assertEqual(res.get("twilioMessageSid"), "SM123456")
            self.assertEqual(res.get("sentCount"), 1)

    def test_sos_sms_multiple_recipients_dedupe_and_partial_unverified_21608(self):
        """Verify multi-contact deduplication, invalid skip, and partial 21608 trial failure"""
        twilio_sms_service._USER_SMS_TIMESTAMPS.clear()
        req = SOSSmsRequest(
            recipients=["+918767877925", "8767877925", "invalid-phone", "+919999999999"],
            latitude=19.076,
            longitude=72.8777,
            userName="Dinesh"
        )
        ok_resp = MagicMock()
        ok_resp.status_code = 201
        ok_resp.text = '{"sid": "SM_OK_1", "status": "queued"}'
        ok_resp.json.return_value = {"sid": "SM_OK_1", "status": "queued"}

        unverified_resp = MagicMock()
        unverified_resp.status_code = 400
        unverified_resp.text = '{"code": 21608, "message": "The number is unverified."}'
        unverified_resp.json.return_value = {"code": 21608, "message": "The number is unverified."}

        with patch("main.verify_firebase_token", return_value={"uid": "user_sms_3", "displayName": "Dinesh"}), \
             patch("services.twilio_sms_service.get_twilio_config", return_value={"account_sid": "AC_test", "auth_token": "auth_test", "phone_number": "+17372212163"}), \
             patch("services.twilio_sms_service.TWILIO_SDK_AVAILABLE", False), \
             patch("requests.post", side_effect=[ok_resp, unverified_resp]):
            res = send_sos_sms_alert(req, authorization="Bearer valid_token")
            self.assertTrue(res.get("success"))
            self.assertEqual(res.get("sentCount"), 1)
            self.assertEqual(res.get("invalidNumbersSkipped"), ["invalid-phone"])
            self.assertEqual(res["results"][1]["deliveryStatus"], "BLOCKED")
            self.assertEqual(res["results"][1]["errorCode"], 21608)

    def test_sos_sms_twilio_572006_trial_template_fallback(self):
        """Verify /api/sos/sms retries with predefined template when Twilio Trial returns 572006"""
        twilio_sms_service._USER_SMS_TIMESTAMPS.clear()
        req = SOSSmsRequest(recipientPhone="+918767877925", latitude=19.076, longitude=72.877, userName="Dinesh")
        fail_resp = MagicMock()
        fail_resp.status_code = 400
        fail_resp.text = '{"code":572006,"message":"Invalid template name. Trial accounts can only use predefined SMS templates.","status":400}'
        fail_resp.json.return_value = {"code": 572006, "message": "Invalid template name."}
        ok_resp = MagicMock()
        ok_resp.status_code = 201
        ok_resp.text = '{"sid": "SM_TRIAL_123", "status": "queued"}'
        ok_resp.json.return_value = {"sid": "SM_TRIAL_123", "status": "queued"}
        with patch("main.verify_firebase_token", return_value={"uid": "user_sms_4", "displayName": "Dinesh"}), \
             patch("services.twilio_sms_service.get_twilio_config", return_value={"account_sid": "AC_test", "auth_token": "auth_test", "phone_number": "+17372212163"}), \
             patch("services.twilio_sms_service.TWILIO_SDK_AVAILABLE", False), \
             patch("requests.post", side_effect=[fail_resp, ok_resp]):
            res = send_sos_sms_alert(req, authorization="Bearer valid_token")
            self.assertTrue(res.get("success"))
            self.assertTrue(res.get("trialTemplateUsed"))
            self.assertEqual(res.get("smsStatus"), "dispatched_to_carrier")
            self.assertEqual(res.get("sentCount"), 1)

    def test_sos_sms_duplicate_rate_limit_429(self):
        """Verify rapid duplicate SOS SMS trigger within 10s cooldown returns 429"""
        twilio_sms_service._USER_SMS_TIMESTAMPS.clear()
        req = SOSSmsRequest(recipientPhone="+918767877925", latitude=19.076, longitude=72.877)
        ok_resp = MagicMock()
        ok_resp.status_code = 201
        ok_resp.text = '{"sid": "SM_RL_1", "status": "queued"}'
        ok_resp.json.return_value = {"sid": "SM_RL_1", "status": "queued"}
        with patch("main.verify_firebase_token", return_value={"uid": "user_rl_test"}), \
             patch("services.twilio_sms_service.get_twilio_config", return_value={"account_sid": "AC_test", "auth_token": "auth_test", "phone_number": "+17372212163"}), \
             patch("services.twilio_sms_service.TWILIO_SDK_AVAILABLE", False), \
             patch("requests.post", return_value=ok_resp):
            send_sos_sms_alert(req, authorization="Bearer valid_token")
            with self.assertRaises(HTTPException) as ctx:
                send_sos_sms_alert(req, authorization="Bearer valid_token")
            self.assertEqual(ctx.exception.status_code, 429)

    def test_twilio_status_callback_signature_validation_and_update(self):
        """Verify /api/twilio/status rejects invalid signatures (403) and processes valid DELIVERED callbacks"""
        client = TestClient(app)
        resp_bad = client.post(
            "/api/twilio/status?userId=u1&sosEventId=e1",
            data={"MessageSid": "SM999", "MessageStatus": "delivered"},
            headers={"X-Twilio-Signature": "invalid_sig"}
        )
        self.assertEqual(resp_bad.status_code, 403)

        mock_fs = MagicMock()
        with patch("main.validate_twilio_signature", return_value=True), \
             patch("main.firestore_client", mock_fs):
            resp_ok = client.post(
                "/api/twilio/status?userId=u1&sosEventId=e1",
                data={"MessageSid": "SM999", "MessageStatus": "delivered"},
                headers={"X-Twilio-Signature": "valid_sig"}
            )
            self.assertEqual(resp_ok.status_code, 200)
            self.assertEqual(resp_ok.json().get("deliveryStatus"), "DELIVERED")
            mock_fs.collection("users").document("u1").collection("safetyEvents").document("e1").set.assert_called_once()

    def test_unwired_labs_requires_auth(self):
        """Security test: /api/location/unwired must reject missing auth with 401"""
        mock_req = MagicMock()
        mock_req.headers = {}
        mock_req.client = None
        with patch("main.FIREBASE_API_KEY", "configured_key"):
            with self.assertRaises(HTTPException) as ctx:
                lookup_unwired_labs_location(mock_req, authorization=None)
            self.assertEqual(ctx.exception.status_code, 401)

    def test_unwired_labs_wifi_lookup_success(self):
        """Verify /api/location/unwired returns coordinates when Wi-Fi BSSIDs resolve"""
        mock_req = MagicMock()
        mock_req.headers = {}
        mock_req.client = None
        ok_resp = MagicMock()
        ok_resp.status_code = 200
        ok_resp.text = '{"status":"ok","lat":19.076,"lon":72.8777,"accuracy":35,"address":"Mumbai"}'
        ok_resp.json.return_value = {"status": "ok", "lat": 19.076, "lon": 72.8777, "accuracy": 35, "address": "Mumbai", "balance": 3}
        with patch("main.verify_firebase_token", return_value={"uid": "user123"}), \
             patch("main.UNWIRED_LABS_API_KEY", "pk.test_key"), \
             patch("main._scan_windows_wifi_bssids", return_value=[{"bssid": "aa:bb:cc:dd:ee:ff", "signal": -60}]), \
             patch("requests.post", return_value=ok_resp):
            res = lookup_unwired_labs_location(mock_req, authorization="Bearer valid_token")
            self.assertTrue(res.get("success"))
            self.assertEqual(res.get("source"), "unwired_wifi")
            self.assertEqual(res.get("accuracy"), 35.0)

if __name__ == "__main__":
    unittest.main()
