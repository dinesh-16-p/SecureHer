/**
 * Safety API Client
 * Interfaces with the SecureHer FastAPI Backend for SOS email, FCM push, and journey sharing.
 * Secret provider credentials (Brevo / Gemini / Firebase Admin) MUST live strictly on the backend.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'https://secure-her-pi.vercel.app';

export const checkBackendHealth = async () => {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 4000);

    const response = await fetch(`${API_BASE_URL}/api/health`, {
      method: 'GET',
      headers: { 'Accept': 'application/json' },
      signal: controller.signal
    });
    clearTimeout(timeoutId);

    if (response.ok) {
      const data = await response.json();
      return { available: true, data };
    }
    return { available: false, error: `Backend responded with HTTP ${response.status}` };
  } catch (err) {
    return { available: false, error: err.message || 'Backend unreachable' };
  }
};

/**
 * Dispatch Emergency SOS email alert exclusively via authenticated FastAPI backend
 */
export const sendSOSEmailAlert = async ({
  token,
  latitude,
  longitude,
  accuracy,
  recipientEmail,
  recipientName,
  recipients,
  userName,
  userPhone,
  eventId
}) => {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 8000);

    const headers = {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    };
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const payload = {
      latitude: latitude ?? null,
      longitude: longitude ?? null,
      accuracy: accuracy ?? null,
      recipientEmail: recipientEmail || null,
      recipientName: recipientName || null,
      recipients: Array.isArray(recipients) ? recipients : [],
      userName: userName || 'SecureHer User',
      userPhone: userPhone || '',
      eventId: eventId || null,
      timestamp: new Date().toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'medium' })
    };

    let response = await fetch(`${API_BASE_URL}/api/sos/email`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
      signal: controller.signal
    });

    // Backward compatibility: older backend deployments expose /api/sos instead of /api/sos/email
    if (response.status === 404) {
      response = await fetch(`${API_BASE_URL}/api/sos`, {
        method: 'POST',
        headers,
        body: JSON.stringify(payload),
        signal: controller.signal
      });
    }
    clearTimeout(timeoutId);

    const result = await response.json().catch(() => ({}));

    if (response.ok && result.success) {
      return {
        success: true,
        channel: 'email',
        emailStatus: result.emailStatus || 'sent',
        providerStatus: result.providerStatus || 'accepted',
        deliveryConfirmed: Boolean(result.deliveryConfirmed),
        backendAvailable: true,
        recipients: result.recipients || (recipientEmail ? [recipientEmail] : []),
        recipient: result.recipient || recipientEmail,
        messageId: result.messageId,
        message: result.message || 'Emergency alert email accepted by email relay.',
        data: result
      };
    }

    return {
      success: false,
      channel: 'email',
      emailStatus: result.emailStatus || (response.status === 401 ? 'unauthorized' : 'failed'),
      providerStatus: result.providerStatus || 'rejected',
      deliveryConfirmed: false,
      backendAvailable: true,
      recipients: result.recipients || (recipientEmail ? [recipientEmail] : []),
      error: result.detail || result.error || `Backend responded with HTTP ${response.status}`,
      message: result.detail || result.message || 'Emergency email dispatch was not accepted by the backend.',
      data: result
    };
  } catch (backendErr) {
    return {
      success: false,
      channel: 'email',
      emailStatus: 'unreachable',
      deliveryConfirmed: false,
      backendAvailable: false,
      error: backendErr.message,
      message: 'Backend emergency email service is currently unreachable.'
    };
  }
};

/**
 * Dispatch Firebase Cloud Messaging (FCM) push notifications to trusted emergency contacts
 */
export const sendSOSPushAlert = async ({
  token,
  latitude,
  longitude,
  accuracy,
  recipientUids,
  recipientTokens,
  userName,
  userPhone,
  eventId
}) => {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 10000);

    const headers = {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    };
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const payload = {
      latitude: latitude ?? null,
      longitude: longitude ?? null,
      accuracy: accuracy ?? null,
      recipientUids: Array.isArray(recipientUids) ? recipientUids : [],
      recipientTokens: Array.isArray(recipientTokens) ? recipientTokens : [],
      userName: userName || 'SecureHer User',
      userPhone: userPhone || '',
      eventId: eventId || null,
      timestamp: new Date().toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'medium' })
    };

    const response = await fetch(`${API_BASE_URL}/api/sos/push`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
      signal: controller.signal
    });
    clearTimeout(timeoutId);

    const result = await response.json().catch(() => ({}));

    if (response.ok && result.success) {
      return {
        success: true,
        channel: 'push',
        pushStatus: result.pushStatus || 'dispatched',
        sentCount: result.sentCount || 0,
        failedCount: result.failedCount || 0,
        message: result.message || 'Push alert successfully dispatched.',
        data: result
      };
    } else {
      return {
        success: false,
        channel: 'push',
        pushStatus: result.pushStatus || 'failed',
        error: result.detail || result.error || 'Push notification delivery failed.',
        data: result
      };
    }
  } catch (err) {
    return {
      success: false,
      channel: 'push',
      pushStatus: 'unreachable',
      error: err.message,
      message: 'FastAPI backend service is currently unreachable for push notifications.'
    };
  }
};

