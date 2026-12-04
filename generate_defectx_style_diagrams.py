import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np

os.makedirs("Project_Reports/defectx_figs", exist_ok=True)
os.makedirs("public/assets", exist_ok=True)

# Print-friendly clean monochrome / light-grayscale palette matching Defect X visual layout for B&W printing
C_WHITE = "#FFFFFF"
C_TEXT = "#111111"
C_BORDER = "#222222"
C_HEADER = "#2B2B2B"
C_LAYER_BG = ["#F4F4F4", "#EBEBEB", "#E3E3E3", "#EDEDED"]
C_BOX_FILL = "#FFFFFF"
C_DECISION = "#E0E0E0"
C_DARK_NODE = "#1F1F1F"
C_LIGHT_FILL = "#F5F5F5"

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial']


def save(fig, name):
    p1 = os.path.join("Project_Reports/defectx_figs", name)
    p2 = os.path.join("public/assets", name)
    fig.savefig(p1, dpi=300, bbox_inches='tight', facecolor=C_WHITE)
    fig.savefig(p2, dpi=300, bbox_inches='tight', facecolor=C_WHITE)
    plt.close(fig)
    print(f"Saved: {p1}")


def draw_box(ax, x, y, w, h, text, fc=C_BOX_FILL, ec=C_BORDER, lw=1.0, fontsize=7.5, bold=False, tc=C_TEXT, rounded=True):
    if rounded:
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.08",
                           facecolor=fc, edgecolor=ec, linewidth=lw)
    else:
        p = patches.Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw)
    ax.add_patch(p)
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=fontsize,
            fontweight='bold' if bold else 'normal', color=tc, linespacing=1.25)


def arrow(ax, x1, y1, x2, y2, lw=1.0, ls='-', style='->'):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=style, color=C_BORDER, lw=lw, linestyle=ls, shrinkA=0, shrinkB=0))


# =============================================================================
# FIGURE 6.1: High-Level System Architecture (4-Layer Stack matching Fig 6.1)
# =============================================================================
def fig6_1_architecture():
    fig, ax = plt.subplots(figsize=(9.5, 6.2), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.8)
    ax.axis('off')

    layers = [
        ("Presentation layer (React 18.3 PWA / Tailwind CSS / Mobile & Desktop UI)", 5.15, 1.35, C_LAYER_BG[0],
         ["Landing &\nAuth", "Safety\nDashboard", "1-Tap / Hold\nSOS", "Trusted\nJourney", "Nearby Civic\nServices", "Evidence &\nPDF Vault", "Profile &\nFake Call"]),
        ("Application layer (Context State, Orchestration & API Gateways)", 3.45, 1.30, C_LAYER_BG[1],
         ["AuthContext\n(Firebase JWT)", "SafetyContext\n(SOS + Debounce)", "JourneyEngine\n(Midnight Modulo)", "ReportBuilder\n(jsPDF + SHA-256)"]),
        ("Safety Engine & Edge Telematics Layer (Web APIs + Native Bridge)", 1.75, 1.30, C_LAYER_BG[2],
         ["GNSS Locator &\nPin Calibration", "MapLibre GL &\nSprite Resolver", "DirectSmsPlugin\n(Android SmsMgr)", "Brevo Email &\nFCM Gateway", "Web Audio Siren &\nMediaRecorder"]),
        ("Data & Persistence Layer (Cloud Firestore + Offline Browser Storage)", 0.15, 1.20, C_LAYER_BG[3],
         ["users/{uid}\n& contacts", "safetyEvents\n(Audit Log)", "journeys\n(ETA Trail)", "LocalStorage &\nIndexedDB Vault", "Overpass OSM\n& PWA Cache"])
    ]

    for idx, (title, y, h, bg, boxes) in enumerate(layers):
        outer = FancyBboxPatch((0.2, y), 9.6, h, boxstyle="round,pad=0.03,rounding_size=0.06",
                               facecolor=bg, edgecolor=C_BORDER, linewidth=1.1)
        ax.add_patch(outer)
        ax.text(0.4, y + h - 0.18, title, ha='left', va='center', fontsize=8.2, fontweight='bold', color=C_TEXT)
        n = len(boxes)
        margin_x = 0.4
        avail_w = 9.2
        gap = 0.14
        bw = (avail_w - gap * (n - 1)) / n
        bh = h - 0.48
        by = y + 0.14
        for j, btext in enumerate(boxes):
            bx = margin_x + j * (bw + gap)
            draw_box(ax, bx, by, bw, bh, btext, fc=C_WHITE, ec=C_BORDER, lw=0.9, fontsize=7.0, bold=False)

        if idx < len(layers) - 1:
            next_top = layers[idx+1][1] + layers[idx+1][2]
            arrow(ax, 5.0, y - 0.02, 5.0, next_top + 0.04, lw=1.2, style='<->')

    save(fig, "fig6_1_architecture.png")


