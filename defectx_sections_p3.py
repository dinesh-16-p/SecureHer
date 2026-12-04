import os
from reportlab.platypus import Paragraph, PageBreak, Spacer, Table, TableStyle, Image as RLImage
from defectx_report_styles import (
    BLACK, MarkerFlowable, make_data_table, make_equation, add_figure
)


def build_defectx_part3(story, S):
    # =========================================================================
    # CHAPTER 8: TESTING
    # =========================================================================
    story.append(MarkerFlowable('toc', 'c8'))
    story.append(Paragraph("CHAPTER 8", S['ChapterBanner']))
    story.append(Paragraph("8. TESTING", S['ChapterTitle']))

    story.append(MarkerFlowable('toc', 's8_1'))
    story.append(Paragraph("8.1 Testing Strategy", S['SecHeading']))
    story.append(Paragraph(
        "We evaluated SecureHer across four verification levels following the verification plan derived from our SRS [15]. Every automated script in the repository was executed directly against the final codebase during validation:",
        S['Body']
    ))
    story.append(Paragraph("• <b>Unit testing.</b> Validates standalone logic: phone normalization, GPS accuracy boundaries and freshness checks (test_gps_accuracy_engine.mjs), geodesic circle polygons (test_map_utils.mjs), epoch-based Trusted Journey midnight rollovers (test_trusted_journey_engine.mjs), and Web Crypto SHA-256 hashing.", S['BulletItem']))
    story.append(Paragraph("• <b>Integration &amp; contract testing.</b> Verifies multi-module contracts: Firebase JWT verification, Brevo REST payload mapping (with HTTP 201 provider acceptance), stale FCM device token cleanup, and native vs Web SMS fallback contracts (test_sos_flow.mjs, test_native_sms_sos.mjs, test_backend_endpoints.py).", S['BulletItem']))
    story.append(Paragraph("• <b>End-to-End (E2E) &amp; PWA system testing.</b> Runs complete multi-stage user flows covering auth UID isolation, zero fake coordinate guarantees, SOS deduplication, siren autoplay reporting, and PWA manifest/Service Worker checks (test_e2e_integration.mjs, test_pwa_validation.mjs).", S['BulletItem']))
    story.append(Paragraph("• <b>Browser UI &amp; viewport testing.</b> Automated Playwright headless Chromium checks against the live deployed site (https://her-a955f.web.app) verify public landing views, invalid-credential error messages, input validation, protected route redirects, and 375x667 mobile responsiveness (run_browser_public_test.mjs).", S['BulletItem']))

    story.append(MarkerFlowable('toc', 's8_2'))
    story.append(Paragraph("8.2 Test Cases", S['SecHeading']))
    story.append(Paragraph(
        "Table 8.1 documents 15 representative test cases spanning authentication, geolocation, multi-channel SOS dispatch, Trusted Journey escalation, nearby civic search, evidence hashing, and PWA readiness. All 57 assertions across the 8 automated Node/Python scripts passed cleanly (0 failures).",
        S['Body']
    ))
    story.append(MarkerFlowable('tab', 't8_1'))
    story.append(Paragraph("<i>Table 8.1: Test cases, actual results and evidence</i>", S['TableTitle']))
    t8_1_rows = [
        ("TC-01", "Sign up or log in with valid email/password & edit profile", "Authenticated dashboard opens; editable profile inputs retain focus on typing.", "Pass", "Auth UI, Code"),
        ("TC-02", "Log in with unregistered email/password", "Friendly error displayed: 'Invalid email or password.'", "Pass", "Fig. 7.1"),
        ("TC-03", "Submit blank login form", "Browser form validation halts empty submit cleanly.", "Pass", "Fig. 7.9"),
        ("TC-04", "Visit /dashboard without authentication", "ProtectedRoute redirects immediately to /login.", "Pass", "Playwright run"),
        ("TC-05", "Evaluate GPS accuracy thresholds (5m, 50m, 350m, null)", "5m->high, 50m->moderate, 350m->poor, null->unknown; 120s freshness verified.", "Pass", "GPS Suite (4/4)"),
        ("TC-06", "Deny GPS permission during SOS trigger", "Dispatches coordinate-unavailable note; ZERO fake Mumbai defaults emitted.", "Pass", "E2E & SOS Suite"),
        ("TC-07", "Generate 64-vertex GeoJSON circle with invalid/valid args", "Null/negative inputs return empty collection; valid input yields Polygon.", "Pass", "Map Suite (3/3)"),
        ("TC-08", "Trigger rapid double-click on SOS button", "In-flight lock produces exactly one SOS event without duplicate spam.", "Pass", "SOS Suite (13/13)"),
        ("TC-09", "Dispatch native SMS vs browser Web PWA fallback", "Native uses DirectSmsPlugin; Web cleanly returns unsupported_platform + sms: URI.", "Pass", "SMS Suite (7/7)"),
        ("TC-10", "POST /api/sos/email with mocked Brevo HTTP 201", "Classified as provider_accepted with messageId; missing token rejected 401.", "Pass", "Backend (10/10)"),
        ("TC-11", "POST /api/sos/push with expired FCM registration token", "Expired token automatically detected and pruned without crashing batch.", "Pass", "Backend (10/10)"),
        ("TC-12", "Start Trusted Journey at 11:30 PM targeting 12:15 AM (00:15)", "Midnight rollover advances date +1 day; completed journeys suppress overdue alarms.", "Pass", "Journey (5/5)"),
        ("TC-13", "Play Web Audio siren when AudioContext is suspended", "Reports autoplay_blocked honestly and recovers on user resume() interaction.", "Pass", "E2E & SOS Suite"),
        ("TC-14", "Query Overpass civic POIs within 10 km under mirror errors", "Falls back cleanly across 4 mirrors + local helpline entries (112/102/108/1091).", "Pass", "Nearby Code"),
        ("TC-15", "Validate PWA manifest, sw.js & offline.html + Flip camera SHA-256", "All 5 PWA checks pass (0 errors); back/front camera toggle computes SHA-256.", "Pass", "PWA (5/5), Fig. 7.10"),
    ]
    story.append(make_data_table(["ID", "Input / Scenario", "Actual Result", "Status", "Evidence"], t8_1_rows, [40, 125, 175, 45, 75], S))
    story.append(Spacer(1, 6))

    story.append(MarkerFlowable('toc', 's8_3'))
    story.append(Paragraph("8.3 Traceability to Requirements", S['SecHeading']))
    story.append(Paragraph(
        "Every test case maps directly to our requirements (Chapter 5) and use cases (Figure 6.4): TC-01 to TC-04 verify Auth and Profile integrity (FR-01 to FR-04, UC-01, UC-02, NFR-05). TC-05 to TC-07 verify Geolocation accuracy, zero coordinate fabrication, and MapLibre safety (FR-05 to FR-09, UC-04). TC-08 to TC-11 and TC-13 verify SOS fan-out, Android SmsManager / RFC 5724 fallback, Brevo REST contracts, FCM pruning, and siren autoplay recovery (FR-10 to FR-15, FR-24, UC-03). TC-12 covers Trusted Journey overnight math (FR-16, FR-17, UC-05), while TC-14 and TC-15 cover 10 km Overpass POI discovery, Flip Camera evidence hashing, and PWA offline compliance (FR-18 to FR-23, UC-06 to UC-09).",
        S['Body']
    ))

    story.append(MarkerFlowable('toc', 's8_4'))
    story.append(Paragraph("8.4 Verification Evaluation & Quantitative Metrics", S['SecHeading']))
    story.append(Paragraph(
        "This section summarizes observed automated verification pass rates, codebase distribution across modules, and our analytical multi-channel delivery survivability equations:",
        S['Body']
    ))
    story.append(make_equation("Verification Pass Rate = Passed Checks / Total Executed Checks", "(Eq. 8.1)", S))
    story.append(make_equation("Composite Channel Failure Prob: <i>P</i><sub>f</sub>(Composite) = <i>P</i><sub>f</sub>(SMS) × <i>P</i><sub>f</sub>(Email)", "(Eq. 8.2)", S))
    story.append(make_equation("Analytical Survivability: <i>A</i><sub>dual</sub> = 1 &minus; <i>P</i><sub>f</sub>(Composite)", "(Eq. 8.3)", S))
    story.append(make_equation("Core Logic Share = Core KLOC / Total Repository KLOC", "(Eq. 8.4)", S))

    add_figure(story, "f8_1", "Figure 8.1: Automated Verification Suite Execution Summary (57/57 Checks Passed)",
               "Project_Reports/defectx_figs/fig8_1_suites.png", 440, 195, S)
    add_figure(story, "f8_2", "Figure 8.2: Measured Codebase LOC Distribution (16.6 KLOC) and Analytical Channel Survivability (Eq. 8.3)",
               "Project_Reports/defectx_figs/fig8_2_reliability.png", 450, 185, S)

    story.append(MarkerFlowable('tab', 't8_2'))
    story.append(Paragraph("<i>Table 8.2: Overall automated verification suite performance</i>", S['TableTitle']))
    t8_2_rows = [
        ("Frontend Unit & Logic Suites (JS/MJS)", "7 scripts (E2E, SOS, SMS, Journey, GPS, Map, PWA)", "47", "47", "0", "100.0%"),
        ("Backend FastAPI Contract Suite (Python)", "1 script (test_backend_endpoints.py, mocked SDK)", "10", "10", "0", "100.0%"),
        ("Combined Verified Repository Suites", "8 executable test harnesses", "57", "57", "0", "100.0%"),
    ]
    story.append(make_data_table(["Suite Group", "Execution Scope", "Checks", "Passed", "Failed", "Pass Rate"], t8_2_rows, [115, 165, 45, 45, 40, 50], S))
    story.append(Spacer(1, 6))

    story.append(MarkerFlowable('tab', 't8_3'))
    story.append(Paragraph("<i>Table 8.3: Analytical communication channel failure probability (assuming independent failures)</i>", S['TableTitle']))
    t8_3_rows = [
        ("Single Channel: FCM Push Only", "Assumed IP / Doze failure Pf = 0.12", "88.0% analytical survivability"),
        ("Single Channel: Brevo Email Only", "Assumed packet-data outage Pf = 0.08", "92.0% analytical survivability"),
        ("Single Channel: Native SMS Only", "Assumed RF / SIM blackout Pf = 0.05", "95.0% analytical survivability"),
        ("Dual Channel: Native SMS + Brevo Email", "Composite Pf = 0.05 x 0.08 = 0.004", "99.6% analytical survivability"),
    ]
    story.append(make_data_table(["Dispatch Configuration", "Analytical Failure Model", "Composite Availability"], t8_3_rows, [155, 165, 140], S))
    story.append(Spacer(1, 6))

    story.append(MarkerFlowable('tab', 't8_4'))
    story.append(Paragraph("<i>Table 8.4: Source file distribution across architectural layers (measured)</i>", S['TableTitle']))
    t8_4_rows = [
        ("Safety Pages (11 UI Views)", "11 JSX files (SOS, Location, Journey, Nearby, Evidence, etc.)", "6,222 lines"),
        ("Components, Auth & Landing Views", "24 JSX + 2 CSS files (Layout, Auth, Landing, Common UI)", "5,082 lines"),
        ("Services, Utilities & Bridges", "12 JS files (Permission, SMS, Map, Journey, API, Crypto, PDF)", "3,156 lines"),
        ("React Contexts & Routing", "6 JSX files (AuthContext, SafetyContext, AppRoutes, Guards)", "1,222 lines"),
        ("Backend FastAPI & Android Java", "backend/main.py (795 lines) + DirectSmsPlugin.java (142 lines)", "937 lines"),
        ("Total Measured Source Base", "64 core source files across Web, Python & Java", "16,619 lines (16.6 KLOC)"),
    ]
    story.append(make_data_table(["Architectural Layer", "Files Covered", "Measured LOC"], t8_4_rows, [145, 220, 95], S))
    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>Scope note on metrics.</b> All 57 automated test checks and the Vite 5.4.21 production build outputs were executed and directly observed on the final codebase. Analytical channel survivability percentages (Table 8.3) are mathematical probabilities computed from Eq. 8.2 assuming independent baseband/IP transport failure rates, and backend tests mock external Brevo/Firebase network calls locally; multi-carrier RF drive-tests in live cellular dead zones remain an operational deployment check.",
        S['Body']
    ))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 9: RISK ANALYSIS
    # =========================================================================
    story.append(MarkerFlowable('toc', 'c9'))
    story.append(Paragraph("CHAPTER 9", S['ChapterBanner']))
    story.append(Paragraph("9. RISK ANALYSIS", S['ChapterTitle']))

    story.append(MarkerFlowable('toc', 's9_1'))
    story.append(Paragraph("9.1 Identified Risks and Mitigation", S['SecHeading']))
    story.append(Paragraph(
        "Operational, security, and connectivity risks identified during design and verification are catalogued in Table 9.1 alongside Likelihood (L), Impact (I), and implemented mitigations.",
        S['Body']
    ))
    story.append(MarkerFlowable('tab', 't9_1'))
    story.append(Paragraph("<i>Table 9.1: Risk register</i>", S['TableTitle']))
    t9_1_rows = [
        ("R1", "Cellular data blackout blocks cloud APIs", "H / H", "Use Capacitor DirectSmsPlugin (Android SmsManager) on carrier signaling channel + Promise.allSettled non-blocking fan-out."),
        ("R2", "Browser blocks background silent SMS in PWA", "H / M", "Detect platform transparently and surface pre-filled RFC 5724 sms: URI link plus direct 112 dialer."),
        ("R3", "Public Overpass servers return CORS / HTTP 406 errors", "H / M", "Cycle across 4 CORS-enabled Overpass GET mirrors; fall back to local verified helpline coordinates (112/102/108/1091)."),
        ("R4", "Indoor multipath causes stale or inaccurate GPS fix", "M / H", "Enforce 120s freshness bounds; tag [Stale Fix]; let user drag MapLibre calibration pin + query Nominatim."),
        ("R5", "Hardcoded default city coordinates mislead responders", "M / H", "Prohibited zero-fake-coordinate invariant verified across E2E, SOS & SMS test suites."),
        ("R6", "Accidental SOS trigger from pocket/edge touch", "M / M", "Require 3-second Press & Hold activation on SOS trigger with deduplication concurrency lock."),
        ("R7", "Web Audio siren blocked by browser autoplay policy", "M / M", "Check AudioContext.state === 'suspended', report autoplay_blocked honestly, and expose 1-tap resume."),
        ("R8", "Cross-tenant contact or location leakage", "L / H", "Enforce Firebase Auth JWT verification on FastAPI and strict /users/{uid} Firestore security rules."),
        ("R9", "Overnight journey triggers false alarm at midnight", "M / M", "Epoch-based modulo arithmetic adds +1 calendar day when arrival crosses 00:00; completed trips guarded."),
        ("R10", "Evidence tampering after incident capture", "L / H", "Compute Web Crypto SHA-256 checksum at capture time and allow post-capture byte re-verification."),
        ("R11", "MapLibre sprite missing crashes vector rendering", "M / M", "Dynamic configureMapMissingImageResolver synthesizes transparent RGBA pixel fallback buffers."),
        ("R12", "Single device/battery exhaustion during commute", "M / M", "Dual offline LocalStorage caching + low-overhead Service Worker shell with offline helpline access."),
    ]
    story.append(make_data_table(["No.", "Risk", "L / I", "Mitigation"], t9_1_rows, [30, 145, 45, 240], S))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 10: LIMITATION AND FUTURE SCOPE
    # =========================================================================
    story.append(MarkerFlowable('toc', 'c10'))
    story.append(Paragraph("CHAPTER 10", S['ChapterBanner']))
    story.append(Paragraph("10. LIMITATION AND FUTURE SCOPE", S['ChapterTitle']))

    story.append(MarkerFlowable('toc', 's10_1'))
    story.append(Paragraph("10.1 Limitations", S['SecHeading']))
    story.append(Paragraph("To ensure honest engineering reporting, key limitations of the current build are stated clearly:", S['Body']))
    lims = [
        "<b>Browser sandbox constraint on SMS.</b> Standard mobile browsers forbid silent background SMS; full automated SMS delivery requires installing the native Android Capacitor APK with SEND_SMS permission.",
        "<b>Active JS lifecycle for web timers.</b> Inside mobile browsers, JavaScript interval watchdogs pause when a user force-closes the browser tab or OS memory managers suspend background tabs.",
        "<b>Mocked external providers in CI unit tests.</b> While production wiring to Brevo and Firebase is live, backend endpoint tests mock SMTP/Admin SDK responses offline.",
        "<b>Overpass API public rate limits.</b> High concurrent spatial bursts against public Overpass mirrors can hit rate limits, triggering the static emergency helpline fallback.",
        "<b>Local evidence storage quota.</b> Photos and short videos hashed in the Evidence Vault reside inside browser LocalStorage/IndexedDB rather than unlimited remote object storage.",
        "<b>Not a certified emergency agency gateway.</b> SecureHer alerts trusted contacts and provides 112/1091 tel: quick-dial links rather than directly injecting packets into police Computer-Aided Dispatch servers.",
    ]
    for lm in lims:
        story.append(Paragraph(f"•&nbsp;&nbsp;{lm}", S['BulletItem']))

    story.append(MarkerFlowable('toc', 's10_2'))
    story.append(Paragraph("10.2 Future Scope", S['SecHeading']))
    story.append(Paragraph("Planned enhancements for subsequent releases are summarized in Table 10.1.", S['Body']))
    story.append(MarkerFlowable('tab', 't10_1'))
    story.append(Paragraph("<i>Table 10.1: Planned future enhancements</i>", S['TableTitle']))
    t10_1_rows = [
        ("Bluetooth Low Energy (BLE) panic wearable", "Discrete physical trigger via ring/wristband when the phone remains inside a bag."),
        ("On-device acoustic distress classifier (TFLite)", "Hands-free trigger recognition on screams or distress keywords while respecting privacy."),
        ("Native Android WorkManager foreground service", "Persist Trusted Journey overdue checks reliably even when the screen sleeps for hours."),
        ("Encrypted Cloud Storage sync for large videos", "Offload long MP4 clips with SHA-256 manifests when broadband reconnects."),
        ("Safe-route lighting & crowd heatmaps", "Suggest transit paths weighted by street illumination and municipal safety indicators."),
        ("Institutional ERSS 112 / campus CAD webhook", "Stream structured JSON distress telemetry directly to university security or municipal control rooms."),
    ]
    story.append(make_data_table(["Enhancement", "Expected Benefit"], t10_1_rows, [195, 265], S))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 11: USER MANUAL
    # =========================================================================
    story.append(MarkerFlowable('toc', 'c11'))
    story.append(Paragraph("CHAPTER 11", S['ChapterBanner']))
    story.append(Paragraph("11. USER MANUAL", S['ChapterTitle']))
    story.append(Paragraph(
        "This chapter guides commuters through installing, logging into, and operating SecureHer across both Web PWA browsers and Android handsets.",
        S['Body']
    ))

    story.append(MarkerFlowable('toc', 's11_1'))
    story.append(Paragraph("11.1 Installation", S['SecHeading']))
    story.append(Paragraph("1.&nbsp;&nbsp;<b>Web / PWA Browser Access:</b> Open https://her-a955f.web.app in Google Chrome, Edge, or Safari and tap 'Install App' / 'Add to Home Screen' when prompted.", S['NumberItem']))
    story.append(Paragraph("2.&nbsp;&nbsp;<b>Native Android APK:</b> Build or sideload app-release.apk via Capacitor (<i>npx cap sync android</i>) to unlock direct background hardware SMS telephony.", S['NumberItem']))
    story.append(Paragraph("3.&nbsp;&nbsp;Grant Location, Camera, Microphone, Notifications, and SMS permissions when requested.", S['NumberItem']))

    story.append(MarkerFlowable('toc', 's11_2'))
    story.append(Paragraph("11.2 Logging In and Managing Profile", S['SecHeading']))
    story.append(Paragraph("1.&nbsp;&nbsp;Sign in on the Login Screen (Figure 11.1) using Email/Password or 'Continue with Google', or register via 'Create Account' (Figure 11.2).", S['NumberItem']))
    story.append(Paragraph("2.&nbsp;&nbsp;Navigate to the Profile section to edit your full name, phone, blood group, medical notes, and default safety message.", S['NumberItem']))
    add_figure(story, "f11_1", "Figure 11.1: Login Screen", "test-evidence/phase-6/02-authentication-login.png", 380, 210, S)
    add_figure(story, "f11_2", "Figure 11.2: Create Account & Emergency Contact Setup Screen", "test-evidence/phase-6/02-signup-viewport.png", 380, 215, S)

    story.append(MarkerFlowable('toc', 's11_3'))
    story.append(Paragraph("11.3 Activating Emergency SOS", S['SecHeading']))
    story.append(Paragraph("1.&nbsp;&nbsp;Open the SOS module from the sidebar or bottom mobile navigation (Figure 11.3) and add at least one verified Emergency Contact (phone + email).", S['NumberItem']))
    story.append(Paragraph("2.&nbsp;&nbsp;Press and hold the SOS button for 3 seconds (or trigger directly in the SOS hub) to start the acoustic siren and fan out SMS + Brevo Email + FCM Push.", S['NumberItem']))
    story.append(Paragraph("3.&nbsp;&nbsp;If indoor GPS drifts, open Location Map and drag the marker to your exact building entrance before sending.", S['NumberItem']))

    story.append(MarkerFlowable('toc', 's11_4'))
    story.append(Paragraph("11.4 Starting Trusted Journey and Locating Nearby Services", S['SecHeading']))
    story.append(Paragraph("1.&nbsp;&nbsp;In Trusted Journey, enter your destination and expected arrival time (supports trips crossing midnight), then tap 'Start Journey'. Tap 'I Arrived Safely' upon completion.", S['NumberItem']))
    story.append(Paragraph("2.&nbsp;&nbsp;In Nearby Services, select Police Stations, Hospitals, or Fire Stations with a 10 km search radius to view Haversine-sorted facilities with 1-tap call and Google Maps links.", S['NumberItem']))

    story.append(MarkerFlowable('toc', 's11_5'))
    story.append(Paragraph("11.5 Evidence Vault and Incident Reports", S['SecHeading']))
    story.append(Paragraph("1.&nbsp;&nbsp;Open Evidence Camera to record photos or video clips; tap 'Flip Camera' to toggle between the rear camera ('environment') and selfie camera ('user').", S['NumberItem']))
    story.append(Paragraph("2.&nbsp;&nbsp;Inspect SHA-256 digests inside Evidence History, verify file integrity anytime, and export structured A4 PDF reports from Incident Reports.", S['NumberItem']))

    story.append(MarkerFlowable('toc', 's11_6'))
    story.append(Paragraph("11.6 Fake Call Disguise and Helplines", S['SecHeading']))
    story.append(Paragraph(
        "Use Fake Call from the Safety menu to schedule a disguised incoming call (e.g., 'Mom' or 'Control Room') after 5–30 seconds to safely step away from uncomfortable situations, or open Emergency Helplines (Figure 11.4) for 1-tap 112 / 1091 dialing.",
        S['Body']
    ))
    add_figure(story, "f11_3", "Figure 11.3: Mobile Viewport Safety Access & Sign-In", "test-evidence/phase-6/09-mobile-viewport-login.png", 170, 290, S)
    add_figure(story, "f11_4", "Figure 11.4: Emergency Helplines Footer (112 & 1091 Direct Access)", "Project_Reports/screenshots/landing_cta_footer.png", 390, 210, S)

    story.append(MarkerFlowable('toc', 's11_7'))
    story.append(Paragraph("11.7 Settings, Permissions and Offline Fallback", S['SecHeading']))
    story.append(Paragraph(
        "Use Settings &amp; Permissions to inspect live browser/OS grants for Location, Camera, Microphone, and Notifications. During total internet blackouts, the Service Worker serves offline.html with instant national emergency dial links.",
        S['Body']
    ))

    story.append(MarkerFlowable('toc', 's11_8'))
    story.append(Paragraph("11.8 Important Notice", S['SecHeading']))
    story.append(Paragraph(
        "SecureHer is an emergency communication, journey-monitoring, and evidence-preservation aid. It assists commuters and trusted contacts during distress, and does not replace official police, ambulance (112 / 102 / 108), or women’s helpline (1091) authorities.",
        S['Body']
    ))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 12: BIBLIOGRAPHY (NUMBERED [1]-[16], NO BULLETS, NO TRAILING PARA!)
    # =========================================================================
    story.append(MarkerFlowable('toc', 'c12'))
    story.append(Paragraph("CHAPTER 12", S['ChapterBanner']))
    story.append(Paragraph("12. BIBLIOGRAPHY", S['ChapterTitle']))
    story.append(Spacer(1, 4))

    bib_entries = [
        ("[1]", "National Crime Records Bureau (NCRB), “Crime in India — Annual Statistics Report,” Ministry of Home Affairs, Government of India, 2023."),
        ("[2]", "3GPP, “Technical Realization of the Short Message Service (SMS),” 3GPP TS 23.040 Release 17, European Telecommunications Standards Institute (ETSI), 2022."),
        ("[3]", "World Wide Web Consortium (W3C), “Geolocation API Specification (2nd Edition),” W3C Recommendation, 2016."),
        ("[4]", "MapLibre Organization, “MapLibre GL JS Documentation and Vector Style Specification,” [Online]. Available: https://maplibre.org/"),
        ("[5]", "Internet Engineering Task Force (IETF), “The ‘sms’ URI Scheme,” RFC 5724, Jan. 2010."),
        ("[6]", "Internet Engineering Task Force (IETF), “Internet Message Format,” RFC 5322, Oct. 2008."),
        ("[7]", "IEEE Recommended Practice for Software Requirements Specifications, IEEE Std 830-1998, 1998."),
        ("[8]", "Systems and software engineering — Life cycle processes — Requirements engineering, ISO/IEC/IEEE Std 29148:2018, 2018."),
        ("[9]", "OpenStreetMap Contributors, “Overpass API and Nominatim Geocoding Reference,” [Online]. Available: https://wiki.openstreetmap.org/wiki/Overpass_API"),
        ("[10]", "Brevo Inc., “Brevo Transactional Email REST API v3 Reference Documentation,” [Online]. Available: https://developers.brevo.com/"),
        ("[11]", "Ionic Framework, “Capacitor 6 Native Android Plugin & Runtime Documentation,” [Online]. Available: https://capacitorjs.com/docs"),
        ("[12]", "B. W. Boehm, Software Engineering Economics. Englewood Cliffs, NJ, USA: Prentice-Hall, 1981."),
        ("[13]", "Google Firebase, “Firebase Authentication, Cloud Firestore & Cloud Messaging Documentation,” [Online]. Available: https://firebase.google.com/docs"),
        ("[14]", "Ministry of Law and Justice, “The Digital Personal Data Protection Act, 2023 (No. 22 of 2023),” The Gazette of India, Aug. 2023."),
        ("[15]", "I. Sommerville, Software Engineering, 10th ed. Harlow, U.K.: Pearson, 2015."),
        ("[16]", "Google Developers, “Progressive Web Apps & Service Worker Caching Architecture,” [Online]. Available: https://web.dev/explore/progressive-web-apps"),
    ]
    bib_rows = [[Paragraph(num, S['BibNum']), Paragraph(txt, S['BibText'])] for num, txt in bib_entries]
    t_bib = Table(bib_rows, colWidths=[34, 426])
    t_bib.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2),
    ]))
    story.append(t_bib)
    # Deliberately NO paragraph below references as instructed by HOD!