/**
 * Dispatch Emergency SOS SMS via authenticated FastAPI Backend (Twilio) for Web/PWA users
 */
export const sendSOSSmsAlert = async ({
  token,
  recipientPhone,
  recipients,
  latitude,
  longitude,
  accuracy,
  isStale = false,
  userName,
  eventId
}) => {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 10000);

    const headers = {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    };
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const payload = {
      recipientPhone: recipientPhone || null,
      recipients: Array.isArray(recipients) ? recipients : [],
      latitude: latitude ?? null,
      longitude: longitude ?? null,
      accuracy: accuracy ?? null,
      isStale: Boolean(isStale),
      userName: userName || 'SecureHer User',
      eventId: eventId || null
    };

    const response = await fetch(`${API_BASE_URL}/api/sos/sms`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
      signal: controller.signal
    });
    clearTimeout(timeoutId);

    const result = await response.json().catch(() => ({}));
    if (response.ok && result.success) {
      return {
        success: true,
        channel: 'sms',
        platform: 'twilio',
        status: result.smsStatus || 'dispatched_to_carrier',
        deliveryStatus: result.deliveryStatus || 'QUEUED',
        twilioMessageSid: result.twilioMessageSid || (result.sids && result.sids[0]) || null,
        sentCount: result.sentCount || 1,
        recipients: result.recipients || [],
        results: result.results || [],
        trialTemplateUsed: Boolean(result.trialTemplateUsed),
        message: result.message || 'Emergency SMS submitted to Twilio.'
      };
    }

    return {
      success: false,
      channel: 'sms',
      platform: 'twilio',
      status: result.smsStatus || 'failed',
      deliveryStatus: result.deliveryStatus || 'FAILED',
      errorCode: result.errorCode || null,
      error: result.detail || result.errorMessage || result.message || `HTTP ${response.status}`,
      results: result.results || [],
      message: result.detail || result.errorMessage || result.message || 'Backend SMS gateway rejected dispatch.'
    };
  } catch (err) {
    return {
      success: false,
      channel: 'sms',
      platform: 'twilio',
      status: 'unreachable',
      error: err.message,
      message: 'Backend SMS service is unreachable.'
    };
  }
};

/**
 * Dispatch free unlimited Emergency SOS alert via Telegram Bot API
 */
export const sendSOSTelegramAlert = async ({
  token,
  latitude,
  longitude,
  accuracy,
  isStale = false,
  userName,
  userPhone,
  chatIds,
  eventId
}) => {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 8000);

    const headers = {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    };
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}/api/sos/telegram`, {
      method: 'POST',
      headers,
      body: JSON.stringify({
        latitude: latitude ?? null,
        longitude: longitude ?? null,
        accuracy: accuracy ?? null,
        isStale: Boolean(isStale),
        userName: userName || 'SecureHer User',
        userPhone: userPhone || '',
        chatIds: Array.isArray(chatIds) ? chatIds : null,
        eventId: eventId || null
      }),
      signal: controller.signal
    });
    clearTimeout(timeoutId);

    const result = await response.json().catch(() => ({}));
    return {
      success: Boolean(response.ok && result.success),
      channel: 'telegram',
      telegramStatus: result.telegramStatus || (response.ok ? 'sent' : 'failed'),
      sentCount: result.sentCount || 0,
      message: result.message || (response.ok ? 'Telegram SOS alert sent.' : 'Telegram dispatch failed.')
    };
  } catch (err) {
    return {
      success: false,
      channel: 'telegram',
      telegramStatus: 'unreachable',
      message: err.message || 'Telegram service unreachable.'
    };
  }
};

/**
 * Share journey progress and expected arrival with trusted contacts
 */
export const shareJourneyProgress = async ({
  token,
  journeyTitle,
  destinationLabel,
  status = 'active',
  latitude,
  longitude,
  expectedArrivalAt,
  recipientEmail,
  recipientName,
  userName,
  notes
}) => {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 10000);

    const headers = {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    };
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const payload = {
      journeyTitle,
      destinationLabel: destinationLabel || '',
      status,
      latitude: latitude ?? null,
      longitude: longitude ?? null,
      expectedArrivalAt: expectedArrivalAt || null,
      recipientEmail,
      recipientName: recipientName || null,
      userName: userName || 'SecureHer User',
      notes: notes || null
    };

    const response = await fetch(`${API_BASE_URL}/api/journey/share`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
      signal: controller.signal
    });
    clearTimeout(timeoutId);

    const result = await response.json().catch(() => ({}));
    if (response.ok && result.success) {
      return {
        success: true,
        emailStatus: result.emailStatus || 'sent',
        recipient: recipientEmail,
        messageId: result.messageId,
        message: result.message || `Journey progress shared with ${recipientEmail}.`
      };
    }
    return {
      success: false,
      emailStatus: result.emailStatus || 'failed',
      recipient: recipientEmail,
      message: result.detail || result.message || 'Could not send journey update.'
    };
  } catch (err) {
    return {
      success: false,
      emailStatus: 'unreachable',
      recipient: recipientEmail,
      message: err.message || 'Network error while contacting journey sharing service.'
    };
  }
};