# =============================================================================
# FIGURE 6.2: Multi-Channel SOS & Telemetry Processing Pipeline
# =============================================================================
def fig6_2_pipeline():
    fig, ax = plt.subplots(figsize=(10.0, 3.8), dpi=300)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 4.0)
    ax.axis('off')

    # Top row (left to right)
    top_nodes = [
        (0.2, 2.3, 1.75, 1.15, "SOS Input /\nHold 3s Trigger\n(or Journey Due)", C_LIGHT_FILL),
        (2.3, 2.3, 1.85, 1.15, "Acquire GNSS Fix\nenableHighAccuracy\n<=20m or Cache", C_WHITE),
        (4.5, 2.3, 1.85, 1.15, "Platform & Net Gate\nNative Android vs\nWeb / PWA Mode", C_DECISION),
        (6.7, 2.3, 1.75, 1.15, "Acoustic Deterrent\n750-1200 Hz Siren\n+ Autoplay Check", C_WHITE),
        (8.75, 2.3, 1.55, 1.15, "Native GSM SMS\nDirectSmsPlugin\nSmsManager RIL", C_WHITE),
    ]
    for x, y, w, h, txt, fc in top_nodes:
        draw_box(ax, x, y, w, h, txt, fc=fc, lw=1.0, fontsize=7.2)

    for i in range(len(top_nodes) - 1):
        x1 = top_nodes[i][0] + top_nodes[i][2]
        x2 = top_nodes[i+1][0]
        arrow(ax, x1 + 0.03, 2.88, x2 - 0.03, 2.88, lw=1.1)

    # Bottom row (right to left flow or continuation)
    bot_nodes = [
        (8.55, 0.55, 1.75, 1.15, "Brevo Email REST\nPOST /api/sos/email\nHTML + Map Link", C_WHITE),
        (6.45, 0.55, 1.75, 1.15, "FCM Push Alert\nPOST /api/sos/push\nGuardian Devices", C_WHITE),
        (4.35, 0.55, 1.75, 1.15, "Evidence Capture\nPhoto/Video + Mic\nWeb Crypto SHA-256", C_WHITE),
        (2.25, 0.55, 1.75, 1.15, "Firestore Audit Log\nusers/{uid}/\nsafetyEvents/{id}", C_WHITE),
        (0.20, 0.55, 1.70, 1.15, "Live UI Status &\nRFC 5724 SMS\n/ PDF Export", C_LIGHT_FILL),
    ]
    for x, y, w, h, txt, fc in bot_nodes:
        draw_box(ax, x, y, w, h, txt, fc=fc, lw=1.0, fontsize=7.2)

    # Connector from top right down to bottom right
    arrow(ax, 9.45, 2.26, 9.45, 1.74, lw=1.1)
    for i in range(len(bot_nodes) - 1):
        x1 = bot_nodes[i][0]
        x2 = bot_nodes[i+1][0] + bot_nodes[i+1][2]
        arrow(ax, x1 - 0.03, 1.12, x2 + 0.03, 1.12, lw=1.1)

    # Web fallback dotted branch from Gate down to Live UI
    arrow(ax, 5.42, 2.26, 5.42, 1.95, lw=0.9, ls='--', style='-')
    ax.plot([5.42, 1.05], [1.95, 1.95], color=C_BORDER, lw=0.9, ls='--')
    arrow(ax, 1.05, 1.95, 1.05, 1.74, lw=0.9, ls='--')
    ax.text(3.3, 2.02, "Browser sandbox -> RFC 5724 sms: URI composer fallback", fontsize=6.6, style='italic', ha='center')

    ax.text(5.25, 0.18, "Execution uses Promise.allSettled() so cellular SMS succeeds even if IP gateways (Brevo/FCM) time out.",
            fontsize=7.0, style='italic', ha='center', color=C_TEXT)

    save(fig, "fig6_2_pipeline.png")


