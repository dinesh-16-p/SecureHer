/**
 * SecureHer AI Service Client
 * Routes user queries through the hybrid backend /api/ai endpoint
 * (Controlled SecureHer logic + Gemini API fallback)
 */

import { auth } from '../firebase/firebase';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'https://secure-her-pi.vercel.app';

export const queryAI = async (prompt, userContext = {}) => {
  if (!prompt || !prompt.trim()) {
    return { reply: 'Please enter a question or query.' };
  }

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 10000);

    const headers = {
      'Content-Type': 'application/json',
      'Accept': 'application/json'
    };

    if (auth?.currentUser && typeof auth.currentUser.getIdToken === 'function') {
      try {
        const token = await auth.currentUser.getIdToken();
        if (token) {
          headers['Authorization'] = `Bearer ${token}`;
        }
      } catch (tokErr) {
        console.warn('AI token retrieval note:', tokErr.message);
      }
    }

    const response = await fetch(`${API_BASE_URL}/api/ai`, {
      method: 'POST',
      headers,
      body: JSON.stringify({ prompt, userContext }),
      signal: controller.signal
    });
    clearTimeout(timeoutId);

    if (response.ok) {
      const data = await response.json();
      return {
        reply: data.reply || 'No response returned.',
        source: data.source || 'ai'
      };
    } else {
      // Controlled client-side fallback if backend AI is unavailable
      return getClientControlledFallback(prompt, userContext);
    }
  } catch (err) {
    return getClientControlledFallback(prompt, userContext);
  }
};

const getClientControlledFallback = (prompt, userContext) => {
  const p = prompt.toLowerCase();

  if (p.includes('sos') || p.includes('danger') || p.includes('help') || p.includes('emergency')) {
    return {
      source: 'client_fallback',
      reply: '🚨 **IMMEDIATE EMERGENCY GUIDANCE:** If you feel unsafe or threatened, press the **Emergency SOS button** in SecureHer or call national emergency services at **112** (or Women Helpline **1091**). Head immediately to a safe, populated area.'
    };
  }

  if (p.includes('journey') || p.includes('trip') || p.includes('travel')) {
    return {
      source: 'client_fallback',
      reply: '🚗 **Trusted Journey:** Go to **Safety → Trusted Journey** to log your trip, expected arrival ETA, and share live GPS progress with trusted contacts.'
    };
  }

  if (p.includes('contact') || p.includes('add')) {
    return {
      source: 'client_fallback',
      reply: '👥 **Emergency Contacts:** Navigate to **Safety → Emergency Contacts** to configure trusted contacts who will receive automatic SOS emails with your live coordinates.'
    };
  }

  return {
    source: 'client_fallback',
    reply: 'I am your SecureHer Safety Assistant. For immediate emergencies, use **Emergency SOS** or dial **112**. Navigate to Safety Tools, Community, or Profile using the menu.'
  };
};
