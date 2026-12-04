/**
 * Permission Service
 * Unified, browser-compliant permission checking and requesting
 * Covers: Geolocation, Camera, Microphone, Notifications
 */

import { Capacitor } from '@capacitor/core';
import { Geolocation } from '@capacitor/geolocation';

export const isNativePlatform = () => {
  try {
    return Boolean(Capacitor && typeof Capacitor.isNativePlatform === 'function' && Capacitor.isNativePlatform());
  } catch (_) {
    return false;
  }
};

export const getLocationPlatformInfo = () => {
  const native = isNativePlatform();
  let platform = 'web';
  try {
    platform = Capacitor?.getPlatform?.() || 'web';
  } catch (_) {}

  const ua = typeof navigator !== 'undefined' ? (navigator.userAgent || '') : '';
  let os = 'Unknown';
  if (/Windows/i.test(ua)) os = 'Windows';
  else if (/Android/i.test(ua)) os = 'Android';
  else if (/iPhone|iPad|iPod/i.test(ua)) os = 'iOS';
  else if (/Mac OS/i.test(ua)) os = 'macOS';
  else if (/Linux/i.test(ua)) os = 'Linux';

  let browser = native ? 'Native App' : 'Browser';
  if (!native) {
    if (/Edg\//i.test(ua)) browser = 'Edge';
    else if (/Chrome\//i.test(ua) && !/Edg\//i.test(ua)) browser = 'Chrome';
    else if (/Firefox\//i.test(ua)) browser = 'Firefox';
    else if (/Safari\//i.test(ua) && !/Chrome\//i.test(ua)) browser = 'Safari';
  }

  return {
    isNative: native,
    platform,
    os,
    browser,
    environmentLabel: `${os} ${browser}`.trim(),
    provider: native ? 'Capacitor Native Geolocation (Android/iOS)' : 'HTML5 Browser Geolocation API'
  };
};

// Developer-only in-memory GPS diagnostics log (never sent to Firestore or SOS recipients)
const MAX_DIAGNOSTICS_LOG = 30;
const _gpsDiagnosticsLog = [];

const recordGpsDiagnostic = (entry) => {
  const record = {
    id: `${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
    loggedAt: new Date().toISOString(),
    ...entry
  };
  _gpsDiagnosticsLog.unshift(record);
  if (_gpsDiagnosticsLog.length > MAX_DIAGNOSTICS_LOG) {
    _gpsDiagnosticsLog.length = MAX_DIAGNOSTICS_LOG;
  }
  return record;
};

export const getGpsDiagnosticsLog = () => [..._gpsDiagnosticsLog];
export const getLastGpsDiagnostics = () => (_gpsDiagnosticsLog.length > 0 ? _gpsDiagnosticsLog[0] : null);
export const clearGpsDiagnosticsLog = () => {
  _gpsDiagnosticsLog.length = 0;
};

export const getDetailedLocationPermission = async () => {
  const { isNative, platform, provider } = getLocationPlatformInfo();
  if (isNative) {
    try {
      const status = await Geolocation.checkPermissions();
      const precise = status?.location === 'granted';
      const coarse = status?.coarseLocation === 'granted';
      const state = precise ? 'granted' : coarse ? 'coarse-only' : (status?.location || 'prompt');
      return { state, precise, coarse, platform, provider };
    } catch (_) {
      return { state: 'prompt', precise: false, coarse: false, platform, provider };
    }
  }
  if (!navigator?.permissions?.query) {
    return { state: 'unsupported', precise: false, coarse: false, platform, provider };
  }
  try {
    const permission = await navigator.permissions.query({ name: 'geolocation' });
    return {
      state: permission.state,
      precise: permission.state === 'granted',
      coarse: permission.state === 'granted',
      platform,
      provider
    };
  } catch (_) {
    return { state: 'prompt', precise: false, coarse: false, platform, provider };
  }
};

export const getPermissionStatus = async (name) => {
  if (name === 'geolocation' && isNativePlatform()) {
    const detailed = await getDetailedLocationPermission();
    return detailed.state;
  }
  if (typeof navigator === 'undefined' || !navigator.permissions || !navigator.permissions.query) {
    return 'unsupported';
  }
  try {
    const permission = await navigator.permissions.query({ name });
    return permission.state; // 'granted' | 'denied' | 'prompt'
  } catch (err) {
    // Some browsers do not support certain permission names in query()
    return 'prompt';
  }
};

export const LOCATION_MAX_AGE_MS = 120000; // 120 seconds maximum location age for safety-sensitive operations

export const ACCURACY_THRESHOLDS = {
  HIGH: 20,      // <= 20 meters: High accuracy (GPS satellite lock)
  MODERATE: 100  // <= 100 meters: Moderate accuracy (Wi-Fi / Cell triangulation)
  // > 100 meters: Poor accuracy (Coarse cell tower / IP geolocation)
};

/**
 * Validate geographic coordinates (rejects NaN, Infinity, non-numbers, and out-of-range values).
 */
export const isValidCoordinates = (latitude, longitude) => {
  return (
    typeof latitude === 'number' &&
    typeof longitude === 'number' &&
    Number.isFinite(latitude) &&
    Number.isFinite(longitude) &&
    latitude >= -90 &&
    latitude <= 90 &&
    longitude >= -180 &&
    longitude <= 180
  );
};

/**
 * Categorize GPS accuracy into High, Moderate, or Poor (engine internal).
 * High: <= 20m, Moderate: 21-100m, Poor: > 100m
 */
export const getAccuracyCategory = (accuracyMeters) => {
  if (accuracyMeters == null || isNaN(accuracyMeters)) return 'unknown';
  if (accuracyMeters <= ACCURACY_THRESHOLDS.HIGH) return 'high';
  if (accuracyMeters <= ACCURACY_THRESHOLDS.MODERATE) return 'moderate';
  return 'poor';
};

/**
 * Human-readable UI accuracy categories:
 * 0-10m: Very Good | 10-30m: Good | 30-100m: Approximate | >100m: Low Accuracy
 */
export const getAccuracyDisplayLabel = (accuracyMeters) => {
  if (accuracyMeters == null || !Number.isFinite(accuracyMeters) || accuracyMeters < 0) return 'Unknown';
  if (accuracyMeters <= 10) return 'Very Good';
  if (accuracyMeters <= 30) return 'Good';
  if (accuracyMeters <= 100) return 'Approximate';
  return 'Low Accuracy';
};

/**
 * Check if a location fix is fresh based on its timestamp.
 */
export const isLocationFresh = (locationOrTimestamp, maxAgeMs = LOCATION_MAX_AGE_MS) => {
  if (!locationOrTimestamp) return false;
  const ts = typeof locationOrTimestamp === 'number'
    ? locationOrTimestamp
    : locationOrTimestamp.timestamp;
  if (!ts) return false;
  const age = Date.now() - ts;
  return age >= 0 && age <= maxAgeMs;
};

/**
 * Normalizes and annotates a raw GeolocationPosition with quality metadata.
 */
export const formatLocationFix = (position, customOptions = {}) => {
  const coords = position?.coords || {};
  if (!isValidCoordinates(coords.latitude, coords.longitude)) {
    return null;
  }
  const timestamp = position.timestamp || Date.now();
  const accuracy = typeof coords.accuracy === 'number' && Number.isFinite(coords.accuracy)
    ? Math.round(coords.accuracy * 10) / 10
    : null;
  const ageMs = Math.max(0, Date.now() - timestamp);
  const maxAge = customOptions.maxAgeMs || LOCATION_MAX_AGE_MS;
  const isFresh = ageMs <= maxAge;

  return {
    latitude: coords.latitude,
    longitude: coords.longitude,
    accuracy,
    accuracyCategory: getAccuracyCategory(accuracy),
    heading: coords.heading ?? null,
    speed: coords.speed ?? null,
    altitude: coords.altitude ?? null,
    altitudeAccuracy: coords.altitudeAccuracy ?? null,
    timestamp,
    ageMs,
    isFresh,
    isStale: !isFresh,
    source: customOptions.source || 'gps',
    provider: customOptions.provider || getLocationPlatformInfo().provider,
    isApproximateOnly: Boolean(customOptions.isApproximateOnly)
  };
};

export const requestLocationAccess = async (options = {}) => {
  const {
    enableHighAccuracy = true,
    timeout = 30000,
    maximumAge = 0, // Always prefer a fresh hardware fix for safety operations
    maxAgeMs = LOCATION_MAX_AGE_MS
  } = options;

  const startedAt = Date.now();
  const { isNative, platform, provider } = getLocationPlatformInfo();
  const requestedMode = `enableHighAccuracy:${enableHighAccuracy}, maximumAge:${maximumAge}, timeout:${timeout}`;

  // 1. Native Android/iOS Capacitor Geolocation path
  if (isNative) {
    let perm = await getDetailedLocationPermission();
    if (perm.state === 'prompt' || perm.state === 'prompt-with-rationale') {
      try {
        const reqResult = await Geolocation.requestPermissions({
          permissions: ['location', 'coarseLocation']
        });
        const precise = reqResult?.location === 'granted';
        const coarse = reqResult?.coarseLocation === 'granted';
        perm = {
          ...perm,
          state: precise ? 'granted' : coarse ? 'coarse-only' : (reqResult?.location || 'denied'),
          precise,
          coarse
        };
      } catch (permErr) {
        recordGpsDiagnostic({
          provider,
          platform,
          requestedMode,
          permissionStatus: perm.state,
          durationMs: Date.now() - startedAt,
          error: permErr?.message || 'Native permission request failed'
        });
        throw new Error('Unable to request Android location permission. Enable Location in App Settings.');
      }
    }

    if (!perm.precise && !perm.coarse) {
      const msg = 'Location permission denied. Enable Precise Location in Android Settings > Apps > SecureHer > Permissions.';
      recordGpsDiagnostic({
        provider,
        platform,
        requestedMode,
        permissionStatus: perm.state,
        durationMs: Date.now() - startedAt,
        error: msg
      });
      const err = new Error(msg);
      err.code = 1;
      throw err;
    }

    const isApproximateOnly = !perm.precise && perm.coarse;
    try {
      const position = await Geolocation.getCurrentPosition({
        enableHighAccuracy: Boolean(enableHighAccuracy),
        timeout,
        maximumAge: 0
      });
      const fix = formatLocationFix(position, {
        maxAgeMs,
        source: isApproximateOnly ? 'android_coarse_only' : 'android_native_gps',
        provider: isApproximateOnly ? 'Android Native (Coarse/Approximate Only)' : 'Android Native GPS (FusedLocation)',
        isApproximateOnly
      });
      if (!fix) {
        throw new Error('Device returned invalid coordinates.');
      }
      recordGpsDiagnostic({
        provider: fix.provider,
        platform,
        requestedMode,
        permissionStatus: perm.state,
        isApproximateOnly,
        durationMs: Date.now() - startedAt,
        latitude: fix.latitude,
        longitude: fix.longitude,
        accuracy: fix.accuracy,
        timestamp: fix.timestamp,
        isFresh: fix.isFresh,
        isStale: fix.isStale,
        error: isApproximateOnly ? 'Approximate permission only — Precise GPS disabled in Android settings' : null
      });
      return fix;
    } catch (nativeErr) {
      const msg = nativeErr?.message || 'Android GPS unavailable. Ensure Location / GPS is turned ON and not restricted by Battery Saver.';
      recordGpsDiagnostic({
        provider,
        platform,
        requestedMode,
        permissionStatus: perm.state,
        isApproximateOnly,
        durationMs: Date.now() - startedAt,
        error: msg
      });
      const err = new Error(msg);
      err.code = nativeErr?.code;
      throw err;
    }
  }

  // 2. Web / Mobile Browser Geolocation API path (controlled acquisition window via watchPosition + clearWatch)
  const webPerm = await getDetailedLocationPermission();
  return new Promise((resolve, reject) => {
    if (typeof navigator === 'undefined' || !navigator.geolocation) {
      const msg = 'Geolocation is not supported by your browser.';
      recordGpsDiagnostic({
        provider,
        platform,
        requestedMode,
        permissionStatus: webPerm.state,
        durationMs: Date.now() - startedAt,
        error: msg
      });
      reject(new Error(msg));
      return;
    }

    let settled = false;
    let bestFix = null;
    let tempWatchId = null;
    let overallTimerId = null;
    let refineTimerId = null;

    const cleanup = () => {
      if (tempWatchId !== null) {
        try {
          navigator.geolocation.clearWatch(tempWatchId);
        } catch (_) {}
        tempWatchId = null;
      }
      if (overallTimerId !== null) {
        clearTimeout(overallTimerId);
        overallTimerId = null;
      }
      if (refineTimerId !== null) {
        clearTimeout(refineTimerId);
        refineTimerId = null;
      }
    };

    const finishSuccess = (fix) => {
      if (settled) return;
      settled = true;
      cleanup();
      recordGpsDiagnostic({
        provider: fix.provider || provider,
        platform,
        requestedMode,
        permissionStatus: 'granted',
        isApproximateOnly: false,
        durationMs: Date.now() - startedAt,
        latitude: fix.latitude,
        longitude: fix.longitude,
        accuracy: fix.accuracy,
        altitude: fix.altitude,
        altitudeAccuracy: fix.altitudeAccuracy,
        heading: fix.heading,
        speed: fix.speed,
        timestamp: fix.timestamp,
        isFresh: fix.isFresh,
        isStale: fix.isStale,
        error: null
      });
      resolve(fix);
    };

    const finishError = (error) => {
      if (settled) return;
      if (bestFix) {
        finishSuccess(bestFix);
        return;
      }
      settled = true;
      cleanup();
      let message = 'Unable to retrieve location.';
      switch (error?.code) {
        case 1: // PERMISSION_DENIED
          message = 'Location permission was denied. Enable Location and Precise Location in your browser site settings.';
          break;
        case 2: // POSITION_UNAVAILABLE
          message = 'Location information is currently unavailable. Check that device GPS / Location Services are enabled.';
          break;
        case 3: // TIMEOUT
          message = `Location request timed out after ${Math.round(timeout / 1000)}s while waiting for a fresh fix. Please retry.`;
          break;
        default:
          message = error?.message || message;
      }
      recordGpsDiagnostic({
        provider,
        platform,
        requestedMode,
        permissionStatus: error?.code === 1 ? 'denied' : webPerm.state,
        durationMs: Date.now() - startedAt,
        errorCode: error?.code ?? null,
        error: message
      });
      const customErr = new Error(message);
      customErr.code = error?.code;
      reject(customErr);
    };

    overallTimerId = setTimeout(() => {
      if (bestFix) finishSuccess(bestFix);
      else finishError({ code: 3 });
    }, timeout);

    try {
      tempWatchId = navigator.geolocation.watchPosition(
        (position) => {
          const fix = formatLocationFix(position, { maxAgeMs, source: 'gps', provider });
          if (!fix) return;

          if (
            !bestFix ||
            (fix.accuracy != null && (bestFix.accuracy == null || fix.accuracy < bestFix.accuracy)) ||
            (fix.timestamp > bestFix.timestamp && fix.accuracy != null && bestFix.accuracy != null && fix.accuracy <= bestFix.accuracy)
          ) {
            bestFix = fix;
          }

          // Resolve immediately once Good/Very Good (<= 30m) is achieved
          if (fix.accuracy != null && fix.accuracy <= 30) {
            finishSuccess(fix);
          } else if (refineTimerId === null) {
            // Collect readings for up to 5s to see if a tighter GNSS fix arrives, then stop watcher
            refineTimerId = setTimeout(() => {
              if (!settled && bestFix) finishSuccess(bestFix);
            }, 5000);
          }
        },
        (err) => {
          if (err?.code === 1 || !bestFix) {
            finishError(err);
          } else {
            finishSuccess(bestFix);
          }
        },
        {
          enableHighAccuracy: Boolean(enableHighAccuracy),
          maximumAge: 0,
          timeout
        }
      );
    } catch (_) {
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          const fix = formatLocationFix(pos, { maxAgeMs, source: 'gps', provider });
          if (fix) finishSuccess(fix);
          else finishError({ code: 2, message: 'Invalid coordinates returned.' });
        },
        (err) => finishError(err),
        {
          enableHighAccuracy: Boolean(enableHighAccuracy),
          maximumAge: 0,
          timeout
        }
      );
    }
  });
};

export const watchLocationAccess = (onSuccess, onError, options = {}) => {
  const {
    enableHighAccuracy = true,
    timeout = 20000,
    maximumAge = 0,
    maxAgeMs = LOCATION_MAX_AGE_MS
  } = options;

  const { isNative, platform, provider } = getLocationPlatformInfo();

  if (isNative) {
    let active = true;
    let nativeWatchId = null;

    Geolocation.checkPermissions()
      .then((perm) => {
        if (!active) return;
        const isApproximateOnly = perm?.location !== 'granted' && perm?.coarseLocation === 'granted';
        return Geolocation.watchPosition(
          { enableHighAccuracy, timeout, maximumAge },
          (position, err) => {
            if (!active) return;
            if (err) {
              recordGpsDiagnostic({
                provider,
                platform,
                requestedMode: `watch(enableHighAccuracy:${enableHighAccuracy},maximumAge:${maximumAge})`,
                permissionStatus: isApproximateOnly ? 'coarse-only' : (perm?.location || 'unknown'),
                isApproximateOnly,
                error: err.message || 'Android watch error'
              });
              if (onError) onError(err);
              return;
            }
            const fix = formatLocationFix(position, {
              maxAgeMs,
              source: isApproximateOnly ? 'android_coarse_watch' : 'android_native_watch',
              provider: isApproximateOnly ? 'Android Native (Coarse/Approximate Only)' : 'Android Native GPS (FusedLocation)',
              isApproximateOnly
            });
            if (fix && onSuccess) {
              recordGpsDiagnostic({
                provider: fix.provider,
                platform,
                requestedMode: `watch(enableHighAccuracy:${enableHighAccuracy},maximumAge:${maximumAge})`,
                permissionStatus: isApproximateOnly ? 'coarse-only' : 'granted',
                isApproximateOnly,
                latitude: fix.latitude,
                longitude: fix.longitude,
                accuracy: fix.accuracy,
                timestamp: fix.timestamp,
                isFresh: fix.isFresh,
                isStale: fix.isStale,
                error: null
              });
              onSuccess(fix);
            }
          }
        );
      })
      .then((wid) => {
        if (wid) nativeWatchId = wid;
      })
      .catch((err) => {
        if (onError) onError(err);
      });

    return {
      type: 'capacitor',
      cancel: () => {
        active = false;
        if (nativeWatchId !== null) {
          Geolocation.clearWatch({ id: nativeWatchId }).catch(() => {});
        }
      }
    };
  }

  if (typeof navigator === 'undefined' || !navigator.geolocation) {
    if (onError) onError(new Error('Geolocation is not supported.'));
    return null;
  }

  return navigator.geolocation.watchPosition(
    (position) => {
      const fix = formatLocationFix(position, { maxAgeMs, source: 'watch', provider });
      if (fix) {
        recordGpsDiagnostic({
          provider: fix.provider,
          platform,
          requestedMode: `watch(enableHighAccuracy:${enableHighAccuracy},maximumAge:${maximumAge})`,
          latitude: fix.latitude,
          longitude: fix.longitude,
          accuracy: fix.accuracy,
          timestamp: fix.timestamp,
          isFresh: fix.isFresh,
          isStale: fix.isStale,
          error: null
        });
        if (onSuccess) onSuccess(fix);
      }
    },
    (error) => {
      recordGpsDiagnostic({
        provider,
        platform,
        requestedMode: `watch(enableHighAccuracy:${enableHighAccuracy},maximumAge:${maximumAge})`,
        error: error?.message || `Geolocation error code ${error?.code}`
      });
      if (onError) onError(error);
    },
    {
      enableHighAccuracy,
      timeout,
      maximumAge
    }
  );
};

export const clearLocationWatch = (watchId) => {
  if (watchId === null || watchId === undefined) return;
  if (typeof watchId === 'object' && typeof watchId.cancel === 'function') {
    watchId.cancel();
    return;
  }
  if (typeof navigator !== 'undefined' && navigator.geolocation) {
    navigator.geolocation.clearWatch(watchId);
  }
};

export const requestCameraStream = async (videoConstraints = true) => {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    throw new Error('Camera access is not supported by your browser.');
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      video: videoConstraints,
      audio: false
    });
    return stream;
  } catch (error) {
    if (error.name === 'NotAllowedError' || error.name === 'PermissionDeniedError') {
      throw new Error('Camera permission denied. Please allow camera access in browser settings.');
    } else if (error.name === 'NotFoundError' || error.name === 'DevicesNotFoundError') {
      throw new Error('No camera hardware found on this device.');
    }
    throw error;
  }
};

export const requestMicrophoneStream = async () => {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    throw new Error('Microphone access is not supported by your browser.');
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: true,
      video: false
    });
    return stream;
  } catch (error) {
    if (error.name === 'NotAllowedError' || error.name === 'PermissionDeniedError') {
      throw new Error('Microphone permission denied.');
    }
    throw error;
  }
};

export const requestNotificationPermission = async () => {
  if (!('Notification' in window)) {
    return 'unsupported';
  }

  if (Notification.permission === 'granted') {
    return 'granted';
  }

  if (Notification.permission === 'denied') {
    return 'denied';
  }

  try {
    const permission = await Notification.requestPermission();
    return permission;
  } catch (err) {
    return 'denied';
  }
};

export const checkAllPermissions = async () => {
  const [geoState, cameraState, micState, notifState] = await Promise.all([
    getPermissionStatus('geolocation'),
    getPermissionStatus('camera'),
    getPermissionStatus('microphone'),
    ('Notification' in window) ? Notification.permission : 'unsupported'
  ]);

  return {
    location: geoState,
    camera: cameraState,
    microphone: micState,
    notifications: notifState
  };
};