# =============================================================================
# FIGURE 6.3: Context Diagram
# =============================================================================
def fig6_3_context():
    fig, ax = plt.subplots(figsize=(9.5, 4.6), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.0)
    ax.axis('off')

    # Center oval
    ell = patches.Ellipse((5.0, 2.6), 3.3, 1.5, facecolor=C_DARK_NODE, edgecolor=C_BORDER, lw=1.4)
    ax.add_patch(ell)
    ax.text(5.0, 2.6, "SecureHer Platform\n(PWA + FastAPI + Android Bridge)", ha='center', va='center',
            fontsize=8.5, fontweight='bold', color=C_WHITE, linespacing=1.3)

    # Top inputs
    draw_box(ax, 2.3, 4.0, 2.3, 0.75, "Input: GNSS Hardware &\nInteractive Map Pin", fc=C_LIGHT_FILL, fontsize=7.5)
    draw_box(ax, 5.4, 4.0, 2.4, 0.75, "External APIs: OpenStreetMap\nOverpass & Nominatim", fc=C_LIGHT_FILL, fontsize=7.5)
    arrow(ax, 3.6, 3.98, 4.3, 3.32)
    arrow(ax, 6.4, 3.98, 5.7, 3.32)

    # Left actor (Commuter User)
    draw_box(ax, 0.35, 2.15, 2.0, 0.9, "Commuter User\n(Auth / SOS Trigger /\nJourney & Evidence)", fc=C_LIGHT_FILL, fontsize=7.5, bold=True)
    arrow(ax, 2.38, 2.6, 3.32, 2.6, style='<->')

    # Right output (Trusted Contacts & Responders)
    draw_box(ax, 7.5, 2.05, 2.2, 1.1, "Outputs:\nDirect SMS, Brevo Email,\nFCM Push & 112 Dialer\n-> Trusted Guardians", fc=C_LIGHT_FILL, fontsize=7.3)
    arrow(ax, 6.68, 2.6, 7.46, 2.6)

    # Bottom capability summaries
    bots = [
        (0.4, 0.35, 2.1, 0.85, "Trigger 1-Tap SOS &\nSound Acoustic Siren"),
        (2.75, 0.35, 2.1, 0.85, "Monitor Trusted Journey\n& Midnight Overdue ETA"),
        (5.1, 0.35, 2.1, 0.85, "Locate Police & Hospitals\n(Within 10km Radius)"),
        (7.45, 0.35, 2.15, 0.85, "Record SHA-256 Evidence\n& Export PDF Reports"),
    ]
    for x, y, w, h, t in bots:
        draw_box(ax, x, y, w, h, t, fc=C_WHITE, fontsize=7.2)
        arrow(ax, 5.0, 1.84, x + w/2, y + h + 0.03)

    save(fig, "fig6_3_context.png")


# =============================================================================
# FIGURE 6.4: Use Case Diagram
# =============================================================================
def fig6_4_usecase():
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    # Boundary rectangle
    rect = patches.Rectangle((2.2, 0.2), 5.6, 5.2, facecolor="#FAFAFA", edgecolor=C_BORDER, lw=1.2)
    ax.add_patch(rect)
    ax.text(5.0, 5.18, "SecureHer Safety System (PWA & Android App)", ha='center', va='center', fontsize=8.5, fontweight='bold')

    # Stick figure helper
    def actor(x, y, label):
        ax.add_patch(patches.Circle((x, y + 0.55), 0.2, facecolor=C_WHITE, edgecolor=C_BORDER, lw=1.2))
        ax.plot([x, x], [y + 0.35, y - 0.15], color=C_BORDER, lw=1.2)
        ax.plot([x - 0.3, x + 0.3], [y + 0.15, y + 0.15], color=C_BORDER, lw=1.2)
        ax.plot([x, x - 0.25], [y - 0.15, y - 0.55], color=C_BORDER, lw=1.2)
        ax.plot([x, x + 0.25], [y - 0.15, y - 0.55], color=C_BORDER, lw=1.2)
        ax.text(x, y - 0.8, label, ha='center', va='center', fontsize=7.5, fontweight='bold')

    actor(1.0, 2.8, "Registered\nCommuter User")
    actor(9.0, 2.8, "Trusted Guardian /\nResponder")

    ucs = [
        ("UC-01: Sign Up / Log In & Edit Profile", 4.65, C_LIGHT_FILL, True, False),
        ("UC-02: Manage Trusted Emergency Contacts", 4.10, C_LIGHT_FILL, True, False),
        ("UC-03: Trigger 1-Tap / Hold-3s Emergency SOS", 3.55, C_DECISION, True, True),
        ("UC-04: Capture & Calibrate GPS Pin on Map", 3.00, C_LIGHT_FILL, True, False),
        ("UC-05: Start & Monitor Trusted Journey (ETA)", 2.45, C_LIGHT_FILL, True, True),
        ("UC-06: Locate Nearby Police / Hospitals (10km)", 1.90, C_LIGHT_FILL, True, False),
        ("UC-07: Capture Camera Evidence (SHA-256 Vault)", 1.35, C_LIGHT_FILL, True, False),
        ("UC-08: Activate Fake Call / Siren Deterrent", 0.80, C_LIGHT_FILL, True, False),
        ("UC-09: Generate Incident PDF Report", 0.45, C_WHITE, True, False),
    ]
    for label, y, fc, left_conn, right_conn in ucs:
        el = patches.Ellipse((4.8, y), 4.0, 0.36, facecolor=fc, edgecolor=C_BORDER, lw=0.9)
        ax.add_patch(el)
        ax.text(4.8, y, label, ha='center', va='center', fontsize=7.0)
        if left_conn:
            ax.plot([1.35, 2.8], [2.8, y], color=C_BORDER, lw=0.7)
        if right_conn:
            ax.plot([6.8, 8.65], [y, 2.8], color=C_BORDER, lw=0.8)

    # <<include>> annotation
    ax.annotate("<<include>>", xy=(6.8, 3.00), xytext=(7.25, 3.55),
                arrowprops=dict(arrowstyle="->", color=C_BORDER, ls='--', lw=0.8),
                fontsize=6.5, style='italic', ha='center')

    save(fig, "fig6_4_usecase.png")


