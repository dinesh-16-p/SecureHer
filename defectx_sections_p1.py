import os
from reportlab.lib import colors
from reportlab.platypus import Paragraph, PageBreak, Spacer, Table, TableStyle, Image as RLImage
from defectx_report_styles import (
    BLACK, MarkerFlowable, make_data_table, make_equation
)

TEAM_MEMBERS = [
    ("Tanisha Surendra Chavare", "2023026008"),
    ("Rasika Rudrappa Punoji", "2023026049"),
    ("Pradnya Dattatray Yejare", "2023026041"),
    ("Pranjali Bhimrao Jadhav", "2023026016"),
    ("Dinesh Nagesh Pillay", "2023026047"),
]


def add_toc_row(toc_list, title_text, page_str, S, is_chapter=False):
    style = S['TocChap'] if is_chapter else S['TocSec']
    toc_list.append([Paragraph(title_text, style), Paragraph(str(page_str), S['TocPage'])])


def build_defectx_part1(story, S, page_map=None):
    if page_map is None:
        page_map = {}

    def pg(key, default="—"):
        return str(page_map.get(key, default))

    # =========================================================================
    # FRONT PAGE 1: COVER PAGE (NO PAGE NUMBER)
    # =========================================================================
    story.append(Spacer(1, 20))
    story.append(Paragraph("<b>SECUREHER - REAL-TIME WOMEN'S SAFETY AND RAPID EMERGENCY RESPONSE PLATFORM</b>", S['CoverTitle']))
    story.append(Spacer(1, 6))
    story.append(Paragraph("<b>Project Report</b>", S['CoverSubBold']))
    story.append(Paragraph("<b>Submitted in partial fulfillment of the requirements for the course</b>", S['CoverMeta']))
    story.append(Paragraph("<b>Project (23DSEU7J12)</b>", S['CoverMeta']))
    story.append(Spacer(1, 14))
    story.append(Paragraph("<b>By</b>", S['CoverMeta']))
    story.append(Spacer(1, 6))

    # Clean Name | PRN aligned table (borderless, matching Defect X Page 1)
    member_rows = [[Paragraph("<b>Name</b>", S['CoverNorm']), Paragraph("<b>PRN</b>", S['CoverNorm'])]]
    for name, prn in TEAM_MEMBERS:
        member_rows.append([
            Paragraph(f"<b>{name}</b>", S['BodyLeft']),
            Paragraph(prn, S['CoverNorm'])
        ])
    t_members = Table(member_rows, colWidths=[215, 115])
    t_members.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    t_members.hAlign = 'CENTER'
    story.append(t_members)
    story.append(Spacer(1, 18))

    story.append(Paragraph("<b>Under the Guidance of</b>", S['CoverMeta']))
    story.append(Paragraph("<b>Prof. T. B. Patil</b>", S['CoverSubBold']))
    story.append(Paragraph("Project Guide &amp; Head of Department, Data Sciences Engineering Dept.", S['CoverNorm']))
    story.append(Spacer(1, 14))

    logo_path = "Project_Reports/dyp_logo_clean.png"
    if not os.path.exists(logo_path):
        logo_path = "public/assets/dyp_logo_clean.png"
    if os.path.exists(logo_path):
        logo = RLImage(logo_path, width=108, height=103)
        logo.hAlign = 'CENTER'
        story.append(logo)
    story.append(Spacer(1, 16))

    story.append(Paragraph("<b>Data Sciences Engineering</b>", S['CoverSubBold']))
    story.append(Spacer(1, 6))
    story.append(Paragraph("<b>School Of Engineering And Management</b>", S['CoverMeta']))
    story.append(Paragraph("<b>D Y Patil Education Society, (Deemed to be University), Kolhapur</b>", S['CoverMeta']))
    story.append(Paragraph("<b>Academic Year: 2026-27</b>", S['CoverMeta']))
    story.append(PageBreak())

    # =========================================================================
    # FRONT PAGE 2: CERTIFICATE (NO PAGE NUMBER)
    # =========================================================================
    story.append(Spacer(1, 14))
    story.append(Paragraph("<b>CERTIFICATE</b>", S['FrontHeading']))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "This is to certify that the Project titled <b>“SecureHer - Real-Time Women’s Safety and Rapid Emergency Response Platform”</b> is a bonafide work carried out by:",
        S['Body']
    ))
    story.append(Spacer(1, 10))
    for idx, (name, prn) in enumerate(TEAM_MEMBERS, 1):
        story.append(Paragraph(f"{idx}.&nbsp;&nbsp;&nbsp;<b>{name}</b> (PRN: {prn})", S['NumberItem']))
    story.append(Spacer(1, 14))
    story.append(Paragraph(
        "Final Year Data Sciences Engineering students, in partial fulfillment of the requirements for the course <b>Project (23DSEU7J12)</b> during the academic year <b>2026-27</b>.",
        S['Body']
    ))
    story.append(Paragraph("The project work has been carried out under our supervision and guidance.", S['Body']))
    story.append(Spacer(1, 55))

    sig_top = [
        [Paragraph("Prof. T. B. Patil<br/><b>Project Guide &amp; HOD</b>", S['CoverNorm']),
         Paragraph("<br/><b>External Examiner</b>", S['CoverNorm'])]
    ]
    t_sig1 = Table(sig_top, colWidths=[230, 230])
    t_sig1.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
    story.append(t_sig1)
    story.append(Spacer(1, 45))

    sig_bot = [
        [Paragraph("Prof. T. B. Patil<br/><b>Head of Department, DSE</b>", S['CoverNorm']),
         Paragraph("Dr. A. S. Patil<br/><b>Director, DYPSEM</b>", S['CoverNorm'])]
    ]
    t_sig2 = Table(sig_bot, colWidths=[230, 230])
    t_sig2.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
    story.append(t_sig2)
    story.append(PageBreak())

    # =========================================================================
    # FRONT PAGE 3: DECLARATION (NO PAGE NUMBER)
    # =========================================================================
    story.append(Spacer(1, 14))
    story.append(Paragraph("<b>DECLARATION</b>", S['FrontHeading']))
    story.append(Paragraph(
        "We hereby declare that the Project titled <b>“SecureHer - Real-Time Women’s Safety and Rapid Emergency Response Platform”</b> submitted to the School of Engineering and Management is a record of original work done by us under the guidance of <b>Prof. T. B. Patil</b>.",
        S['Body']
    ))
    story.append(Paragraph(
        "The information and data provided in this report is authentic to the best of our knowledge. This project has not been submitted to any other university or institution for the award of any degree or diploma.",
        S['Body']
    ))
    story.append(Spacer(1, 16))
    story.append(Paragraph("<b>Group Members:</b>", S['BodyBold']))
    story.append(Spacer(1, 6))
    for idx, (name, _) in enumerate(TEAM_MEMBERS, 1):
        story.append(Paragraph(f"{idx}.&nbsp;&nbsp;&nbsp;{name}", S['NumberItem']))
    story.append(Spacer(1, 24))
    story.append(Paragraph("<b>Place:</b> Kolhapur", S['BodyLeft']))
    story.append(Paragraph("<b>Date:</b>", S['BodyLeft']))
    story.append(PageBreak())

    # =========================================================================
    # FRONT PAGE 4: ACKNOWLEDGEMENT (NO PAGE NUMBER)
    # =========================================================================
    story.append(Spacer(1, 14))
    story.append(Paragraph("<b>ACKNOWLEDGEMENT</b>", S['FrontHeading']))
    story.append(Paragraph("We would like to thank everyone who helped us finish this project.", S['Body']))
    story.append(Paragraph(
        "We are especially grateful to our project guide and Head of Department, <b>Prof. T. B. Patil</b>, for the guidance, steady support and encouragement we received throughout the project. His guidance and insights shaped this work in many ways.",
        S['Body']
    ))
    story.append(Paragraph(
        "We also thank the faculty members of the <b>Data Sciences Engineering</b> Department for their feedback during the internal assessments and for providing the infrastructure and resources we needed.",
        S['Body']
    ))
    story.append(Paragraph(
        "Our families and friends supported and encouraged us all along, and we are grateful to them too.",
        S['Body']
    ))
    story.append(Paragraph(
        "Finally, we thank the <b>School of Engineering and Management</b> for giving us the opportunity to apply what we have learned to a real-world problem.",
        S['Body']
    ))
    story.append(Spacer(1, 16))
    story.append(Paragraph("<b>Group Members:</b>", S['BodyBold']))
    story.append(Spacer(1, 6))
    for name, _ in TEAM_MEMBERS:
        story.append(Paragraph(f"•&nbsp;&nbsp;{name}", S['BulletItem']))
    story.append(PageBreak())

    # =========================================================================
    # FRONT PAGE 5: ABSTRACT (NO PAGE NUMBER)
    # =========================================================================
    story.append(Spacer(1, 14))
    story.append(Paragraph("<b>ABSTRACT</b>", S['FrontHeading']))
    story.append(Paragraph(
        "Personal physical safety during daily commutes remains a critical challenge for women, particularly in poorly lit corridors, late-night transit routes, or regions with unstable cellular packet connectivity. Conventional consumer safety applications frequently fail during urgent distress because they depend completely on active mobile data networks, rely on single-channel push notifications that guardians can miss, or transmit stale, IP-derived approximate coordinates that delay emergency responders. This project presents SecureHer, an intelligent, multi-layered real-time personal safety Progressive Web Application (PWA) paired with a native Android telephony bridge.",
        S['Body']
    ))
    story.append(Paragraph(
        "Under the hood, the system combines React 18, Firebase Authentication and Firestore isolation, MapLibre GL vector cartography, a Python FastAPI backend microservice, Brevo REST transactional email dispatch, and a custom Java Capacitor plugin (DirectSmsPlugin.java) interfacing directly with Android SmsManager. When a user holds the 3-second SOS trigger (or triggers an alert via Trusted Journey overdue escalation), the controller executes non-blocking multi-channel dispatch over cellular GSM SMS, Brevo HTML emergency emails containing live Google Maps navigation links, and Firebase Cloud Messaging (FCM) push notifications. Supporting subsystems provide progressive satellite GNSS acquisition with manual draggable-pin calibration, Overpass OpenStreetMap spatial discovery for nearby police stations, hospitals, and fire stations up to a 10 km radius, dual-camera evidence capture hashed via Web Crypto SHA-256, a synthesized dual-tone siren, a discreet Fake Call escape tool, and structured PDF incident reporting.",
        S['Body']
    ))
    story.append(Paragraph(
        "This report documents requirement gathering, scope boundaries, feasibility, multi-layer system design, COCOMO effort estimation, implementation algorithms, testing verification, risk analysis, limitations, and the user manual for the submitted build (course Project 23DSEU7J12). Functional modules have been verified across eight automated test suites (57 passing assertions across E2E integration, SOS flow, native SMS, FastAPI backend endpoints, Trusted Journey midnight rollover, GPS accuracy categories, geodesic map utilities, and PWA compliance) and deployed live on Firebase Hosting at https://her-a955f.web.app. SecureHer is designed as a rapid civil safety aid and does not replace official 112 / 1091 emergency responders.",
        S['Body']
    ))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "<b>Keywords:</b> Women’s safety, Multi-channel SOS, Android SmsManager, Brevo transactional email, MapLibre GL, Trusted Journey, Overpass API, SHA-256 evidence vault, Progressive Web App",
        S['Body']
    ))
    story.append(PageBreak())

    # =========================================================================
    # FRONT PAGES 6-7: TABLE OF CONTENTS (DYNAMIC CHAPTER 1=1 PAGE NUMBERS)
    # =========================================================================
    story.append(Paragraph("<b>TABLE OF CONTENTS</b>", S['FrontHeading']))
    toc_rows = []
    toc_entries = [
        (True,  "c1",   "1. INTRODUCTION"),
        (False, "s1_1", "1.1 Overview of the Project Domain"),
        (False, "s1_2", "1.2 Motivation"),
        (False, "s1_3", "1.3 Objectives"),
        (False, "s1_4", "1.4 Definitions, Acronyms and Abbreviations"),
        (False, "s1_5", "1.5 Organisation of the Report"),
        (True,  "c2",   "2. PRESENT PRACTICES AND TECHNOLOGY"),
        (False, "s2_1", "2.1 Existing System and Analysis"),
        (False, "s2_2", "2.2 Problem Statement"),
        (False, "s2_3", "2.3 Proposed System"),
        (True,  "c3",   "3. INFORMATION GATHERING"),
        (False, "s3_1", "3.1 Methods Used to Collect Requirements"),
        (False, "s3_2", "3.2 Data Sources and Verification Coverage"),
        (False, "s3_3", "3.3 Key Findings from Information Gathering"),
        (True,  "c4",   "4. PROJECT SCOPE"),
        (False, "s4_1", "4.1 In-Scope Features"),
        (False, "s4_2", "4.2 Out-of-Scope Items"),
        (False, "s4_3", "4.3 Assumptions and Constraints"),
        (True,  "c5",   "5. REQUIREMENT ANALYSIS AND FEASIBILITY STUDY"),
        (False, "s5_1", "5.1 Requirement Analysis"),
        (False, "s5_2", "5.2 Feasibility Study"),
        (True,  "c6",   "6. DESIGN AND PLANNING"),
        (False, "s6_1", "6.1 System Design and Analysis"),
        (False, "s6_2", "6.2 Effort Estimation"),
        (True,  "c7",   "7. IMPLEMENTATION AND CODING"),
        (False, "s7_1", "7.1 Implementation"),
        (False, "s7_2", "7.2 Coding"),
        (True,  "c8",   "8. TESTING"),
        (False, "s8_1", "8.1 Testing Strategy"),
        (False, "s8_2", "8.2 Test Cases"),
        (False, "s8_3", "8.3 Traceability to Requirements"),
        (False, "s8_4", "8.4 Verification Evaluation & Quantitative Metrics"),
        (True,  "c9",   "9. RISK ANALYSIS"),
        (False, "s9_1", "9.1 Identified Risks and Mitigation"),
        (True,  "c10",  "10. LIMITATION AND FUTURE SCOPE"),
        (False, "s10_1","10.1 Limitations"),
        (False, "s10_2","10.2 Future Scope"),
        (True,  "c11",  "11. USER MANUAL"),
        (False, "s11_1","11.1 Installation"),
        (False, "s11_2","11.2 Logging In and Managing Profile"),
        (False, "s11_3","11.3 Activating Emergency SOS"),
        (False, "s11_4","11.4 Starting Trusted Journey and Locating Nearby Services"),
        (False, "s11_5","11.5 Evidence Vault and Incident Reports"),
        (False, "s11_6","11.6 Fake Call Disguise and Helplines"),
        (False, "s11_7","11.7 Settings, Permissions and Offline Fallback"),
        (False, "s11_8","11.8 Important Notice"),
        (True,  "c12",  "12. BIBLIOGRAPHY"),
    ]
    for is_ch, key, title in toc_entries:
        add_toc_row(toc_rows, title, pg(key), S, is_chapter=is_ch)

    t_toc = Table(toc_rows, colWidths=[415, 45])
    t_toc.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'BOTTOM'),
        ('TOPPADDING', (0, 0), (-1, -1), 1.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(t_toc)
    story.append(PageBreak())

    # =========================================================================
    # FRONT PAGE 8: LIST OF FIGURES (NO PAGE NUMBER)
    # =========================================================================
    story.append(Paragraph("<b>LIST OF FIGURES</b>", S['FrontHeading']))
    fig_entries = [
        ("f6_1",  "Figure 6.1: High-Level System Architecture"),
        ("f6_2",  "Figure 6.2: Multi-Channel SOS & Telemetry Processing Pipeline"),
        ("f6_3",  "Figure 6.3: Context Diagram of the SecureHer System"),
        ("f6_4",  "Figure 6.4: Use Case Diagram"),
        ("f6_5",  "Figure 6.5: Data Flow Diagram (Level 1)"),
        ("f6_6",  "Figure 6.6: Activity Diagram of an Emergency SOS Dispatch"),
        ("f6_7",  "Figure 6.7: Sequence Diagram of SOS Activation & Dispatch"),
        ("f6_8",  "Figure 6.8: Class Diagram"),
        ("f6_9",  "Figure 6.9: Entity-Relationship Diagram"),
        ("f6_10", "Figure 6.10: Project Plan (Gantt Chart)"),
        ("f7_1",  "Figure 7.1: Login screen after invalid credentials"),
        ("f7_2",  "Figure 7.2: Live Landing Hero Interface (https://her-a955f.web.app)"),
        ("f7_3",  "Figure 7.3: Security Modules Overview"),
        ("f7_4",  "Figure 7.4: Press & Hold 3s Emergency SOS Card"),
        ("f7_5",  "Figure 7.5: Multi-Module Safety Capabilities Grid"),
        ("f7_6",  "Figure 7.6: Four-Stage Operational Workflow Overview"),
        ("f7_7",  "Figure 7.7: Safe Moderated Community Architecture"),
        ("f7_8",  "Figure 7.8: Registration & Emergency Contact Circle Setup"),
        ("f7_9",  "Figure 7.9: Client-Side Input Validation Feedback"),
        ("f7_10", "Figure 7.10: Mobile Responsive Viewport Rendering"),
        ("f8_1",  "Figure 8.1: Automated Verification Suite Execution Summary (57/57 Checks)"),
        ("f8_2",  "Figure 8.2: Codebase LOC Distribution and Analytical Channel Survivability"),
        ("f11_1", "Figure 11.1: Login Screen"),
        ("f11_2", "Figure 11.2: Create Account & Emergency Contact Setup Screen"),
        ("f11_3", "Figure 11.3: Mobile Viewport Hero & Quick Start Screen"),
        ("f11_4", "Figure 11.4: Emergency Helplines Footer (112 & 1091 Access)"),
    ]
    lof_rows = [[Paragraph(lbl, S['BodyLeft']), Paragraph(pg(key), S['TocPage'])] for key, lbl in fig_entries]
    t_lof = Table(lof_rows, colWidths=[415, 45])
    t_lof.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'BOTTOM'),
        ('TOPPADDING', (0, 0), (-1, -1), 1.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(t_lof)
    story.append(PageBreak())

    # =========================================================================
    # FRONT PAGE 9: LIST OF TABLES (NO PAGE NUMBER)
    # =========================================================================
    story.append(Paragraph("<b>LIST OF TABLES</b>", S['FrontHeading']))
    tab_entries = [
        ("t1_1",  "Table 1.1: Definitions and abbreviations used in this report"),
        ("t2_1",  "Table 2.1: Comparison of the existing and the proposed system"),
        ("t3_1",  "Table 3.1: Information-gathering methods and what each contributed"),
        ("t3_2",  "Table 3.2: Civic emergency POI categories supported via Overpass API"),
        ("t3_3",  "Table 3.3: Distribution of automated verification tests across modules"),
        ("t3_4",  "Table 3.4: Summary of data sources and validation suites used in SecureHer"),
        ("t4_1",  "Table 4.1: In-scope features of the submitted build"),
        ("t4_2",  "Table 4.2: Out-of-scope items"),
        ("t4_3",  "Table 4.3: Main constraints on the project"),
        ("t5_1",  "Table 5.1: User roles"),
        ("t6_1",  "Table 6.1: Key algorithm and system parameters (from the SRS)"),
        ("t6_2",  "Table 6.2: Main stored entities and key fields"),
        ("t6_3",  "Table 6.3: Basic COCOMO estimate for actual codebase size (16.6 KLOC total / 5.3 KLOC core)"),
        ("t6_4",  "Table 6.4: Planned distribution of effort by phase"),
        ("t7_1",  "Table 7.1: Logical modules of the application"),
        ("t7_2",  "Table 7.2: Frameworks, APIs and cloud gateways used in the application"),
        ("t7_3",  "Table 7.3: Production build artifacts and verified suite metrics"),
        ("t8_1",  "Table 8.1: Test cases, actual results and evidence"),
        ("t8_2",  "Table 8.2: Overall automated verification suite performance"),
        ("t8_3",  "Table 8.3: Analytical communication channel failure probability"),
        ("t8_4",  "Table 8.4: Source file distribution across architectural layers"),
        ("t9_1",  "Table 9.1: Risk register"),
        ("t10_1", "Table 10.1: Planned future enhancements"),
    ]
    lot_rows = [[Paragraph(lbl, S['BodyLeft']), Paragraph(pg(key), S['TocPage'])] for key, lbl in tab_entries]
    t_lot = Table(lot_rows, colWidths=[415, 45])
    t_lot.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'BOTTOM'),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(t_lot)
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 1: INTRODUCTION  <-- STARTS AT ARABIC PAGE 1!
    # =========================================================================
    story.append(MarkerFlowable('chap_start', 'c1'))
    story.append(MarkerFlowable('toc', 'c1'))
    story.append(Paragraph("CHAPTER 1", S['ChapterBanner']))
    story.append(Paragraph("1. INTRODUCTION", S['ChapterTitle']))

    story.append(MarkerFlowable('toc', 's1_1'))
    story.append(Paragraph("1.1 Overview of the Project Domain", S['SecHeading']))
    story.append(Paragraph(
        "Personal safety during daily commutes has become an urgent socio-technical problem as women increasingly travel across urban, suburban, and isolated transit corridors for education and employment. When traveling alone during early morning or late-night hours, commuters rely heavily on smartphones to reach family members or emergency services if harassment, unsafe cab detours, or physical intimidation occurs.",
        S['Body']
    ))
    story.append(Paragraph(
        "Although general-purpose messaging apps and commercial tracking tools are widely installed, most fail precisely when seconds matter. In high-stress emergencies, a user rarely has the calm required to unlock a device, navigate nested menus, copy coordinates, and send alerts manually. Furthermore, areas such as parking basements, rural highways, and crowded transit stations frequently drop 4G/5G mobile data packets, causing cloud-only safety apps to stall silently without delivering an alert.",
        S['Body']
    ))
    story.append(Paragraph(
        "Our project, <b>SecureHer</b>, addresses this gap by combining a cross-platform React Progressive Web Application (PWA), a FastAPI notification microservice, and a native Android Capacitor telephony plugin into one cohesive emergency platform. When an emergency alert is triggered, SecureHer acquires high-accuracy GPS telemetry, dispatches multi-channel alerts via cellular GSM SMS, Brevo HTML email, and Firebase Cloud Messaging (FCM), monitors planned trips via a Trusted Journey countdown watchdog, locates nearby police stations and trauma hospitals within 10 km, and preserves camera evidence with Web Crypto SHA-256 checksums.",
        S['Body']
    ))

    story.append(MarkerFlowable('toc', 's1_2'))
    story.append(Paragraph("1.2 Motivation", S['SecHeading']))
    story.append(Paragraph("We selected this project for four practical engineering reasons:", S['Body']))
    story.append(Paragraph(
        "• <b>Real need.</b> Official crime statistics consistently emphasize late-hour public transit vulnerability [1]. Commercial trackers often fail in cellular data dead zones or bury SOS triggers behind multiple UI clicks, whereas SecureHer prioritizes immediate 3-second hold/1-tap activation.",
        S['BulletItem']
    ))
    story.append(Paragraph(
        "• <b>Multi-channel delivery resilience.</b> Single-channel alerts create single points of failure: push notifications fail if a guardian enables battery saver or Do Not Disturb, while IP endpoints fail during 4G dropouts. Combining native cellular SMS (<i>SmsManager</i>) over voice signaling channels with Brevo email and FCM maximizes survivability.",
        S['BulletItem']
    ))
    story.append(Paragraph(
        "• <b>Zero coordinate fabrication &amp; honest telemetry.</b> Many web applications fall back to arbitrary city coordinates when GPS permission is denied. SecureHer strictly propagates real WGS 84 satellite coordinates, honest staleness flags, and an interactive draggable-pin calibration view so responders are never sent to fabricated centroids.",
        S['BulletItem']
    ))
    story.append(Paragraph(
        "• <b>Learning and societal value.</b> Engineering SecureHer integrates full-stack React/PWA design, geospatial algorithms, native Android JNI telephony, FastAPI REST security, cryptographic hashing, and real-world testing under our final-year Data Sciences Engineering curriculum (23DSEU7J12).",
        S['BulletItem']
    ))

    story.append(MarkerFlowable('toc', 's1_3'))
    story.append(Paragraph("1.3 Objectives", S['SecHeading']))
    story.append(Paragraph("The project has four primary objectives:", S['Body']))
    story.append(Paragraph(
        "1. To engineer a responsive Progressive Web App and native Android wrapper featuring a 3-second press-and-hold SOS activator, instant siren deterrence, and multi-channel alerting via Android <i>SmsManager</i>, Brevo REST API email, and FCM push notifications.",
        S['NumberItem']
    ))
    story.append(Paragraph(
        "2. To build a progressive satellite GNSS acquisition and interactive draggable-pin calibration engine powered by MapLibre GL JS and OpenStreetMap Nominatim without fabricating fallback coordinates.",
        S['NumberItem']
    ))
    story.append(Paragraph(
        "3. To implement proactive transit safety and spatial discovery modules, including a Trusted Journey countdown watchdog supporting overnight midnight transitions and an Overpass API nearby police/hospital finder within a 10 km radius.",
        S['NumberItem']
    ))
    story.append(Paragraph(
        "4. To provide tamper-evident camera/video evidence storage (with back/front camera flip and Web Crypto SHA-256 digests), a discreet Fake Call escape simulator, and downloadable PDF/JSON incident reports under user-isolated Firebase Authentication rules.",
        S['NumberItem']
    ))

    story.append(MarkerFlowable('toc', 's1_4'))
    story.append(Paragraph("1.4 Definitions, Acronyms and Abbreviations", S['SecHeading']))
    story.append(MarkerFlowable('tab', 't1_1'))
    story.append(Paragraph("<i>Table 1.1: Definitions and abbreviations used in this report</i>", S['TableTitle']))
    t1_1_rows = [
        ("SOS", "Save Our Souls / Emergency distress alert broadcast across SMS, email, and push channels"),
        ("PWA", "Progressive Web Application supporting Service Worker caching and offline fallback HTML"),
        ("GNSS", "Global Navigation Satellite System (GPS/GLONASS/Galileo) providing WGS 84 latitude/longitude"),
        ("SmsManager", "Native Android telephony class dispatching GSM/LTE SMS directly over carrier signaling channels"),
        ("FCM", "Firebase Cloud Messaging high-priority push notification delivery service"),
        ("Overpass QL", "Read-only query language for extracting spatial OpenStreetMap emergency POIs"),
        ("SHA-256", "Cryptographic digest via browser Web Crypto API ensuring captured media integrity"),
        ("API / REST", "Application Programming Interface / Representational State Transfer HTTP communication"),
    ]
    story.append(make_data_table(["Term", "Meaning"], t1_1_rows, [110, 350], S))
    story.append(Spacer(1, 6))

    story.append(MarkerFlowable('toc', 's1_5'))
    story.append(Paragraph("1.5 Organisation of the Report", S['SecHeading']))
    story.append(Paragraph(
        "The remainder of this report is organized as follows. Chapter 2 reviews present practices, commercial applications, telephony standards, the problem statement, and advantages of SecureHer. Chapter 3 explains requirement gathering and spatial/test data sources. Chapter 4 defines in-scope features, out-of-scope boundaries, assumptions, and constraints. Chapter 5 presents the functional and non-functional requirements alongside technical, economic, and operational feasibility. Chapter 6 details the 4-layer architecture, pipeline, DFDs, UML diagrams, data schema, and Basic COCOMO effort estimation. Chapter 7 describes implementation modules, setup, coding algorithms, verification metrics, and live screenshots. Chapter 8 covers testing strategy, test cases, traceability, and quantitative evaluation. Chapter 9 presents the risk register, Chapter 10 states limitations and future enhancements, Chapter 11 serves as the user manual, and Chapter 12 lists numbered references.",
        S['Body']
    ))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 2: PRESENT PRACTICES AND TECHNOLOGY
    # =========================================================================
    story.append(MarkerFlowable('toc', 'c2'))
    story.append(Paragraph("CHAPTER 2", S['ChapterBanner']))
    story.append(Paragraph("2. PRESENT PRACTICES AND TECHNOLOGY", S['ChapterTitle']))

    story.append(MarkerFlowable('toc', 's2_1'))
    story.append(Paragraph("2.1 Existing System and Analysis", S['SecHeading']))
    story.append(Paragraph(
        "Current personal safety solutions fall into three broad categories: standalone SOS wearables, consumer family-tracking apps (such as Life360 and bSafe), and national emergency helpline apps (such as 112 India). While helpful in well-connected urban zones, consumer trackers treat mobile data connectivity as an unstated guarantee and focus on continuous background surveillance rather than emergency failover. Table 2.1 compares prevailing practices against the SecureHer platform across 14 technical parameters.",
        S['Body']
    ))
    story.append(MarkerFlowable('tab', 't2_1'))
    story.append(Paragraph("<i>Table 2.1: Comparison of the existing and the proposed system</i>", S['TableTitle']))
    t2_1_rows = [
        ("1", "SOS Trigger Mechanism", "Often buried in menus or triggers instantly on accidental pocket touch.", "Ergonomic 3-second Press & Hold button with deduplication lock prevents false alarms."),
        ("2", "Offline Cellular SMS", "Blocked inside mobile browsers; fails if app relies solely on cloud push.", "Native Capacitor DirectSmsPlugin invokes Android SmsManager over carrier baseband."),
        ("3", "Packet-Data Outages", "Alerts queue indefinitely or drop silently when 4G/5G connectivity fails.", "Cellular SMS delivers on control channels; PWA loads offline shell with 112 dialer."),
        ("4", "Alert Redundancy", "Single-channel push notifications missed in Do Not Disturb mode.", "Concurrent fan-out across Native SMS, Brevo HTML email, and FCM push."),
        ("5", "GPS Freshness Check", "Sends stale cached coordinates or unflagged IP centroids.", "Enforces 120s freshness bounds; explicitly tags stale fixes; zero fake coordinates."),
        ("6", "GPS Drift Calibration", "Users cannot manually correct indoor GPS drift before sending.", "Interactive draggable pin on MapLibre map with Nominatim reverse geocoding."),
        ("7", "Overnight Journey Timer", "Naive string/time comparisons trigger false overdue alarms at midnight.", "Epoch-based 24-hour modulo arithmetic handles midnight crossover seamlessly."),
        ("8", "Nearby Emergency POIs", "Static helpline phone numbers without live spatial mapping.", "Overpass API queries police, hospitals, and fire stations within 10 km + fallback."),
        ("9", "Evidence Preservation", "Photos saved unverified in standard gallery; easy to challenge or lose.", "Camera with back/front lens flip + Web Crypto SHA-256 digest & JSON manifest."),
        ("10", "Acoustic Deterrence", "Relies on downloading static MP3 audio files blocked offline.", "Zero-asset Web Audio API sawtooth oscillator sweeping 750 Hz to 1200 Hz."),
        ("11", "Discreet Exit Strategy", "Limited to overt panic alarms that may escalate awkward encounters.", "Configurable Fake Call simulator with caller presets, timer, and synthesized ringtone."),
        ("12", "Incident Reporting", "Unstructured text notes without standardized formatting.", "Automated jsPDF A4 Incident Reports bundling timeline, GPS, and evidence hashes."),
        ("13", "Data Privacy Scope", "Continuous 24/7 covert tracking even when commuter is safe at home.", "On-demand location polling scoped strictly to authenticated /users/{uid} Firestore paths."),
        ("14", "Cross-Platform Reach", "Usually native-only binary downloads with paywalled subscriptions.", "Installable PWA on any browser plus native Android APK; zero subscription fees."),
    ]
    story.append(make_data_table(["Sr. No.", "Comparison Parameter", "Existing Systems", "Proposed System (SecureHer)"], t2_1_rows, [38, 105, 155, 162], S))
    story.append(Spacer(1, 6))

    story.append(Paragraph("2.1.1 Bottlenecks in the existing system", S['SubSecHeading']))
    story.append(Paragraph("• <b>Internet &amp; single-channel dependency.</b> Cloud-only alerts silently fail inside basements, tunnels, and rural stretches.", S['BulletItem']))
    story.append(Paragraph("• <b>Misleading geolocation.</b> Browser Geolocation calls frequently return stale fixes or coarse ISP tower locations without freshness tags.", S['BulletItem']))
    story.append(Paragraph("• <b>Midnight timer bugs.</b> Naive AM/PM string comparisons fail on commutes spanning 23:30 to 00:30.", S['BulletItem']))
    story.append(Paragraph("• <b>Fragile third-party APIs.</b> Public Overpass endpoints frequently return HTTP 429 or CORS blocks unless multi-mirror failover and local fallbacks exist.", S['BulletItem']))
    story.append(Paragraph("• <b>Missing forensic auditability.</b> Unhashed images/notes offer weak evidentiary integrity after an incident.", S['BulletItem']))

    story.append(Paragraph("2.1.2 Technology available", S['SubSecHeading']))
    story.append(Paragraph(
        "Modern open web standards and hybrid native bridges enable a zero-cost, resilient emergency stack. React 18 and Vite 5 provide fast component reactivity and progressive PWA offline caching [7]. Capacitor 6 bridges web JavaScript to native Java classes on Android [11], unlocking direct telephony via Android SmsManager [2]. MapLibre GL renders hardware-accelerated vector tiles [4], while OpenStreetMap Overpass [9] and Nominatim supply public spatial infrastructure data. Google Firebase Authentication and Cloud Firestore isolate user documents, while Python FastAPI [10] dispatches HTML emergency alerts via Brevo REST API v3 and push messages via FCM. Finally, browser Web Audio and Web Crypto SHA-256 APIs enable synthesizer sirens and tamper-evident evidence hashing without proprietary binaries.",
        S['Body']
    ))

    story.append(MarkerFlowable('toc', 's2_2'))
    story.append(Paragraph("2.2 Problem Statement", S['SecHeading']))
    story.append(Paragraph(
        "Women commuters lack a dependable, low-friction safety tool that operates reliably under unstable packet networks, avoids fabricating fake GPS locations during sensor denial, prevents accidental false alarms while ensuring multi-channel delivery (cellular SMS, transactional email, and push), monitors overnight journeys reliably across midnight, discovers nearby police and hospitals within 10 km despite CORS/API failures, and preserves SHA-256 verifiable evidence.",
        S['Body']
    ))
    story.append(Paragraph(
        "The gap SecureHer fills is a unified, fail-safe safety architecture that (a) pairs a 3-second hold/1-tap trigger with native cellular SMS and Brevo email fan-out, (b) evaluates and calibrates real GPS freshness honestly, (c) tracks journeys across midnight boundaries, and (d) exports courtroom-ready SHA-256 hashed evidence and PDF reports.",
        S['Body']
    ))

    story.append(MarkerFlowable('toc', 's2_3'))
    story.append(Paragraph("2.3 Proposed System", S['SecHeading']))
    story.append(Paragraph(
        "The proposed solution, <b>SecureHer</b>, is a responsive Progressive Web Application and Capacitor Android telematics platform hosted at https://her-a955f.web.app. It unifies emergency SOS dispatching, calibrated live map tracking, Trusted Journey monitoring, nearby civic discovery, evidence preservation, discreet fake-call escape, and automated incident PDF generation.",
        S['Body']
    ))
    story.append(Paragraph("2.3.1 Advantages of the proposed system", S['SubSecHeading']))
    advantages = [
        "<b>Prevent Accidental Triggers (3-Second Hold):</b> Requires intentional press-and-hold (or immediate explicit trigger on SOS screen) with in-flight deduplication locks.",
        "<b>Native Cellular SMS Telephony:</b> DirectSmsPlugin.java invokes Android SmsManager.divideMessage() and sendMultipartTextMessage() without opening the SMS UI.",
        "<b>Concurrent Brevo HTML Emails:</b> Dispatches high-contrast HTML alerts containing timestamps, GPS accuracy, and direct clickable Google Maps links.",
        "<b>Honest GPS Quality Evaluation:</b> Classifies fixes as High (<= 20 m), Moderate (21-100 m), or Poor (> 100 m) with a 120-second freshness window.",
        "<b>Interactive Map Pin Calibration:</b> Lets users drag the location pin to correct indoor multipath drift and update Nominatim addresses live.",
        "<b>Zero MapLibre Sprite Crashes:</b> Custom configureMapMissingImageResolver intercepts missing style sprites with 1x1 transparent pixels.",
        "<b>Midnight Rollover Journey Watchdog:</b> Uses epoch math to handle overnight trips seamlessly and prevents overdue triggers on completed trips.",
        "<b>Resilient 10 km Civic POI Radar:</b> Queries four Overpass API mirrors with Haversine sorting and falls back cleanly to verified emergency helplines (112, 102, 108, 101, 1091).",
        "<b>Dual-Camera Evidence Capture:</b> Supports back ('environment') and front ('user') camera lens flipping plus SHA-256 byte-level verification.",
        "<b>Synthesized 750-1200 Hz Siren:</b> Generates continuous attention-grabbing dual-tone audio via Web Audio API with honest autoplay-policy detection.",
        "<b>Discreet Fake Call Simulator:</b> Simulates incoming phone calls with custom caller names, delay timers, and audio chimes for safe exit.",
        "<b>Structured Incident PDF Exports:</b> Generates institutional A4 PDF reports via jsPDF bundling incident metadata, locations, and SHA-256 evidence hashes."
    ]
    for i, adv in enumerate(advantages, 1):
        story.append(Paragraph(f"{i}.&nbsp;&nbsp;{adv}", S['NumberItem']))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 3: INFORMATION GATHERING
    # =========================================================================
    story.append(MarkerFlowable('toc', 'c3'))
    story.append(Paragraph("CHAPTER 3", S['ChapterBanner']))
    story.append(Paragraph("3. INFORMATION GATHERING", S['ChapterTitle']))

    story.append(MarkerFlowable('toc', 's3_1'))
    story.append(Paragraph("3.1 Methods Used to Collect Requirements", S['SecHeading']))
    story.append(Paragraph(
        "System requirements were collected using standard software engineering practices and structured according to IEEE Std 830-1998 [7] and ISO/IEC/IEEE 29148:2018 [8]. Table 3.1 summarizes the methods examined and how each shaped SecureHer.",
        S['Body']
    ))
    story.append(MarkerFlowable('tab', 't3_1'))
    story.append(Paragraph("<i>Table 3.1: Information-gathering methods and what each contributed</i>", S['TableTitle']))
    t3_1_rows = [
        ("Literature & standards review", "Cellular 3GPP TS 23.040 SMS protocols, RFC 5724, W3C Geolocation & DPDP Act", "Multi-channel failover architecture and on-demand privacy limits."),
        ("Analysis of existing safety apps", "Life360, bSafe, Citizen, ERSS 112 workflow friction and dead-zone failures", "Identified data dependency, fake GPS centroids, and missed push risks."),
        ("API & browser sandbox audit", "Android SEND_SMS permission model, browser Web Audio autoplay policy, Overpass CORS", "Designed DirectSmsPlugin, honest autoplay status reporting, and Overpass fallbacks."),
        ("Field connectivity profiling", "Indoor vs outdoor GNSS accuracy spread and multi-day timer crossover cases", "Created <= 20m target threshold, pin calibration UI, and midnight rollover math."),
        ("SRS & test matrix review", "Functional, non-functional, interface, and security isolation rules", "Finalized FR-01..FR-24, NFR-01..NFR-24, and 8 automated test suites."),
    ]
    story.append(make_data_table(["Method", "What was examined", "Contribution to the project"], t3_1_rows, [115, 175, 170], S))
    story.append(Spacer(1, 6))

    story.append(MarkerFlowable('toc', 's3_2'))
    story.append(Paragraph("3.2 Data Sources and Verification Coverage", S['SecHeading']))
    story.append(Paragraph(
        "Unlike supervised machine-learning defect detectors trained on static image datasets, SecureHer consumes live geospatial telemetry, spatial public infrastructure APIs, user-managed Firestore records, and comprehensive automated verification matrices. Every data source and validation suite used in the build is documented below.",
        S['Body']
    ))
    story.append(Paragraph("3.2.1 Spatial emergency POI categories (Overpass OpenStreetMap)", S['SubSecHeading']))
    story.append(Paragraph(
        "NearbyServicesPage.jsx queries OpenStreetMap Overpass mirrors across four filter categories up to a default radius of 10 km around the commuter's calibrated GPS location, sorting results using the Haversine distance formula (Eq. 7.1).",
        S['Body']
    ))
    story.append(MarkerFlowable('tab', 't3_2'))
    story.append(Paragraph("<i>Table 3.2: Civic emergency POI categories supported via Overpass API</i>", S['TableTitle']))
    t3_2_rows = [
        ("Police Stations", "amenity=police", "112 / 1091 (Fallback)", "Nearby central police & women safety cells within 10 km"),
        ("Hospitals & Trauma", "amenity=hospital", "102 / 108 (Fallback)", "District civil hospitals & 24/7 emergency ICU facilities"),
        ("Fire Stations", "amenity=fire_station", "101 (Fallback)", "Municipal fire brigade and rescue units within search radius"),
        ("All Services Combined", "Union across all 3 tags", "Multi-mirror GET", "Ranked ascending by Haversine straight-line distance (km)"),
    ]
    story.append(make_data_table(["Category", "OSM Tag Filter", "Direct Helpline", "Operational Scope"], t3_2_rows, [105, 115, 95, 145], S))
    story.append(Spacer(1, 6))

    story.append(Paragraph("3.2.2 Telemetry & validation test suites", S['SubSecHeading']))
    story.append(Paragraph(
        "Core safety engines (E2E flows, SOS dispatch contracts, native Android SMS logic, FastAPI endpoints, GPS freshness engine, Trusted Journey time parser, geodesic map circles, and PWA manifest validation) are tested by 8 standalone test scripts comprising 57 automated checks.",
        S['Body']
    ))
    story.append(MarkerFlowable('tab', 't3_3'))
    story.append(Paragraph("<i>Table 3.3: Distribution of automated verification tests across modules</i>", S['TableTitle']))
    t3_3_rows = [
        ("E2E Integration Suite", "test_e2e_integration.mjs", "10", "10 / 10 Passed"),
        ("Emergency SOS Flow Suite", "test_sos_flow.mjs", "13", "13 / 13 Passed"),
        ("Native SMS & FCM Suite", "test_native_sms_sos.mjs", "7", "7 / 7 Passed"),
        ("Backend FastAPI Endpoints", "test_backend_endpoints.py", "10", "10 / 10 Passed"),
        ("Trusted Journey Engine", "test_trusted_journey_engine.mjs", "5", "5 / 5 Passed"),
        ("PWA Validation Suite", "test_pwa_validation.mjs", "5", "5 / 5 Passed"),
        ("GPS Accuracy & Freshness", "test_gps_accuracy_engine.mjs", "4", "4 / 4 Passed"),
        ("MapLibre Geodesic Utils", "test_map_utils.mjs", "3", "3 / 3 Passed"),
        ("Total Verified Checks", "8 Automated Scripts", "57", "57 / 57 (100% Pass)"),
    ]
    story.append(make_data_table(["Suite Name", "Verification Script", "Checks", "Observed Outcome"], t3_3_rows, [130, 145, 55, 130], S))
    story.append(Spacer(1, 6))

    story.append(Paragraph("3.2.3 Simulated fault and edge-case telemetry", S['SubSecHeading']))
    story.append(Paragraph(
        "To prevent silent failures during real-world stress conditions, our test suites explicitly inject synthetic fault scenarios: revoked GPS permissions (ensuring zero fallback to hardcoded Mumbai coordinates), stale 300-second GPS fixes, malformed contact emails, missing Brevo credentials, expired Firebase JWT tokens, rapid double-click SOS races, suspended Web Audio contexts, and Overpass HTTP 406/CORS denials.",
        S['Body']
    ))

    story.append(Paragraph("3.2.4 Summary of data sources and validation suites", S['SubSecHeading']))
    story.append(MarkerFlowable('tab', 't3_4'))
    story.append(Paragraph("<i>Table 3.4: Summary of data sources and validation suites used in SecureHer</i>", S['TableTitle']))
    t3_4_rows = [
        ("Firebase Auth & Firestore", "NoSQL subcollections", "User-scoped profiles, contacts, safetyEvents, journeys"),
        ("OSM Overpass & Nominatim", "External Spatial APIs", "4 redundant Overpass mirrors + address reverse geocoding"),
        ("Browser Local & Web Crypto", "Client LocalStorage / SubtleCrypto", "Offline evidence photos/videos & SHA-256 digests"),
        ("Automated Test Harnesses", "8 Node.js & Python Suites", "57 deterministic unit, contract & E2E verification assertions"),
    ]
    story.append(make_data_table(["Data Source", "Storage / Mechanism", "Role in System"], t3_4_rows, [135, 135, 190], S))
    story.append(Spacer(1, 6))

    story.append(Paragraph("3.2.5 Data observations", S['SubSecHeading']))
    story.append(Paragraph("• Overpass public instances occasionally reject POST bodies with HTTP 406 or omit CORS headers from certain origins; switching to URL-encoded GET queries across 4 mirrors plus a deterministic local helpline fallback eliminates blank error screens.", S['BulletItem']))
    story.append(Paragraph("• W3C Geolocation fixes exceeding 120 seconds in age must be labeled [Stale Fix] rather than presented as live movement.", S['BulletItem']))
    story.append(Paragraph("• Backend unit tests in test_backend_endpoints.py mock Firebase Admin and Brevo HTTP responses locally; live Brevo SMTP inbox acceptance depends on valid configured BREVO_API_KEY and verified BREVO_SENDER_EMAIL.", S['BulletItem']))

    story.append(MarkerFlowable('toc', 's3_3'))
    story.append(Paragraph("3.3 Key Findings from Information Gathering", S['SecHeading']))
    story.append(Paragraph("• Direct background SMS dispatch is technically impossible inside standard mobile browser sandboxes; only a native wrapper (Capacitor DirectSmsPlugin.java) can invoke Android SmsManager without user confirmation.", S['BulletItem']))
    story.append(Paragraph("• A complete emergency architecture must never rely on a single delivery provider or assume uninterrupted 4G data coverage.", S['BulletItem']))
    story.append(Paragraph("• Editable profile inputs must isolate controlled state cleanly to avoid losing focus on keystrokes on mobile viewports.", S['BulletItem']))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 4: PROJECT SCOPE
    # =========================================================================
    story.append(MarkerFlowable('toc', 'c4'))
    story.append(Paragraph("CHAPTER 4", S['ChapterBanner']))
    story.append(Paragraph("4. PROJECT SCOPE", S['ChapterTitle']))

    story.append(MarkerFlowable('toc', 's4_1'))
    story.append(Paragraph("4.1 In-Scope Features", S['SecHeading']))
    story.append(Paragraph(
        "This section states clearly what the submitted SecureHer build implements (in scope) versus what remains outside its current boundaries (out of scope). Table 4.1 summarizes every implemented capability.",
        S['Body']
    ))
    story.append(MarkerFlowable('tab', 't4_1'))
    story.append(Paragraph("<i>Table 4.1: In-scope features of the submitted build</i>", S['TableTitle']))
    t4_1_rows = [
        ("Auth & Editable Profile", "Email/Password & Google Auth signup, login, password reset, editable user profile (full focus retention).", "Implemented"),
        ("Emergency Contacts", "Add, prioritize, validate E.164 phones and emails, sync across Firestore and LocalStorage.", "Implemented"),
        ("1-Tap / Hold-3s SOS", "Prominent SOS trigger with 3-second hold guard, instant SMS/email dispatch & deduplication.", "Implemented"),
        ("Native Android SMS", "Custom Capacitor DirectSmsPlugin.java invoking SmsManager with multipart PDU splitting.", "Implemented"),
        ("Brevo Email & FCM Push", "FastAPI microservice + client Brevo REST v3 fallback dispatching HTML alert cards + map links.", "Implemented"),
        ("Live GPS & Calibration", "Progressive watchPosition polling, accuracy categorization, draggable pin & Nominatim geocoder.", "Implemented"),
        ("MapLibre Sprite Fix", "Dynamic configureMapMissingImageResolver preventing WebGL shader/tile stalls.", "Implemented"),
        ("Trusted Journey Engine", "Destination setup, ETA epoch tracking across midnight crossover, completion & overdue checks.", "Implemented"),
        ("Nearby Services (10 km)", "Overpass multi-mirror spatial search (Police, Hospitals, Fire) + Haversine distance & fallbacks.", "Implemented"),
        ("Evidence Camera Vault", "Photo/video capture with front/back flip-camera toggle & Web Crypto SHA-256 verification.", "Implemented"),
        ("Deterrence & Escape", "Web Audio 750-1200 Hz siren synthesizer, Fake Call simulator & Indian Emergency Helplines.", "Implemented"),
        ("Incident PDF Reports", "Structured A4 jsPDF reports combining timestamps, GPS, contacts & cryptographic hashes.", "Implemented"),
    ]
    story.append(make_data_table(["Feature", "What the system does", "Status"], t4_1_rows, [120, 265, 75], S))
    story.append(Spacer(1, 6))

    story.append(MarkerFlowable('toc', 's4_2'))
    story.append(Paragraph("4.2 Out-of-Scope Items", S['SecHeading']))
    story.append(Paragraph(
        "To maintain transparent academic engineering rigor, items outside the scope of the submitted build are listed in Table 4.2.",
        S['Body']
    ))
    story.append(MarkerFlowable('tab', 't4_2'))
    story.append(Paragraph("<i>Table 4.2: Out-of-scope items</i>", S['TableTitle']))
    t4_2_rows = [
        ("Direct ERSS 112 CAD API integration", "State police Computer-Aided Dispatch APIs require government agency authorization; dials 112/1091 instead."),
        ("Silent background SMS in web browsers", "Prohibited by browser sandboxes; PWA uses RFC 5724 sms: composer fallback."),
        ("Hardware Bluetooth (BLE) wearables", "No external microcontroller wrist-band or hardware pendant is included in this software release."),
        ("Automatic background OS wake when closed", "Mobile browsers pause web JS timers once the tab/PWA process is force-killed by OS memory managers."),
        ("On-device neural scream / audio detection", "Triggering relies on deliberate user interaction or overdue journey expiry; listed in future work (Ch. 10)."),
        ("Cloud-hosted continuous video RTMP streams", "Captured photos and video snippets are hashed and persisted locally in browser storage rather than live streamed."),
    ]
    story.append(make_data_table(["Item", "Reason"], t4_2_rows, [175, 285], S))
    story.append(Spacer(1, 6))

    story.append(MarkerFlowable('toc', 's4_3'))
    story.append(Paragraph("4.3 Assumptions and Constraints", S['SecHeading']))
    story.append(MarkerFlowable('tab', 't4_3'))
    story.append(Paragraph("<i>Table 4.3: Main constraints on the project</i>", S['TableTitle']))
    t4_3_rows = [
        ("Android permission grant", "Silent hardware SMS requires runtime SEND_SMS and READ_PHONE_STATE user permissions plus an active SIM card."),
        ("HTTPS secure context", "W3C Geolocation, Camera MediaStream, Web Crypto, and Service Workers execute exclusively over HTTPS (or localhost)."),
        ("External quota limits", "Brevo free transactional tier enforces daily sending limits; public Overpass servers rate-limit rapid repetitive polling."),
        ("Client storage limits", "LocalStorage/IndexedDB quotas constrain the total duration of high-definition video stored directly in browser evidence vaults."),
        ("GPS hardware availability", "Sub-20 m satellite lock requires open sky / handheld GNSS hardware; desktop browsers often fall back to Wi-Fi/IP fixes."),
        ("Decision-support disclaimer", "SecureHer assists emergency alerting and documentation; it does not replace law enforcement or emergency medical dispatchers."),
    ]
    story.append(make_data_table(["Constraint", "Description"], t4_3_rows, [140, 320], S))
    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 5: REQUIREMENT ANALYSIS AND FEASIBILITY STUDY
    # =========================================================================
    story.append(MarkerFlowable('toc', 'c5'))
    story.append(Paragraph("CHAPTER 5", S['ChapterBanner']))
    story.append(Paragraph("5. REQUIREMENT ANALYSIS AND FEASIBILITY STUDY", S['ChapterTitle']))

    story.append(MarkerFlowable('toc', 's5_1'))
    story.append(Paragraph("5.1 Requirement Analysis", S['SecHeading']))
    story.append(Paragraph(
        "The software requirements follow IEEE 830-1998 and organize every capability from authentication and geolocation through multi-channel SOS dispatch, journey tracking, evidence preservation, and reporting.",
        S['Body']
    ))
    story.append(Paragraph("5.1.1 User roles", S['SubSecHeading']))
    story.append(MarkerFlowable('tab', 't5_1'))
    story.append(Paragraph("<i>Table 5.1: User roles</i>", S['TableTitle']))
    t5_1_rows = [
        ("Registered Commuter", "Implemented (Primary)", "Sign up/login, edit profile, manage contacts, trigger SOS, calibrate GPS pin, track Trusted Journeys, locate nearby services, capture evidence, export PDFs."),
        ("Trusted Guardian", "Implemented (Recipient)", "Receive SMS (native/RFC 5724), Brevo HTML alert emails with live Google Maps links, and FCM push alerts without mandatory app install."),
        ("System Admin / Agency CAD", "Future work", "Centralized dashboard for institutional security teams or ERSS 112 civic control rooms (Chapter 10)."),
    ]
    story.append(make_data_table(["Role", "Status", "Capabilities"], t5_1_rows, [115, 95, 250], S))
    story.append(Spacer(1, 6))

    story.append(Paragraph("5.1.2 Functional requirements", S['SubSecHeading']))
    story.append(Paragraph("<b>Authentication &amp; Profile</b>", S['BodyBold']))
    reqs_auth = [
        "FR-01. Users register and log in using Firebase Email/Password or Google OAuth, with protected-route enforcement.",
        "FR-02. Users fully edit profile fields (full name, phone, blood group, medical notes, address) without input blur or state loss.",
        "FR-03. Users add, edit, mark primary, and prioritize emergency contacts synced between Firestore and LocalStorage.",
        "FR-04. Unauthenticated access attempts to protected safety routes automatically redirect to the login page.",
    ]
    for r in reqs_auth:
        story.append(Paragraph(f"•&nbsp;&nbsp;{r}", S['BulletItem']))

    story.append(Paragraph("<b>Geolocation &amp; Mapping</b>", S['BodyBold']))
    reqs_geo = [
        "FR-05. Progressive GNSS acquisition (enableHighAccuracy: true, maximumAge: 0) targets <= 20 m satellite lock.",
        "FR-06. Fixes are categorized into High (<= 20 m), Moderate (21-100 m), Poor (> 100 m), or Unknown, and tagged stale beyond 120 seconds.",
        "FR-07. When GPS is denied or unavailable, the system never fabricates coordinates (e.g., never injects default city centroids).",
        "FR-08. Users interactively drag the MapLibre pin or search addresses via Nominatim to manually calibrate coordinates.",
        "FR-09. Dynamic missing-sprite resolution intercepts unmapped MapLibre style images with transparent RGBA pixels.",
    ]
    for r in reqs_geo:
        story.append(Paragraph(f"•&nbsp;&nbsp;{r}", S['BulletItem']))

    story.append(Paragraph("<b>Multi-Channel SOS &amp; Deterrence</b>", S['BodyBold']))
    reqs_sos = [
        "FR-10. A 3-second press-and-hold (or explicit SOS trigger) initiates parallel alert fan-out with in-flight deduplication locks.",
        "FR-11. On native Android builds, DirectSmsPlugin.java dispatches multipart GSM SMS directly via SmsManager.",
        "FR-12. On web browsers, the system cleanly reports browser limitations and offers RFC 5724 sms: composer links.",
        "FR-13. Brevo transactional emails (via FastAPI or fallback REST v3) send HTML cards with clickable Google Maps coordinates.",
        "FR-14. FastAPI /api/sos/push dispatches Firebase Cloud Messaging alerts and prunes expired registration tokens.",
        "FR-15. Web Audio API generates a 750-1200 Hz sawtooth siren and honestly detects/reports autoplay blocks for manual resume.",
    ]
    for r in reqs_sos:
        story.append(Paragraph(f"•&nbsp;&nbsp;{r}", S['BulletItem']))

    story.append(Paragraph("<b>Journey Tracking, Nearby POI, Evidence &amp; Reporting</b>", S['BodyBold']))
    reqs_rest = [
        "FR-16. Trusted Journey lets users set destination and ETA; epoch calculations accurately handle overnight midnight rollovers.",
        "FR-17. Completed/cancelled journeys strictly suppress false overdue notifications; active overdue journeys escalate cleanly.",
        "FR-18. Nearby Services queries Overpass mirrors for police, hospitals, and fire stations within a 10 km radius with Haversine ranking.",
        "FR-19. Evidence Camera records photos/videos, provides a Flip Camera toggle ('environment' back vs 'user' front lens), and hashes via SHA-256.",
        "FR-20. Integrity verifier recomputes SHA-256 bytes from stored media and reports passed/failed tamper status.",
        "FR-21. Fake Call simulator displays an authentic incoming call screen with timer countdown and caller presets.",
        "FR-22. Structured safety incidents can be logged and exported as institutional A4 PDF reports using jsPDF.",
        "FR-23. PWA manifest and Service Worker cache the app shell and offline.html helpline fallback page.",
        "FR-24. All safety events are written exclusively under user-isolated Firestore paths (/users/{uid}/safetyEvents).",
    ]
    for r in reqs_rest:
        story.append(Paragraph(f"•&nbsp;&nbsp;{r}", S['BulletItem']))

    story.append(Paragraph("5.1.3 Non-functional requirements", S['SubSecHeading']))
    nfrs = [
        "<b>Performance (NFR-01 to NFR-04):</b> Optimistic UI SOS state renders immediately; production build produces compressed chunks (React + Vite) with asynchronous MapLibre loading; geodesic circle computation executes in O(1) time (< 1 ms).",
        "<b>Security &amp; Privacy (NFR-05 to NFR-10):</b> Firebase JWT verification on FastAPI endpoints (/api/sos/email, /api/sos/push, /api/journey/share); Firestore security rules enforce UID isolation; zero covert background surveillance when idle.",
        "<b>Usability &amp; Accessibility (NFR-11 to NFR-14):</b> Clear 3-second hold/1-tap triggers, single-page sidebar/bottom navigation, instant inline validation feedback, and 1-click flip-camera controls.",
        "<b>Reliability &amp; Fault Tolerance (NFR-15 to NFR-19):</b> Promise.allSettled prevents email outages from blocking SMS; multi-mirror Overpass queries fall back to local verified helpline entries; audio autoplay refusal never crashes SOS dispatch.",
        "<b>Maintainability &amp; Portability (NFR-20 to NFR-24):</b> Modular service files (permissionService.js, smsService.js, mapUtils.js, journeyTimeUtils.js, cryptoUtils.js); runs across desktop/mobile browsers and Android 8.0+ APKs; automated verification across 8 test suites.",
    ]
    for n in nfrs:
        story.append(Paragraph(f"•&nbsp;&nbsp;{n}", S['BulletItem']))

    story.append(MarkerFlowable('toc', 's5_2'))
    story.append(Paragraph("5.2 Feasibility Study", S['SecHeading']))
    story.append(Paragraph("5.2.1 Technical feasibility", S['SubSecHeading']))
    story.append(Paragraph(
        "The project uses mature, well-documented technologies: React 18.3, Vite 5.4, MapLibre GL 6.x, Capacitor 6 Android runtime, Python FastAPI, Firebase Auth/Firestore/Hosting, and Brevo REST API v3. Every critical hardware interface (Geolocation, MediaDevices camera flipping, Web Audio synthesizer, Web Crypto SHA-256, and Android SmsManager) is officially supported on standard modern Android phones without requiring root access.",
        S['Body']
    ))
    story.append(Paragraph("5.2.2 Economic feasibility", S['SubSecHeading']))
    story.append(Paragraph(
        "Development utilizes 100% open-source libraries and zero-cost cloud tiers (Firebase Spark/Blaze free quotas, OpenStreetMap Overpass/Nominatim, and Brevo free transactional daily quota). There are no recurring licensing fees for end users or academic deployment.",
        S['Body']
    ))
    story.append(Paragraph("5.2.3 Operational feasibility", S['SubSecHeading']))
    story.append(Paragraph(
        "No machine learning or technical knowledge is needed by commuters or guardians. Guardians do not even need the SecureHer app installed to respond—they receive standard mobile SMS texts and readable HTML emails with direct clickable Google Maps links.",
        S['Body']
    ))
    story.append(PageBreak())
