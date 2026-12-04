import os
from reportlab.platypus import Paragraph, PageBreak, Spacer, Table, TableStyle, Image as RLImage
from defectx_report_styles import (
    BLACK, MarkerFlowable, make_data_table, make_algo_box, make_equation, add_figure
)


def build_defectx_part2(story, S):
    # =========================================================================
    # CHAPTER 6: DESIGN AND PLANNING
    # =========================================================================
    story.append(MarkerFlowable('toc', 'c6'))
    story.append(Paragraph("CHAPTER 6", S['ChapterBanner']))
    story.append(Paragraph("6. DESIGN AND PLANNING", S['ChapterTitle']))

    story.append(MarkerFlowable('toc', 's6_1'))
    story.append(Paragraph("6.1 System Design and Analysis", S['SecHeading']))

    story.append(Paragraph("6.1.1 Architecture", S['SubSecHeading']))
    story.append(Paragraph(
        "SecureHer is organized into a decoupled four-layer reactive architecture (Figure 6.1). The presentation layer hosts responsive React 18 views rendered inside mobile/desktop browsers or a Capacitor WebView. The application layer manages authentication contexts, SOS state deduplication, midnight-rollover journey math, and report exports. The safety engine and edge telematics layer handles GNSS satellite acquisition, MapLibre vector cartography, Android SmsManager JNI bridging, FastAPI/Brevo email dispatch, and Web Audio/MediaRecorder capture. The data and persistence layer isolates user profiles, contacts, safety events, and SHA-256 evidence vaults across Cloud Firestore and offline browser storage.",
        S['Body']
    ))
    add_figure(story, "f6_1", "Figure 6.1: High-Level System Architecture",
               "Project_Reports/defectx_figs/fig6_1_architecture.png", 445, 290, S)
    story.append(Paragraph(
        "<b>How to read Figure 6.1.</b> The diagram stacks four logical layers where each tier communicates strictly with adjacent layers. "
        "<b>Presentation layer:</b> contains the primary React 18 views rendered on mobile and desktop browsers—Landing &amp; Auth, Safety Dashboard, "
        "1-Tap/Hold-3s SOS, Trusted Journey, Nearby Civic Services, Evidence Vault &amp; PDF Reports, and Profile &amp; Fake Call. "
        "<b>Application layer:</b> manages Firebase JWT authentication state (<i>AuthContext</i>), SOS debounce locks and channel orchestration "
        "(<i>SafetyContext</i>), midnight-rollover epoch calculations (<i>JourneyTimeUtils</i>), and structured report serialization (<i>jsPDF + SHA-256</i>). "
        "<b>Safety Engine &amp; Edge Telematics layer:</b> encapsulates hardware GNSS polling, MapLibre dynamic missing-sprite resolution, native Android JNI "
        "telephony (<i>DirectSmsPlugin</i>), FastAPI/Brevo email REST dispatch, Web Audio sawtooth siren synthesis, and dual-camera MediaRecorder streams. "
        "<b>Data &amp; Persistence layer:</b> isolates user documents under <i>/users/{uid}</i> subcollections in Cloud Firestore mirrored with offline browser caches.",
        S['Body']
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("6.1.2 Processing pipeline", S['SubSecHeading']))
    story.append(Paragraph(
        "When a user holds the 3-second SOS activator (or when a Trusted Journey exceeds its expected arrival epoch), execution traverses the ordered "
        "multi-channel pipeline shown in Figure 6.2. Rather than halting on network errors, every transmission channel evaluates independently.",
        S['Body']
    ))
    add_figure(story, "f6_2", "Figure 6.2: Multi-Channel SOS & Telemetry Processing Pipeline",
               "Project_Reports/defectx_figs/fig6_2_pipeline.png", 455, 200, S)
    story.append(Paragraph(
        "<b>Walking through Figure 6.2.</b> (1) The commuter triggers SOS via the 3-second hold button or Journey countdown expiry. "
        "(2) Progressive geolocation checks the 120-second freshness window and targets &le; 20 m GNSS accuracy without fabricating fake fallback locations. "
        "(3) The platform gate checks <i>Capacitor.isNativePlatform()</i> to branch between Android telephony and browser fallback. "
        "(4) The Web Audio synthesizer immediately emits a 750–1200 Hz dual-tone siren while checking for browser autoplay policies. "
        "(5)–(6) Parallel asynchronous branches inside <i>Promise.allSettled()</i> enqueue native cellular GSM SMS via <i>DirectSmsPlugin</i>, post HTML alerts to Brevo REST v3, "
        "send FCM push notifications to paired guardian devices, compute SHA-256 checksums for captured evidence, and persist an immutable Firestore audit document.",
        S['Body']
    ))

    story.append(MarkerFlowable('tab', 't6_1'))
    story.append(Paragraph("<i>Table 6.1: Key algorithm and system parameters (from the SRS)</i>", S['TableTitle']))
    t6_1_rows = [
        ("SOS activation hold duration", "3,000 ms press-and-hold guard on landing/home activator (plus direct trigger in SOS hub)"),
        ("Location freshness limit", "LOCATION_MAX_AGE_MS = 120,000 ms (120 seconds); older fixes marked [Stale Fix]"),
        ("Accuracy category bounds", "High: <= 20 m; Moderate: 21-100 m; Poor: > 100 m; targetAccuracy = 25 m"),
        ("Geodesic circle resolution", "64-vertex GeoJSON polygon on mean Earth radius R = 6,371 km"),
        ("Siren synthesis parameters", "Sawtooth wave sweeping 750 Hz <-> 1200 Hz at 350 ms intervals (gain = 0.3)"),
        ("Nearby civic POI search radius", "Default 10 km radius (adjustable) across 4 redundant Overpass GET mirrors"),
        ("Midnight rollover adjustment", "Epoch candidate + 24 hours (+86,400,000 ms) when arrival precedes start clock time"),
        ("Evidence integrity hashing", "Web Crypto API subtle.digest('SHA-256') stored per captured photo/video"),
    ]
    story.append(make_data_table(["Parameter", "Value"], t6_1_rows, [145, 315], S))
    story.append(Spacer(1, 6))

    story.append(Paragraph("6.1.3 Context diagram", S['SubSecHeading']))
    story.append(Paragraph(
        "The context diagram (Figure 6.3) models the SecureHer platform as a unified boundary surrounded by its primary external actors and APIs: the Commuter User, hardware GNSS and OpenStreetMap Overpass/Nominatim spatial providers, and Trusted Guardians receiving multi-channel outputs.",
        S['Body']
    ))
    add_figure(story, "f6_3", "Figure 6.3: Context Diagram of the SecureHer System",
               "Project_Reports/defectx_figs/fig6_3_context.png", 445, 245, S)
    story.append(Paragraph(
        "<b>How to read Figure 6.3.</b> The central oval represents the entire SecureHer execution boundary (React PWA, FastAPI service, and Capacitor Android wrapper). "
        "Top blocks supply external telemetry inputs (satellite GNSS fixes, Nominatim reverse geocoding, and Overpass POI nodes). The left block represents the Commuter User interacting with auth, profile, SOS, and journey controls. "
        "The right block summarizes emergency dispatch deliverables (native SMS, Brevo HTML email, FCM notifications, and 112 dialing), while the four bottom blocks summarize the four core outcome capabilities available to the user.",
        S['Body']
    ))

    story.append(Paragraph("6.1.4 Use case diagram", S['SubSecHeading']))
    story.append(Paragraph(
        "The SRS defines nine primary use cases, UC-01 through UC-09 (Figure 6.4). Commuters interact with authentication, contact setup, SOS activation, GPS calibration, journey tracking, nearby discovery, evidence capture, escape calls, and PDF export, while Trusted Guardians receive active SOS and journey escalations.",
        S['Body']
    ))
    add_figure(story, "f6_4", "Figure 6.4: Use Case Diagram",
               "Project_Reports/defectx_figs/fig6_4_usecase.png", 445, 270, S)
    story.append(Paragraph(
        "<b>How to read Figure 6.4.</b> The outer rectangle delineates the SecureHer system boundary. Solid lines from the Registered Commuter User show direct initiation across UC-01 through UC-09. "
        "The dashed <i>&lt;&lt;include&gt;&gt;</i> arrow between UC-03 and UC-04 signifies that triggering an emergency SOS includes acquiring and attaching calibrated real-time GPS telemetry (or flagging unavailability honestly without fake coordinates). "
        "Right-hand links to the Trusted Guardian / Responder show emergency alerts delivered over SMS, email, and push without requiring guardian login.",
        S['Body']
    ))

    story.append(Paragraph("6.1.5 Data flow diagram", S['SubSecHeading']))
    story.append(Paragraph(
        "Figure 6.5 expands the context model into six top-level processes and five persistent data stores: D1 (Users &amp; Contacts in Firestore/LocalStorage), D2 (Safety Events audit log), D3 (Active Journeys), D4 (Evidence Vault with SHA-256 digests), and D5 (Cached Overpass civic POIs and exported jsPDF reports).",
        S['Body']
    ))
    add_figure(story, "f6_5", "Figure 6.5: Data Flow Diagram (Level 1)",
               "Project_Reports/defectx_figs/fig6_5_dfd.png", 445, 300, S)
    story.append(Paragraph(
        "<b>How to read Figure 6.5.</b> External rectangles represent human actors and dispatch targets, circles represent data transformations (1.0 through 6.0), and open-ended bars represent stores D1–D5. "
        "Authentication (1.0) reads and persists user/contact records in D1. Geolocation acquisition (2.0) supplies verified coordinates to SOS orchestration (3.0), which dispatches external alerts while appending immutable records to D2. "
        "Trusted Journey monitoring (4.0) tracks ETA intervals in D3 and invokes Process 3.0 upon overdue escalation, while Nearby Services (5.0) and Evidence/Reporting (6.0) manage D4 and D5.",
        S['Body']
    ))

    story.append(Paragraph("6.1.6 Activity diagram", S['SubSecHeading']))
    story.append(Paragraph(
        "The activity diagram (Figure 6.6) traces a complete emergency safety session from initial authentication and satellite polling through SOS trigger or journey overdue expiry, parallel audio deterrence and telephony/email dispatch, and final de-escalation.",
        S['Body']
    ))
    add_figure(story, "f6_6", "Figure 6.6: Activity Diagram of an Emergency SOS Dispatch",
               "Project_Reports/defectx_figs/fig6_6_activity.png", 365, 325, S)
    story.append(Paragraph(
        "<b>How to read Figure 6.6.</b> Execution starts at the filled circle and enters live monitoring once authentication completes. "
        "Upon receiving a 3-second SOS hold or an overdue journey escalation, execution forks concurrently across local acoustic deterrence, background media capture, hardware carrier SMS via DirectSmsPlugin (or browser RFC 5724 composer fallback), Brevo transactional email, and Firestore logging before reaching safe termination.",
        S['Body']
    ))

    story.append(Paragraph("6.1.7 Sequence diagram", S['SubSecHeading']))
    story.append(Paragraph(
        "Figure 6.7 shows the chronological interaction sequence across six lifelines—User, React UI/SafetyContext, Geolocation/PermissionService, DirectSmsPlugin/SmsManager, FastAPI/Brevo REST API, and Firestore/FCM—during an emergency distress activation.",
        S['Body']
    ))
    add_figure(story, "f6_7", "Figure 6.7: Sequence Diagram of SOS Activation & Dispatch",
               "Project_Reports/defectx_figs/fig6_7_sequence.png", 455, 240, S)
    story.append(Paragraph(
        "<b>How to read Figure 6.7.</b> Vertical dashed lines trace object lifetimes from top to bottom. Messages 1–3 handle trigger capture and progressive GNSS polling. "
        "Message 4 starts local Web Audio siren synthesis asynchronously. Messages 5–9 invoke native Android SMS handover (or browser URI fallback), Brevo REST email submission, and Cloud Firestore/FCM logging concurrently, returning live confirmation status to the user interface (Message 10).",
        S['Body']
    ))

    story.append(Paragraph("6.1.8 Class diagram", S['SubSecHeading']))
    story.append(Paragraph(
        "Figure 6.8 captures the modular software architecture across SecureHer’s core context managers and utility classes, keeping UI screens decoupled from native hardware telephony, Brevo REST API dispatch, cryptographic hashing, and PDF generation.",
        S['Body']
    ))
    add_figure(story, "f6_8", "Figure 6.8: Class Diagram",
               "Project_Reports/defectx_figs/fig6_8_class.png", 455, 255, S)
    story.append(Paragraph(
        "<b>How to read Figure 6.8.</b> Each three-compartment box lists the class/service name, internal state attributes, and public methods. "
        "<i>SafetyContext</i> coordinates across <i>PermissionService</i> (location quality/freshness), <i>SmsService/DirectSmsPlugin</i> (carrier SMS), <i>SafetyApiClient</i> (Brevo email and FCM push), and <i>CryptoUtils/IncidentReportPdfService</i> (SHA-256 verification and A4 PDF export).",
        S['Body']
    ))

    story.append(Paragraph("6.1.9 Entity-relationship diagram and data design", S['SubSecHeading']))
    story.append(Paragraph(
        "Data persistence uses hierarchical Cloud Firestore subcollections under <i>/users/{uid}</i> paired with browser LocalStorage keys for offline availability. Figure 6.9 and Table 6.2 define the six logical entities, primary/foreign keys, and cardinality relationships.",
        S['Body']
    ))
    add_figure(story, "f6_9", "Figure 6.9: Entity-Relationship Diagram",
               "Project_Reports/defectx_figs/fig6_9_erd.png", 455, 210, S)
    story.append(Paragraph(
        "<b>How to read Figure 6.9.</b> A single <i>USER</i> entity (primary key <i>uid</i>) owns many <i>EMERGENCY_CONTACT</i> entries (1:N) and many <i>TRUSTED_JOURNEY</i> sessions (1:N). "
        "Contacts and journeys connect directly to triggered <i>SAFETY_EVENT</i> logs and documented <i>INCIDENT_REPORT</i> records, while <i>EVIDENCE_VAULT</i> stores SHA-256 hashed photo/video captures linked by cryptographic digest.",
        S['Body']
    ))

    story.append(MarkerFlowable('tab', 't6_2'))
    story.append(Paragraph("<i>Table 6.2: Main stored entities and key fields</i>", S['TableTitle']))
    t6_2_rows = [
        ("USER", "uid (PK), fullName, email, phone, bloodGroup, medicalNotes, fcmTokens[], updatedAt"),
        ("EMERGENCY_CONTACT", "contactId (PK), userId (FK), name, phone, email, relationship, isPrimary, priorityOrder"),
        ("SAFETY_EVENT", "eventId (PK), userId (FK), triggerType, status, latitude, longitude, accuracy, smsDispatch, emailDispatch"),
        ("TRUSTED_JOURNEY", "journeyId (PK), userId (FK), destinationLabel, startedAt, expectedArrivalEpoch, status"),
        ("INCIDENT_REPORT", "reportId (PK), userId (FK), title, category, severity, locationText, description, evidenceHash (FK)"),
        ("EVIDENCE_VAULT", "evId (PK), type (photo/video), cameraFacing, mimeType, byteSize, sha256Hash, timestamp, dataUrl"),
    ]
    story.append(make_data_table(["Entity", "Key fields"], t6_2_rows, [115, 345], S))
    story.append(Spacer(1, 8))

    story.append(MarkerFlowable('toc', 's6_2'))
    story.append(Paragraph("6.2 Effort Estimation", S['SecHeading']))
    story.append(Paragraph("6.2.1 Project timeline", S['SubSecHeading']))
    story.append(Paragraph(
        "The project spanned 28 weeks across overlapping academic phases: domain study and SRS, architecture and Firestore schema design, frontend PWA and authentication, GNSS and MapLibre resolver, native Android SMS and Brevo gateway, Trusted Journey and Overpass nearby services, Evidence Camera/PDF/Fake Call modules, automated testing, and final documentation (Figure 6.10).",
        S['Body']
    ))
    add_figure(story, "f6_10", "Figure 6.10: Project Plan (Gantt Chart)",
               "Project_Reports/defectx_figs/fig6_10_gantt.png", 450, 200, S)

    story.append(Paragraph("6.2.2 Effort estimation using Basic COCOMO", S['SubSecHeading']))
    story.append(Paragraph(
        "We evaluated engineering effort using the Basic COCOMO model in organic mode [12]. Effort <i>E</i> (in person-months) and development duration <i>D</i> (in months) are expressed as:",
        S['Body']
    ))
    story.append(make_equation("<i>E</i> = 2.4 × (KLOC)<sup>1.05</sup>", "(Eq. 6.1)", S))
    story.append(make_equation("<i>D</i> = 2.5 × <i>E</i><sup>0.38</sup>", "(Eq. 6.2)", S))
    story.append(Paragraph(
        "A direct line count across the repository yields 16,619 total source lines (~16.6 KLOC across 62 frontend React/JSX/CSS files, Python FastAPI backend, and Java plugin), of which 5,315 lines (~5.3 KLOC) constitute core business logic, services, context orchestration, backend endpoints, and native Android telephony (with the remaining ~11.3 KLOC comprising UI layout/Tailwind JSX markup). Table 6.3 shows Basic COCOMO calculations on the 5.3 KLOC core engineering codebase (alongside full 16.6 KLOC reference).",
        S['Body']
    ))

    story.append(MarkerFlowable('tab', 't6_3'))
    story.append(Paragraph("<i>Table 6.3: Basic COCOMO estimate for actual codebase size (5.3 KLOC core / 16.6 KLOC full)</i>", S['TableTitle']))
    t6_3_rows = [
        ("Effort E (Core 5.3 KLOC)", "2.4 × (5.3)<sup>1.05</sup>", "≈ 13.8 person-months"),
        ("Development time D (Core)", "2.5 × (13.8)<sup>0.38</sup>", "≈ 6.8 months"),
        ("Average staffing E / D", "13.8 / 6.8", "≈ 2.0 full-time equivalents (matches 5 part-time students)"),
        ("Effort in hours (152 h/mo)", "13.8 × 152", "≈ 2,098 person-hours across 28 weeks"),
        ("Reference Effort (16.6 KLOC total)", "2.4 × (16.6)<sup>1.05</sup>", "≈ 45.8 person-months (reflects verbose JSX/CSS markup)"),
    ]
    story.append(make_data_table(["Quantity", "Calculation", "Result"], t6_3_rows, [145, 130, 185], S))
    story.append(Spacer(1, 6))

    story.append(MarkerFlowable('tab', 't6_4'))
    story.append(Paragraph("<i>Table 6.4: Planned distribution of effort by phase</i>", S['TableTitle']))
    t6_4_rows = [
        ("Requirements, SRS and literature review", "10%", "210"),
        ("Design (architecture, DFDs, UML, Firestore schema)", "15%", "315"),
        ("Implementation (React PWA, FastAPI, DirectSmsPlugin, MapLibre)", "38%", "797"),
        ("Testing and empirical verification (8 automated suites + E2E)", "22%", "461"),
        ("Documentation, screenshots and final report", "15%", "315"),
        ("Total", "100%", "2,098"),
    ]
    story.append(make_data_table(["Phase", "Share", "Approx. person-hours"], t6_4_rows, [260, 80, 120], S))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 7: IMPLEMENTATION AND CODING
    # =========================================================================
    story.append(MarkerFlowable('toc', 'c7'))
    story.append(Paragraph("CHAPTER 7", S['ChapterBanner']))
    story.append(Paragraph("7. IMPLEMENTATION AND CODING", S['ChapterTitle']))

    story.append(MarkerFlowable('toc', 's7_1'))
    story.append(Paragraph("7.1 Implementation", S['SecHeading']))

    story.append(Paragraph("7.1.1 Modular breakdown", S['SubSecHeading']))
    story.append(Paragraph(
        "To preserve maintainability and isolate hardware dependencies from UI components (NFR-20), SecureHer separates concerns into nine cohesive software modules (Table 7.1).",
        S['Body']
    ))
    story.append(MarkerFlowable('tab', 't7_1'))
    story.append(Paragraph("<i>Table 7.1: Logical modules of the application</i>", S['TableTitle']))
    t7_1_rows = [
        ("Authentication & Profile", "AuthContext.jsx, LoginPage.jsx, SignupPage.jsx, ProfilePage.jsx (editable fields, Firebase JWT)"),
        ("Geolocation & Cartography", "permissionService.js, LocationPage.jsx, mapUtils.js (GNSS polling, geodesic circle, sprite fix)"),
        ("SOS & Deterrence Controller", "SafetyContext.jsx, SOSPage.jsx, sosAlarm.js (3s hold, debounce lock, 750-1200 Hz siren)"),
        ("Native Android Telephony", "DirectSmsPlugin.java, smsService.js (SmsManager RIL, multipart PDU, RFC 5724 fallback)"),
        ("Backend Notification API", "backend/main.py, safetyApi.js (/api/sos/email Brevo v3, /api/sos/push FCM, /api/journey/share)"),
        ("Trusted Journey Engine", "journeyTimeUtils.js, JourneyPage.jsx (epoch ETA, midnight rollover, overdue guard)"),
        ("Nearby Civic Discovery", "NearbyServicesPage.jsx (4 Overpass GET mirrors, 10 km Haversine ranking, helpline fallback)"),
        ("Evidence Vault & Escape", "EvidenceCameraPage.jsx, EvidenceHistoryPage.jsx, cryptoUtils.js, FakeCallPage.jsx"),
        ("Incident Reporting & PWA", "IncidentReportsPage.jsx, incidentReportPdfService.js (jsPDF), public/sw.js, manifest.json"),
    ]
    story.append(make_data_table(["Module", "Key Source Files & Responsibilities"], t7_1_rows, [130, 330], S))
    story.append(Spacer(1, 6))

    story.append(Paragraph("7.1.2 Environment setup", S['SubSecHeading']))
    story.append(Paragraph(
        "The web PWA targets any modern evergreen browser (Chrome, Edge, Safari, Firefox), while native telephony targets Android 8.0+ devices built via Capacitor 6 and Android Studio. Algorithm 7.1 summarizes local workspace and build initialization.",
        S['Body']
    ))
    for el in make_algo_box("Algorithm 7.1: Setting up the environment and starting SecureHer", [
        "Input: Node.js 20+, Python 3.11+, Firebase project credentials, Brevo API key",
        "Output: Live React/Vite web app, FastAPI backend, and Capacitor Android project",
        "",
        "1.  Clone the SecureHer repository and install frontend packages: npm install",
        "2.  Install backend Python dependencies: pip install -r backend/requirements.txt",
        "3.  Configure Firebase & Brevo keys inside environment config (.env files).",
        "4.  Copy MapLibre WebGL worker & build bundle: npm run build",
        "5.  Synchronize native Android shell if building APK: npx cap sync android",
        "6.  Run automated verification suites (Node & Python unit/E2E checks)."
    ], S):
        story.append(el)

    story.append(Paragraph("7.1.3 External frameworks, SDKs and cloud gateways", S['SubSecHeading']))
    story.append(MarkerFlowable('tab', 't7_2'))
    story.append(Paragraph("<i>Table 7.2: Frameworks, APIs and cloud gateways used in the application</i>", S['TableTitle']))
    t7_2_rows = [
        ("Frontend UI & Build", "React 18.3.1, Vite 5.2.11, React Router 6.23.1", "Reactive SPA routing, component bundling and code-splitting"),
        ("Vector Mapping", "MapLibre GL 6.13.0, OpenStreetMap Nominatim & Overpass", "Interactive draggable calibration, geodesic radius & 10 km civic POIs"),
        ("Native Android Bridge", "Capacitor 6.2.2 + DirectSmsPlugin.java (SmsManager)", "Silent multipart GSM SMS dispatch over cellular radio"),
        ("Auth & Database", "Firebase SDK 10.12.0 (Auth + Cloud Firestore + FCM)", "User-isolated subcollections and high-priority push delivery"),
        ("Backend Email Gateway", "Python FastAPI + Brevo REST API v3 (/v3/smtp/email)", "Verified token validation & HTML emergency alert emails"),
        ("PDF & Security Utils", "jsPDF 4.2.1 + jspdf-autotable + Web Crypto Subtle", "A4 Incident PDF generation and SHA-256 evidence hashing"),
    ]
    story.append(make_data_table(["Category", "Technology / Version", "Role in SecureHer"], t7_2_rows, [110, 165, 185], S))
    story.append(Spacer(1, 6))

    story.append(Paragraph("7.1.4 Core subsystems, engineering logic and mathematical equations", S['SubSecHeading']))
    story.append(Paragraph(
        "<b>Progressive GNSS engine &amp; accuracy categorization.</b> Browser W3C Geolocation calls frequently return stale network/Wi-Fi estimates unless explicitly constrained. "
        "<i>permissionService.js</i> invokes <i>watchPosition</i> with <i>enableHighAccuracy: true</i> and <i>maximumAge: 0</i>, classifying fixes as <i>high</i> (&le; 20 m), <i>moderate</i> (21–100 m), or <i>poor</i> (&gt; 100 m), while enforcing a 120-second freshness cutoff (<i>LOCATION_MAX_AGE_MS</i>). When permissions are denied, the module returns <i>null</i> rather than fabricating arbitrary city coordinates.",
        S['Body']
    ))
    story.append(Paragraph(
        "<b>MapLibre GL &amp; dynamic missing-sprite resolver.</b> Vector tile styles occasionally reference POI icon names missing from the loaded sprite atlas, triggering repeated console errors or stalling WebGL workers. "
        "<i>configureMapMissingImageResolver()</i> registers a lightweight handler returning 1x1 transparent RGBA pixel buffers so interactive panning and marker dragging remain smooth at 60 FPS.",
        S['Body']
    ))
    story.append(Paragraph(
        "<b>DirectSmsPlugin &amp; RFC 5724 fallback.</b> Inside the Android Capacitor shell, <i>DirectSmsPlugin.java</i> verifies <i>SEND_SMS</i> and SIM card readiness via <i>TelephonyManager</i>, segments alert text over 160 characters using <i>SmsManager.divideMessage()</i>, and dispatches multipart frames via cellular radio control channels. On standard web browsers, <i>smsService.js</i> transparently reports the sandbox restriction and supplies a pre-populated <i>sms:</i> URI.",
        S['Body']
    ))
    story.append(Paragraph(
        "<b>FastAPI, Brevo email &amp; FCM gateway.</b> <i>backend/main.py</i> validates Firebase Bearer JWT tokens, dispatches stylized HTML SOS alerts containing clickable Google Maps navigation buttons via Brevo <i>/v3/smtp/email</i>, and broadcasts high-priority <i>MulticastMessage</i> push alerts via Firebase Admin SDK while automatically pruning expired registration tokens.",
        S['Body']
    ))
    story.append(Paragraph(
        "<b>Nearby spatial discovery &amp; geodesic math.</b> NearbyServicesPage.jsx ranks civic police stations and trauma hospitals within 10 km using the numerically stable Haversine great-circle distance equation (Eq. 7.1) over mean Earth radius <i>R</i> = 6,371 km:",
        S['Body']
    ))
    story.append(make_equation(
        "<i>d</i> = 2<i>R</i> · atan2( &radic;<i>a</i>, &radic;(1 &minus; <i>a</i>) ), &nbsp;&nbsp; <i>a</i> = sin<sup>2</sup>(&Delta;&phi;/2) + cos &phi;<sub>1</sub> cos &phi;<sub>2</sub> sin<sup>2</sup>(&Delta;&lambda;/2)",
        "(Eq. 7.1)", S
    ))
    story.append(Paragraph(
        "To guarantee visual clarity during GPS calibration, <i>createGeoJSONCircle</i> projects 64 geodesic boundary vertices using spherical destination navigation (Eq. 7.2) so radius distortion remains minimal across latitudes:",
        S['Body']
    ))
    story.append(make_equation(
        "&phi;<sub>i</sub> = arcsin( sin &phi;<sub>c</sub> cos &delta; + cos &phi;<sub>c</sub> sin &delta; cos &theta;<sub>i</sub> ), &nbsp;&nbsp; &delta; = <i>r</i> / <i>R</i>",
        "(Eq. 7.2)", S
    ))
    story.append(Paragraph(
        "<b>Dual-camera Flip Evidence Vault &amp; Web Audio Siren.</b> <i>EvidenceCameraPage.jsx</i> captures JPEG photos and WebM video clips with a 1-tap Flip Camera button switching cleanly between <i>'environment'</i> (rear camera) and <i>'user'</i> (front selfie lens), computing SHA-256 digests in <i>cryptoUtils.js</i> via <i>crypto.subtle.digest('SHA-256', bytes)</i>. Concurrently, <i>sosAlarm.js</i> synthesizes a 750–1200 Hz sawtooth siren via Web Audio API with explicit detection of browser autoplay suspension.",
        S['Body']
    ))

    story.append(Paragraph("7.1.5 Production build & verification summary", S['SubSecHeading']))
    story.append(Paragraph(
        "The production build (<i>npm run build</i> using Vite v5.4.21) transforms 2,224 modules and deploys 37 distribution files to Firebase Hosting (https://her-a955f.web.app). Table 7.3 records the exact observed build outputs alongside automated suite coverage.",
        S['Body']
    ))
    story.append(MarkerFlowable('tab', 't7_3'))
    story.append(Paragraph("<i>Table 7.3: Production build artifacts and verified suite metrics</i>", S['TableTitle']))
    t7_3_rows = [
        ("Vite production build", "2,224 modules transformed in 17.79 s", "dist/index.html (1.56 kB), CSS (88.77 kB), JS bundle (2,697.53 kB)"),
        ("Firebase edge deployment", "37 static/PWA files uploaded to her-a955f.web.app", "Live HTTPS edge hosting active and reachable"),
        ("PWA validation suite", "test_pwa_validation.mjs (5/5 checks)", "Manifest, Service Worker, offline.html, icons & registration verified"),
        ("Frontend & backend tests", "8 scripts (57/57 total checks passed)", "10 E2E + 13 SOS + 7 SMS + 10 Backend + 5 Journey + 4 GPS + 3 Map + 5 PWA"),
    ]
    story.append(make_data_table(["Artifact / Check", "Observed Metric / Execution", "Details / Scope"], t7_3_rows, [120, 155, 185], S))
    story.append(Spacer(1, 6))

    story.append(Paragraph("7.1.6 Application screenshots", S['SubSecHeading']))
    story.append(Paragraph(
        "The screenshots below (Figures 7.1 to 7.10) were captured directly from the live SecureHer web deployment at https://her-a955f.web.app using automated Playwright Chromium runs.",
        S['Body']
    ))

    screenshots_ch7 = [
        ("f7_1", "Figure 7.1: Login screen after invalid credentials", "test-evidence/phase-6/02-auth-invalid-credentials.png",
         "The login portal supports Email/Password and Google Sign-In and displays clear feedback ('Invalid email or password.') on unrecognized credentials."),
        ("f7_2", "Figure 7.2: Live Landing Hero Interface (https://her-a955f.web.app)", "test-evidence/phase-6/01-landing-hero.png",
         "The primary landing view introduces SecureHer’s 1-Tap Emergency SOS, Web Crypto SHA-256 Evidence Vault, Live GPS Trusted Journey, and Nearby Police & Hospital radar."),
        ("f7_3", "Figure 7.3: Security Modules Overview", "test-evidence/phase-6/01-landing-features.png",
         "Top-level summary cards present Dedicated Security Focus, Trusted Journey Tracking, Tamper-Evident Evidence, and 3-Second Instant SOS Dispatch."),
        ("f7_4", "Figure 7.4: Press & Hold 3s Emergency SOS Card", "Project_Reports/screenshots/slice_safety_core.png",
         "The interactive Safety Core highlights the 3-second Press & Hold SOS button designed to eliminate accidental pocket activations."),
        ("f7_5", "Figure 7.5: Multi-Module Safety Capabilities Grid", "Project_Reports/screenshots/slice_modules_grid.png",
         "Detailed cards cover Emergency SOS Broadcast, Trusted Journey Tracking, Nearby Emergency Services, Tamper-Evident Evidence Vault, Incident Reporting, and Fake Call Escape Mode."),
        ("f7_6", "Figure 7.6: Four-Stage Operational Workflow Overview", "Project_Reports/screenshots/slice_workflow.png",
         "Shows the structured four-step flow: (01) User Setup & Circle, (02) Trusted Journey Tracking, (03) Tamper-Evident SHA-256 Vault, and (04) Instant SOS & Response."),
        ("f7_7", "Figure 7.7: Safe Moderated Community Architecture", "Project_Reports/screenshots/slice_community.png",
         "Highlights peer support discussions, anonymous posting options, and strict zero-location-leakage guarantees within the community space."),
        ("f7_8", "Figure 7.8: Registration & Emergency Contact Circle Setup", "test-evidence/phase-6/02-authentication-signup.png",
         "The onboarding screen collects profile metadata alongside initial emergency contact name, mobile number, and email for multi-channel dispatch."),
        ("f7_9", "Figure 7.9: Client-Side Input Validation Feedback", "test-evidence/phase-6/02-form-validation.png",
         "Required-field browser validation prevents blank credential submissions before hitting Firebase Authentication."),
    ]
    for idx in range(0, len(screenshots_ch7), 2):
        batch = screenshots_ch7[idx:idx+2]
        for key, cap, path, desc in batch:
            add_figure(story, key, cap, path, 415, 225, S)
            story.append(Paragraph(desc, S['Body']))
        story.append(PageBreak())

    # Figure 7.10 side-by-side mobile viewports
    story.append(MarkerFlowable('fig', 'f7_10'))
    p7a = "test-evidence/phase-6/09-mobile-hero.png"
    p7b = "test-evidence/phase-6/09-mobile-login.png"
    if os.path.exists(p7a) and os.path.exists(p7b):
        t_mob = Table([[RLImage(p7a, width=165, height=293), RLImage(p7b, width=165, height=293)]],
                      colWidths=[225, 225])
        t_mob.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')]))
        story.append(t_mob)
    story.append(Paragraph("<i>Figure 7.10: Mobile Responsive Viewport Rendering (375x667 Hero & Login)</i>", S['FigCaption']))
    story.append(Paragraph(
        "On 375 px handheld mobile viewports, SecureHer reflows cleanly into single-column cards with full-width tap targets optimized for one-handed duress interaction.",
        S['Body']
    ))

    # =========================================================================
    # CHAPTER 7.2: CODING (ALGORITHMS 7.2 TO 7.8 MATCHING DEFECT X BOXES)
    # =========================================================================
    story.append(MarkerFlowable('toc', 's7_2'))
    story.append(Paragraph("7.2 Coding", S['SecHeading']))
    story.append(Paragraph(
        "The algorithms below describe, step by step, the core engineering logic of SecureHer across GPS telemetry, MapLibre WebGL resilience, Android hardware telephony, multi-channel SOS dispatch, Trusted Journey midnight math, and SHA-256 evidence capture.",
        S['Body']
    ))

    story.append(MarkerFlowable('toc', 's7_2_1'))
    story.append(Paragraph("7.2.1 Progressive satellite GNSS acquisition & freshness", S['SubSecHeading']))
    for el in make_algo_box("Algorithm 7.2: Progressive Satellite GNSS Acquisition & Freshness Classification", [
        "Input: enableHighAccuracy = true, targetAccuracy = 25 m, maxAgeMs = 120,000 ms",
        "Output: Calibrated location fix { lat, lng, accuracy, accuracyCategory, isFresh }",
        "",
        "1.  Invoke navigator.geolocation.watchPosition with maximumAge = 0.",
        "2.  On incoming position fix:",
        "    2.1  accuracy = round(pos.coords.accuracy, 1).",
        "    2.2  Categorize: <= 20 m -> 'high'; <= 100 m -> 'moderate'; > 100 m -> 'poor'.",
        "    2.3  Compute ageMs = now() - timestamp; isFresh = (ageMs <= 120000).",
        "    2.4  If accuracy <= 25 m, clear watch and resolve bestFix.",
        "3.  If timeout expires before <= 25 m, resolve highest-accuracy fix captured.",
        "4.  If permission denied or unavailable, return null (NEVER fabricate coordinates)."
    ], S):
        story.append(el)

    story.append(MarkerFlowable('toc', 's7_2_2'))
    story.append(Paragraph("7.2.2 Geodesic circle & MapLibre sprite resolver", S['SubSecHeading']))
    for el in make_algo_box("Algorithm 7.3: Geodesic Circle & MapLibre Missing-Sprite Resolver", [
        "CREATE_GEOJSON_CIRCLE(lng, lat, radiusMeters, points = 64)",
        "1.  If coords invalid or radiusMeters <= 0, return empty FeatureCollection.",
        "2.  Convert radius to angular distance delta = max(radiusMeters, 1) / 6371000.",
        "3.  For i = 0 to points:",
        "    3.1  bearing = (i * 2 * PI) / points.",
        "    3.2  Project destination vertex (ptLng, ptLat) using spherical trigonometry.",
        "4.  Return GeoJSON Polygon enclosing 95% confidence uncertainty radius.",
        "",
        "MISSING_SPRITE_RESOLVER(mapInstance)",
        "1.  Attach styleimagemissing handler on mapInstance.",
        "2.  Respond with 1x1 transparent RGBA Uint8Array([0,0,0,0]) for unmapped icons."
    ], S):
        story.append(el)

    story.append(MarkerFlowable('toc', 's7_2_3'))
    story.append(Paragraph("7.2.3 Native Android DirectSmsPlugin & Web URI fallback", S['SubSecHeading']))
    for el in make_algo_box("Algorithm 7.4: Native Android DirectSmsPlugin & Web URI Fallback", [
        "Input: recipientPhone, userName, location (nullable)",
        "Output: { sent/status, recipient, smsUri }",
        "",
        "1.  Validate phone with regex /^\\+?[0-9]{7,16}$/; reject if invalid.",
        "2.  Build SMS text with maps.google.com/?q=lat,lng ONLY if real coords exist;",
        "    append (±acc m) and [Stale Fix] tag if ageMs > 120,000 ms.",
        "3.  If NOT native Android platform (Web/PWA):",
        "    3.1  Return status = 'unsupported_platform' + RFC 5724 'sms:phone?body=...' URI.",
        "4.  On Native Android (DirectSmsPlugin.java):",
        "    4.1  Verify SEND_SMS permission and TelephonyManager SIM_STATE_READY.",
        "    4.2  parts = smsManager.divideMessage(message); sendMultipartTextMessage(...).",
        "    4.3  Resolve { sent: true, status: 'dispatched_to_carrier', partsCount }."
    ], S):
        story.append(el)

    story.append(MarkerFlowable('toc', 's7_2_4'))
    story.append(Paragraph("7.2.4 Multi-channel SOS, Brevo email & FCM push dispatch", S['SubSecHeading']))
    for el in make_algo_box("Algorithm 7.5: Parallel SOS Escalation, Siren & Brevo Email Dispatch", [
        "Input: Emergency contacts K[], calibrated fix L, triggerType",
        "Output: Immutable Firestore event + multi-channel dispatch audit",
        "",
        "1.  Acquire in-flight deduplication lock; ignore rapid duplicate taps (< debounce).",
        "2.  Invoke sosAlarm.play(): Web Audio sawtooth oscillator sweeping 750 <-> 1200 Hz;",
        "    if AudioContext.state == 'suspended', honestly report 'autoplay_blocked'.",
        "3.  Run parallel channels via Promise.allSettled():",
        "    3.1  Dispatch SMS via DirectSmsPlugin or generate RFC 5724 fallback link.",
        "    3.2  POST /api/sos/email (FastAPI -> Brevo /v3/smtp/email HTML + Maps button).",
        "    3.3  POST /api/sos/push (Firebase Admin MulticastMessage + stale token prune).",
        "4.  Persist safety event under users/{uid}/safetyEvents without secret keys."
    ], S):
        story.append(el)

    story.append(MarkerFlowable('toc', 's7_2_5'))
    story.append(Paragraph("7.2.5 Midnight rollover Trusted Journey countdown", S['SubSecHeading']))
    for el in make_algo_box("Algorithm 7.6: Midnight Rollover Trusted Journey Calculation", [
        "Input: journey { startedAt, expectedArrivalAt, status }, currentEpoch",
        "Output: remainingMs, isOverdue",
        "",
        "1.  If status != 'active', return isOverdue = false (guard completed trips).",
        "2.  If numeric expectedArrivalEpoch exists, use it directly.",
        "3.  Parse legacy 12h/24h strings (e.g. '11:45 PM' or '00:30') relative to anchor.",
        "4.  If candidateEpoch < anchorEpoch:",
        "    4.1  Advance calendar date by +1 day (midnight crossover rollover).",
        "5.  Return remainingMs = arrivalEpoch - currentEpoch; isOverdue = (remainingMs < 0)."
    ], S):
        story.append(el)

    story.append(MarkerFlowable('toc', 's7_2_6'))
    story.append(Paragraph("7.2.6 Overpass 10 km POI discovery, flip camera & PDF export", S['SubSecHeading']))
    for el in make_algo_box("Algorithm 7.7: Overpass 10 km Emergency POI Discovery & Flip Camera SHA-256", [
        "NEARBY_POI_DISCOVERY(lat, lng, radiusKm = 10)",
        "1.  Build Overpass QL union query for police, hospital & fire_station nodes.",
        "2.  Try GET request sequentially across 4 CORS-enabled Overpass mirrors.",
        "3.  Compute Haversine distanceKm per node and sort ascending.",
        "4.  If all public mirrors fail/406, synthesize verified 112/102/108/1091 fallback.",
        "",
        "DUAL_CAMERA_EVIDENCE_CAPTURE(facingMode: 'environment' | 'user')",
        "1.  On Flip Camera tap (while idle): stop tracks, toggle facingMode, reopen stream.",
        "2.  Capture JPEG snapshot or WebM video blob -> compute Web Crypto SHA-256 digest."
    ], S):
        story.append(el)

    for el in make_algo_box("Algorithm 7.8: Complete Emergency Session & PDF Evidence Export", [
        "Input: Active user session, safety event, stored SHA-256 evidence items",
        "Output: Dispatched multi-channel alert & verifiable A4 PDF incident report",
        "",
        "1.  Authenticate user via Firebase JWT; enforce /login redirect on unauth routes.",
        "2.  Monitor active Trusted Journey countdown or 3-second Press & Hold SOS button.",
        "3.  On emergency trigger: execute Algorithm 7.5 fan-out (SMS + Brevo + FCM).",
        "4.  Capture back/front camera evidence and verify SHA-256 byte integrity anytime.",
        "5.  Generate jsPDF A4 Incident Report containing reference code SH-IR-..., timeline,",
        "    GPS coordinates, contact details, and SHA-256 checksums for external handover."
    ], S):
        story.append(el)

    story.append(PageBreak())