# =============================================================================
# FIGURE 6.5: Data Flow Diagram (Level 1)
# =============================================================================
def fig6_5_dfd():
    fig, ax = plt.subplots(figsize=(9.5, 6.2), dpi=300)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 7.2)
    ax.axis('off')

    # External entities (top)
    draw_box(ax, 0.4, 6.3, 2.0, 0.65, "Commuter User", fc=C_LIGHT_FILL, bold=True, rounded=False)
    draw_box(ax, 8.0, 6.3, 2.1, 0.65, "Trusted Guardian &\nBrevo / FCM / SMS", fc=C_LIGHT_FILL, bold=True, rounded=False)

    # Processes (circles - slightly wider radius 0.72 with compact text)
    def proc(x, y, label):
        c = patches.Circle((x, y), 0.70, facecolor=C_WHITE, edgecolor=C_BORDER, lw=1.1)
        ax.add_patch(c)
        ax.text(x, y, label, ha='center', va='center', fontsize=6.6, fontweight='bold')

    proc(1.4, 4.9, "1.0\nAuth &\nProfile")
    proc(4.5, 4.9, "2.0\nGNSS GPS &\nCalibrate")
    proc(8.8, 4.9, "3.0\nSOS Fan-Out\n& Siren")
    proc(1.4, 2.2, "4.0\nTrusted\nJourney")
    proc(4.5, 2.2, "5.0\nNearby\nOverpass POI")
    proc(8.8, 2.2, "6.0\nEvidence &\nPDF Report")

    # Data Stores placed cleanly between rows without blocking arrows
    def store(x, y, w, h, label):
        ax.add_patch(patches.Rectangle((x, y), w, h, facecolor=C_LIGHT_FILL, edgecolor='none', zorder=1))
        ax.plot([x, x+w], [y+h, y+h], color=C_BORDER, lw=1.1, zorder=2)
        ax.plot([x, x+w], [y, y], color=C_BORDER, lw=1.1, zorder=2)
        ax.plot([x, x], [y, y+h], color=C_BORDER, lw=1.1, zorder=2)
        ax.text(x + w/2, y + h/2, label, ha='center', va='center', fontsize=6.5, zorder=3)

    store(0.3, 3.35, 2.2, 0.48, "D1: Users & Contacts\n(Firestore / LocalStorage)")
    store(3.3, 3.35, 2.4, 0.48, "D2: Safety Events Log\n(users/{uid}/safetyEvents)")
    store(6.4, 3.35, 2.3, 0.48, "D3: Active Journeys\n(ETA & Check-ins)")
    store(3.3, 0.45, 2.4, 0.48, "D4: Evidence Vault\n(SHA-256 + LocalStorage)")
    store(6.6, 0.45, 2.5, 0.48, "D5: Civic POI & Reports\n(OSM Cache / jsPDF)")

    arrow(ax, 1.4, 6.28, 1.4, 5.62)
    arrow(ax, 2.42, 6.45, 4.05, 5.45)
    arrow(ax, 5.22, 4.9, 8.08, 4.9)
    arrow(ax, 8.9, 5.62, 8.9, 6.28)
    arrow(ax, 1.4, 4.18, 1.4, 3.85)
    arrow(ax, 4.5, 4.18, 4.5, 3.85)
    arrow(ax, 8.2, 4.42, 5.72, 3.65)
    # Route 4.0 -> 3.0 cleanly via bottom-right corridor or dashed arc
    ax.plot([2.1, 2.9, 2.9, 8.8], [2.4, 2.4, 4.2, 4.2], color=C_BORDER, lw=1.0, ls='-')
    arrow(ax, 8.8, 4.2, 8.8, 4.18, lw=1.0)
    arrow(ax, 1.85, 2.75, 6.38, 3.58)
    arrow(ax, 8.4, 1.58, 5.72, 0.72)
    arrow(ax, 4.9, 1.58, 7.1, 0.95)
    arrow(ax, 8.8, 1.48, 8.2, 0.95)

    save(fig, "fig6_5_dfd.png")


# =============================================================================
# FIGURE 6.6: Activity Diagram
# =============================================================================
def fig6_6_activity():
    fig, ax = plt.subplots(figsize=(7.2, 6.4), dpi=300)
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 7.6)
    ax.axis('off')

    ax.add_patch(patches.Circle((3.6, 7.25), 0.15, facecolor=C_TEXT))
    arrow(ax, 3.6, 7.1, 3.6, 6.85)

    steps = [
        (2.1, 6.25, 3.0, 0.55, "Open SecureHer & Authenticate", C_LIGHT_FILL),
        (1.8, 5.25, 3.6, 0.55, "Poll GNSS Hardware / Calibrate Map Pin", C_WHITE),
        (1.9, 4.25, 3.4, 0.55, "Tap / Hold 3s SOS or Journey Overdue", C_DECISION),
        (1.7, 2.95, 3.8, 0.65, "Fork: Play Siren + Record Mic + Get SMS Body", C_WHITE),
        (1.7, 1.95, 3.8, 0.65, "Dispatch DirectSmsPlugin (Android RIL)\nor RFC 5724 SMS URI Fallback", C_WHITE),
        (1.7, 1.00, 3.8, 0.60, "Send Brevo Email & FCM Push + Log Event", C_WHITE),
    ]
    for i, (x, y, w, h, t, fc) in enumerate(steps):
        draw_box(ax, x, y, w, h, t, fc=fc, fontsize=7.3)
        if i < len(steps) - 1:
            arrow(ax, 3.6, y - 0.02, 3.6, steps[i+1][1] + steps[i+1][3] + 0.03)

    # Error/Cancel loop branch on right
    draw_box(ax, 5.7, 4.25, 1.9, 0.55, "De-escalate Safe\n(Confirm Cancelled)", fc=C_LIGHT_FILL, fontsize=7.0)
    arrow(ax, 5.32, 4.52, 5.68, 4.52)

    # End node
    arrow(ax, 3.6, 0.98, 3.6, 0.62)
    ax.add_patch(patches.Circle((3.6, 0.4), 0.18, facecolor=C_WHITE, edgecolor=C_TEXT, lw=1.4))
    ax.add_patch(patches.Circle((3.6, 0.4), 0.10, facecolor=C_TEXT))

    save(fig, "fig6_6_activity.png")


# =============================================================================
# FIGURE 6.7: Sequence Diagram
# =============================================================================
def fig6_7_sequence():
    fig, ax = plt.subplots(figsize=(10.0, 4.8), dpi=300)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 5.2)
    ax.axis('off')

    actors = [
        (0.95, "User"),
        (2.65, "React UI /\nSafetyContext"),
        (4.45, "Geolocation /\nPermissionSvc"),
        (6.25, "DirectSmsPlugin\n/ SmsManager"),
        (8.05, "FastAPI /\nBrevo API"),
        (9.65, "Firestore /\nFCM")
    ]
    for x, lbl in actors:
        draw_box(ax, x - 0.72, 4.4, 1.44, 0.58, lbl, fc=C_DARK_NODE, tc=C_WHITE, fontsize=7.0, bold=True, rounded=False)
        ax.plot([x, x], [4.38, 0.3], color=C_BORDER, lw=0.8, ls='--')

    msgs = [
        (0.95, 2.65, 4.05, "1. Hold 3s SOS / Auto Escalate"),
        (2.65, 4.45, 3.65, "2. requestLocationAccess()"),
        (4.45, 2.65, 3.30, "3. {lat, lng, accuracy} (or null)"),
        (2.65, 2.65, 2.95, "4. sosAlarm.play() [750-1200 Hz]"),
        (2.65, 6.25, 2.55, "5. DirectSms.sendSms(phone, mapUrl)"),
        (6.25, 2.65, 2.20, "6. dispatched_to_carrier / sms: URI"),
        (2.65, 8.05, 1.85, "7. POST /api/sos/email (Brevo v3)"),
        (8.05, 2.65, 1.50, "8. HTTP 201 provider_accepted"),
        (2.65, 9.65, 1.15, "9. Log safetyEvents + POST /api/sos/push"),
        (9.65, 0.95, 0.75, "10. Live Status Receipt & Guardian Alert"),
    ]
    for x1, x2, y, lbl in msgs:
        if x1 == x2:
            ax.plot([x1, x1 + 0.5, x1 + 0.5], [y, y, y - 0.16], color=C_BORDER, lw=0.9)
            arrow(ax, x1 + 0.5, y - 0.16, x1 + 0.03, y - 0.16, lw=0.9)
            ax.text(x1 + 0.56, y - 0.05, lbl, fontsize=6.7, va='center')
        else:
            arrow(ax, x1, y, x2, y, lw=0.9)
            mid = (x1 + x2) / 2
            ax.text(mid, y + 0.08, lbl, fontsize=6.7, ha='center', va='bottom',
                    bbox=dict(boxstyle='square,pad=0.05', facecolor=C_WHITE, edgecolor='none'))

    save(fig, "fig6_7_sequence.png")


# =============================================================================
# FIGURE 6.8: Class Diagram
# =============================================================================
def fig6_8_class():
    fig, ax = plt.subplots(figsize=(10.0, 5.2), dpi=300)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    def u_class(x, y, w, h, name, attrs, methods):
        ax.add_patch(patches.Rectangle((x, y), w, h, facecolor=C_WHITE, edgecolor=C_BORDER, lw=1.0))
        hdr_h = 0.36
        ax.add_patch(patches.Rectangle((x, y + h - hdr_h), w, hdr_h, facecolor=C_DARK_NODE, edgecolor=C_BORDER, lw=1.0))
        ax.text(x + w/2, y + h - hdr_h/2, name, ha='center', va='center', fontsize=7.6, fontweight='bold', color=C_WHITE)
        mid_y = y + h * 0.48
        ax.plot([x, x + w], [mid_y, mid_y], color=C_BORDER, lw=0.8)
        ax.text(x + 0.1, y + h - hdr_h - 0.08, attrs, ha='left', va='top', fontsize=6.3, linespacing=1.22)
        ax.text(x + 0.1, mid_y - 0.08, methods, ha='left', va='top', fontsize=6.3, linespacing=1.22)

    u_class(0.25, 3.3, 2.8, 2.0, "AuthContext",
            "- user: FirebaseUser\n- userProfile: dict\n- loading: bool",
            "+ login(email, pwd)\n+ signup(userData)\n+ signInWithGoogle()")
    u_class(3.75, 3.3, 3.0, 2.0, "SafetyContext",
            "- emergencyContacts: List\n- sosActive: bool\n- activeJourney: dict",
            "+ triggerSOS(reason)\n+ stopSOS()\n+ startJourney(cfg)")
    u_class(7.45, 3.3, 2.8, 2.0, "PermissionService",
            "- maxAgeMs: int = 120000\n- highThreshold: int = 20",
            "+ requestLocationAccess()\n+ getAccuracyCategory()\n+ isLocationFresh()")

    u_class(0.25, 0.4, 2.8, 2.0, "SmsService / DirectSms",
            "- isNative: bool\n- permissions: sms",
            "+ dispatchEmergencySms()\n+ buildEmergencySmsText()\n+ canSendSms()")
    u_class(3.75, 0.4, 3.0, 2.0, "SafetyApiClient & Brevo",
            "- apiBaseUrl: str\n- brevoEndpoint: str",
            "+ dispatchSOSAlert()\n+ sendDirectBrevoEmail()\n+ dispatchSOSPushAlert()")
    u_class(7.45, 0.4, 2.8, 2.0, "Crypto & IncidentPdfSvc",
            "- algorithm: SHA-256\n- pageSize: A4 (jsPDF)",
            "+ computeSHA256FromDataUrl()\n+ verifyEvidenceIntegrity()\n+ generateIncidentReportPdf()")

    arrow(ax, 3.08, 4.3, 3.72, 4.3)
    arrow(ax, 6.78, 4.3, 7.42, 4.3)
    arrow(ax, 4.5, 3.28, 1.8, 2.42)
    arrow(ax, 5.25, 3.28, 5.25, 2.42)
    arrow(ax, 6.0, 3.28, 8.6, 2.42)

    save(fig, "fig6_8_class.png")


# =============================================================================
# FIGURE 6.9: Entity-Relationship Diagram
# =============================================================================
def fig6_9_erd():
    fig, ax = plt.subplots(figsize=(10.0, 4.2), dpi=300)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 4.5)
    ax.axis('off')

    def entity(x, y, w, h, title, fields):
        ax.add_patch(patches.Rectangle((x, y), w, h, facecolor=C_WHITE, edgecolor=C_BORDER, lw=1.0))
        ax.add_patch(patches.Rectangle((x, y + h - 0.34), w, 0.34, facecolor=C_DARK_NODE, edgecolor=C_BORDER, lw=1.0))
        ax.text(x + w/2, y + h - 0.17, title, ha='center', va='center', fontsize=7.3, fontweight='bold', color=C_WHITE)
        ax.text(x + 0.1, y + h - 0.44, fields, ha='left', va='top', fontsize=6.4, linespacing=1.25)

    entity(0.25, 0.45, 2.2, 1.8, "USER", "uid (PK)\nfullName\nemail, phone\nfcmTokens[]\nupdatedAt")
    entity(3.05, 2.45, 2.4, 1.8, "EMERGENCY_CONTACT", "contactId (PK)\nuserId (FK)\nname, phone, email\nisPrimary\npriorityOrder")
    entity(6.15, 2.45, 2.45, 1.8, "SAFETY_EVENT", "eventId (PK)\nuserId (FK)\ntriggerType, status\nlat, lng, accuracy\nsms & email dispatch")
    entity(3.05, 0.25, 2.4, 1.75, "TRUSTED_JOURNEY", "journeyId (PK)\nuserId (FK)\ndestinationLabel\nexpectedArrivalEpoch\nstatus (active/done)")
    entity(6.15, 0.25, 2.45, 1.75, "INCIDENT_REPORT", "reportId (PK)\nuserId (FK)\ncategory, severity\ndescription, notes\nevidenceHash (FK)")
    entity(8.95, 1.35, 1.35, 1.8, "EVIDENCE_VAULT", "evId (PK)\nsha256Hash\nbyteSize\ncameraFacing\ntimestamp")

    # 1..N links
    ax.plot([2.45, 3.05], [1.8, 3.35], color=C_BORDER, lw=1.0)
    ax.text(2.55, 2.15, "1", fontsize=7, fontweight='bold')
    ax.text(2.85, 3.05, "N", fontsize=7, fontweight='bold')

    ax.plot([2.45, 3.05], [1.2, 1.15], color=C_BORDER, lw=1.0)
    ax.text(2.55, 1.0, "1", fontsize=7, fontweight='bold')
    ax.text(2.9, 1.0, "N", fontsize=7, fontweight='bold')

    ax.plot([5.45, 6.15], [3.35, 3.35], color=C_BORDER, lw=1.0)
    ax.text(5.55, 3.45, "1", fontsize=7, fontweight='bold')
    ax.text(5.98, 3.45, "N", fontsize=7, fontweight='bold')

    ax.plot([5.45, 6.15], [1.15, 1.15], color=C_BORDER, lw=1.0)
    ax.text(5.55, 1.25, "1", fontsize=7, fontweight='bold')
    ax.text(5.98, 1.25, "N", fontsize=7, fontweight='bold')

    ax.plot([8.60, 8.95], [1.4, 2.1], color=C_BORDER, lw=1.0)
    ax.text(8.62, 1.25, "1", fontsize=7, fontweight='bold')
    ax.text(8.82, 1.85, "N", fontsize=7, fontweight='bold')

    save(fig, "fig6_9_erd.png")


# =============================================================================
# FIGURE 6.10: Project Plan (Gantt Chart - 28 Weeks matching Defect X)
# =============================================================================
def fig6_10_gantt():
    tasks = [
        ("Topic selection & literature review", 1, 4),
        ("Requirement gathering & SRS", 3, 5),
        ("System architecture & Firestore schema", 6, 4),
        ("Frontend PWA UI & Auth setup", 9, 5),
        ("GPS engine & MapLibre resolver", 12, 5),
        ("Native Android SMS & Brevo API", 15, 5),
        ("Trusted Journey & Nearby POI", 18, 5),
        ("Evidence Camera, PDF & Fake Call", 20, 4),
        ("Automated Testing (8 Suites) & Field", 23, 4),
        ("Documentation & final report", 25, 4),
    ]
    fig, ax = plt.subplots(figsize=(9.2, 4.0), dpi=300)
    y_pos = np.arange(len(tasks))[::-1]
    for i, (label, start, dur) in enumerate(tasks):
        ax.barh(y_pos[i], dur, left=start, height=0.58, color="#2D2D2D", edgecolor=C_BORDER)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([t[0] for t in tasks], fontsize=8)
    ax.set_xlabel("Project week", fontsize=8.5, fontweight='bold')
    ax.set_xlim(1, 29)
    ax.set_xticks([1, 4, 7, 10, 13, 16, 19, 22, 25, 28])
    ax.grid(axis='x', linestyle='--', alpha=0.5, color='#888888')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    save(fig, "fig6_10_gantt.png")


# =============================================================================
# FIGURE 8.1 & 8.2: Automated Verification & Empirical Latency Benchmarks
# =============================================================================
def fig8_1_suites():
    suites = [
        "E2E Integration",
        "SOS Delivery Flow",
        "Native SMS & FCM",
        "Backend FastAPI",
        "Trusted Journey",
        "PWA Validation",
        "GPS Accuracy",
        "MapLibre Utils"
    ]
    passed = [10, 13, 7, 10, 5, 5, 4, 3]
    total = [10, 13, 7, 10, 5, 5, 4, 3]

    fig, ax = plt.subplots(figsize=(8.6, 3.6), dpi=300)
    y = np.arange(len(suites))[::-1]
    bars = ax.barh(y, passed, height=0.58, color="#333333", edgecolor="#000000", label="Passed Assertions")
    ax.set_yticks(y)
    ax.set_yticklabels(suites, fontsize=8.5)
    ax.set_xlabel("Verified Test Checks / Assertions (All 100% Passed)", fontsize=8.5, fontweight='bold')
    ax.set_xlim(0, 15.5)
    for bar, p, t in zip(bars, passed, total):
        ax.text(bar.get_width() + 0.25, bar.get_y() + bar.get_height()/2,
                f"{p}/{t} PASS", va='center', fontsize=8, fontweight='bold')
    ax.grid(axis='x', linestyle='--', alpha=0.4)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    save(fig, "fig8_1_suites.png")


def fig8_2_gps_accuracy():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.5), dpi=300)

    # Left panel: Real measured codebase composition (Lines of Code across layers)
    cats = ["Safety Pages\n(11 UI Views)", "Components &\nAuth/Landing", "Services &\nCrypto/PDF", "Context &\nRoutes", "FastAPI &\nJava Plugin"]
    locs = [6222, 5082, 3156, 1222, 937]
    x = np.arange(len(cats))
    b1 = ax1.bar(x, locs, width=0.52, color="#4A4A4A", edgecolor="#000000")
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=6.6)
    ax1.set_ylabel("Measured Source Lines (LOC)", fontsize=8)
    ax1.set_title("SecureHer Codebase Distribution (~16.6 KLOC)", fontsize=8.3, fontweight='bold')
    for b, v in zip(b1, locs):
        ax1.text(b.get_x() + b.get_width()/2, v + 180, f"{v:,}", ha='center', fontsize=7.0, fontweight='bold')
    ax1.set_ylim(0, 9200)
    ax1.grid(axis='y', linestyle='--', alpha=0.4)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)

    # Right panel: Analytical channel survivability assuming P_f(SMS)=0.05, P_f(Email)=0.08
    chans = ["Push Only\n(FCM)", "Email Only\n(Brevo)", "Native SMS\n(Android RIL)", "Dual Channel\n(SMS + Email)"]
    vals = [88.0, 92.0, 95.0, 99.6]
    bars2 = ax2.bar(np.arange(4), vals, width=0.52, color=["#B0B0B0", "#888888", "#555555", "#1A1A1A"], edgecolor="#000000")
    ax2.set_xticks(np.arange(4))
    ax2.set_xticklabels(chans, fontsize=7.2)
    ax2.set_ylabel("Analytical Availability (%)", fontsize=8)
    ax2.set_ylim(75, 103)
    ax2.set_title("Analytical Channel Survivability Model (Eq. 8.3)", fontsize=8.3, fontweight='bold')
    for b, v in zip(bars2, vals):
        ax2.text(b.get_x() + b.get_width()/2, v + 0.6, f"{v:.1f}%", ha='center', fontsize=7.5, fontweight='bold')
    ax2.grid(axis='y', linestyle='--', alpha=0.4)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)

    plt.tight_layout()
    save(fig, "fig8_2_reliability.png")


if __name__ == "__main__":
    print("Generating all Defect-X style diagrams for SecureHer...")
    fig6_1_architecture()
    fig6_2_pipeline()
    fig6_3_context()
    fig6_4_usecase()
    fig6_5_dfd()
    fig6_6_activity()
    fig6_7_sequence()
    fig6_8_class()
    fig6_9_erd()
    fig6_10_gantt()
    fig8_1_suites()
    fig8_2_gps_accuracy()
    print("All 12 Defect-X style figures generated cleanly!")
