"""Генерує low-fidelity SVG-wireframes за 08_Figma_Brief_v1.0.md (ручний резервний маршрут, розділ 16 методички).
SVG імпортується у Figma (перетягнути файл) як редаговані векторні й текстові шари."""
from pathlib import Path
from xml.sax.saxutils import escape

W, H = 1440, 900
OUT = Path(__file__).parent
INK, MID, LIGHT, FILL, WHITE = "#222", "#777", "#bbb", "#eee", "#fff"
FONT = "Inter, Arial, sans-serif"

ISSUES = [
    (1, "Login fails after password reset", "Open", "High", "Agent A"),
    (2, "Payment page timeout", "In Progress", "Critical", "Agent B"),
    (3, "Broken link in footer", "Resolved", "High", "Agent B"),
    (4, "Crash on export to CSV", "Closed", "Critical", "Agent A"),
    (5, "Typo on settings page", "Open", "Normal", "—"),
    (6, "Slow search on large projects", "Open", "Not Set", "—"),
]


class Svg:
    def __init__(self, frame_id, w=W, h=H):
        self.parts, self.w, self.h, self.id = [], w, h, frame_id

    def rect(self, x, y, w, h, fill=WHITE, stroke=LIGHT, r=4, name=None, dash=False):
        d = ' stroke-dasharray="6 4"' if dash else ""
        nm = f' id="{escape(name)}"' if name else ""
        self.parts.append(f'<rect{nm} x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
                          f'stroke="{stroke}"{d}/>')

    def text(self, x, y, s, size=16, color=INK, weight=400, anchor="start"):
        self.parts.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{color}" '
                          f'font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')

    def button(self, x, y, label, w=None, primary=False, disabled=False, name=None):
        w = w or 24 + 9 * len(label)
        fill = INK if primary and not disabled else (FILL if disabled else WHITE)
        color = WHITE if primary and not disabled else (LIGHT if disabled else INK)
        self.rect(x, y, w, 40, fill=fill, stroke=LIGHT if disabled else INK, name=name or f"Button / {label}")
        self.text(x + w / 2, y + 26, label, 15, color, 600 if primary else 400, "middle")
        return w

    def field(self, x, y, w, label, value="", h=44, error=None, disabled=False):
        self.text(x, y - 8, label, 14, MID)
        self.rect(x, y, w, h, fill=FILL if disabled else WHITE, stroke="#c33" if error else (LIGHT if disabled else MID),
                  name=f"Field / {label}")
        if value:
            self.text(x + 12, y + 28, value, 15, LIGHT if disabled else INK)
        if error:
            self.text(x, y + h + 20, error, 13, "#c33")

    def select(self, x, y, w, value, disabled=False, hint=None):
        self.rect(x, y, w, 40, fill=FILL if disabled else WHITE, stroke=LIGHT if disabled else MID, name="Select")
        self.text(x + 12, y + 26, value, 15, LIGHT if disabled else INK)
        self.text(x + w - 22, y + 26, "▾", 15, LIGHT if disabled else MID)
        if hint:
            self.text(x, y + 60, hint, 13, MID)

    def header(self, user="Agent A (Team Member)"):
        self.rect(0, 0, self.w, 64, fill=FILL, stroke=FILL, r=0, name="Header")
        self.text(32, 40, "Mini Issue Tracker", 20, INK, 700)
        self.text(self.w - 32, 40, f"Signed in: {user}", 14, MID, anchor="end")

    def save(self):
        body = "\n".join(self.parts)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}"><title>{escape(self.id)}</title>'
               f'<rect width="100%" height="100%" fill="{WHITE}"/>{body}</svg>')
        (OUT / f"{self.id}.svg").write_text(svg, encoding="utf-8")


def issues_list(frame_id, tab, rows, empty_text=None):
    s = Svg(frame_id)
    s.header()
    s.text(32, 120, "Issues", 28, INK, 700)
    for i, name in enumerate(("All", "Important")):
        x = 32 + i * 140
        active = name == tab
        s.rect(x, 140, 130, 40, fill=INK if active else WHITE, stroke=INK, name=f"Tab / {name}")
        s.text(x + 65, 166, name, 15, WHITE if active else INK, 600, "middle")
    s.button(W - 32 - 130, 140, "New Issue", 130, primary=True)
    cols = [("ID", 32), ("Title", 110), ("Status", 760), ("Priority", 960), ("Assignee", 1160)]
    s.rect(32, 200, W - 64, 48, fill=FILL, stroke=LIGHT, r=0, name="Table header")
    for c, x in cols:
        s.text(x + 12, 230, c, 14, MID, 600)
    if not rows:
        s.rect(32, 248, W - 64, 200, stroke=LIGHT, r=0, name="Empty state")
        s.text(W / 2, 340, empty_text, 18, MID, anchor="middle")
        if frame_id == "S-02-C":
            s.text(W / 2, 372, "Create the first issue with “New Issue”.", 14, MID, anchor="middle")
    for i, (iid, title, status, prio, who) in enumerate(rows):
        y = 248 + i * 56
        s.rect(32, y, W - 64, 56, stroke=LIGHT, r=0, name=f"Issue Row / #{iid}")
        for (c, x), v in zip(cols, (f"#{iid}", title, status, prio, who)):
            s.text(x + 12, y + 34, v, 15, MID if v in ("Not Set", "—") else INK)
    s.save()


def create_modal(frame_id, validation):
    s = Svg(frame_id)
    s.header()
    s.rect(0, 64, W, H - 64, fill="#00000022", stroke="none", r=0, name="Overlay")
    x, y = 420, 170
    s.rect(x, y, 600, 520, stroke=MID, r=8, name="Modal / Create Issue")
    s.text(x + 32, y + 52, "New issue", 24, INK, 700)
    s.field(x + 32, y + 110, 536, "Title *", "" if validation else "Login fails",
            error="Title is required" if validation else None)
    s.field(x + 32, y + 210, 536, "Description *", "" if validation else "Application crashes after login", h=160,
            error="Description is required" if validation else None)
    s.button(x + 600 - 32 - 110, y + 440, "Create", 110, primary=True)
    s.button(x + 600 - 32 - 110 - 16 - 110, y + 440, "Cancel", 110)
    s.save()


def details_panel(s, x, y, status, user_label, can_assign, can_prio, status_targets, status_hint):
    s.text(x, y, user_label, 14, MID, 600)
    y += 36
    s.field(x, y, 260, "Assignee", "Agent B", disabled=not can_assign)
    s.button(x + 272, y + 2, "Apply", 80, disabled=not can_assign)
    if not can_assign:
        s.text(x, y + 66, "Only Team Lead can assign", 13, MID)
    y += 100
    s.field(x, y, 260, "Priority", "High", disabled=not can_prio)
    s.button(x + 272, y + 2, "Apply", 80, disabled=not can_prio)
    if not can_prio:
        s.text(x, y + 66, "Only Team Lead can set priority", 13, MID)
    y += 100
    enabled = bool(status_targets)
    s.field(x, y, 260, f"Status (current: {status})", status_targets[0] if enabled else status, disabled=not enabled)
    s.button(x + 272, y + 2, "Apply", 80, disabled=not enabled)
    if status_hint:
        s.text(x, y + 66, status_hint, 13, MID)


def details():
    s = Svg("S-03")
    s.header("Agent B (Team Member)")
    s.text(32, 104, "← Back to list", 15, INK)
    s.text(32, 152, "#3  Broken link in footer", 28, INK, 700)
    meta = [("Status", "Resolved"), ("Priority", "High"), ("Assignee", "Agent B"), ("Author", "Agent A"),
            ("Created at", "2026-12-01 10:15")]
    for i, (k, v) in enumerate(meta):
        s.text(32 + i * 170, 196, k, 13, MID)
        s.text(32 + i * 170, 220, v, 16, INK, 600)
    s.text(32, 270, "Description", 14, MID)
    s.text(32, 296, "The “Privacy” link in the footer opens a 404 page on all public pages.", 16)
    s.rect(32, 330, 820, 1, fill=LIGHT, stroke=LIGHT, r=0)
    s.text(32, 370, "Comments", 18, INK, 700)
    for i, (who, when, txt) in enumerate([("Agent B", "2026-12-02 09:40", "Fixed the route, waiting for deploy."),
                                          ("Lead", "2026-12-02 11:05", "Please verify on staging before closing.")]):
        y = 392 + i * 84
        s.rect(32, y, 820, 72, fill=FILL, stroke=FILL, name=f"Comment Item / {i + 1}")
        s.text(48, y + 26, f"{who} · {when}", 13, MID, 600)
        s.text(48, y + 52, txt, 15)
    s.field(32, 590, 820, "Add a comment", "", h=96)
    s.button(32 + 820 - 150, 700, "Add comment", 150, primary=True)
    s.rect(900, 90, 508, 420, fill=WHITE, stroke=LIGHT, name="Controls panel")
    details_panel(s, 924, 122, "Resolved", "You are: Agent B — assignee", False, False,
                  ["In Progress", "Closed"], "Allowed: In Progress, Closed")
    s.save()


def reference():
    s = Svg("REF-01", w=1800, h=1250)
    s.text(32, 48, "REF-01 · Review notes (not part of the product UI)", 24, INK, 700)
    contexts = [("Team Member — not assignee", False, False, [], "Only the assignee can change status"),
                ("Team Member — assignee", False, False, ["Closed", "In Progress"], "Allowed: Closed, In Progress"),
                ("Team Lead — not assignee", True, True, [], "Only the assignee can change status"),
                ("Team Lead — assignee", True, True, ["Closed", "In Progress"], "Allowed: Closed, In Progress")]
    for i, (label, a, p, targets, hint) in enumerate(contexts):
        x = 32 + i * 440
        s.rect(x - 12, 80, 420, 400, stroke=LIGHT, dash=True, name=f"Context / {label}")
        details_panel(s, x, 112, "Resolved", label, a, p, targets, hint)
    s.text(32, 540, "Status control by current status (assignee view)", 18, INK, 700)
    for i, (st, targets, hint) in enumerate([("Open", ["In Progress"], "Allowed: In Progress"),
                                             ("In Progress", ["Resolved"], "Allowed: Resolved"),
                                             ("Resolved", ["In Progress", "Closed"], "Allowed: In Progress, Closed"),
                                             ("Closed", [], "Closed issue has no further transitions")]):
        x = 32 + i * 440
        s.field(x, 590, 260, f"Status (current: {st})", targets[0] if targets else st, disabled=not targets)
        s.button(x + 272, 592, "Apply", 80, disabled=not targets)
        s.text(x, 656, hint, 13, MID)
    s.text(32, 730, "Transitions (BR-08.1): Open → In Progress · In Progress → Resolved · Resolved → Closed · "
                    "Resolved → In Progress. Closed: none.", 15)
    s.text(32, 760, "Important = priority ∈ {High, Critical} AND status ≠ Closed (Resolved stays Important; "
                    "Not Set is not Important).", 15)
    s.text(32, 820, "Empty / error examples", 18, INK, 700)
    for i, msg in enumerate(["No important open issues", "No comments yet", "Comment cannot be empty",
                             "Comment was not saved. Try again."]):
        s.rect(32 + i * 440, 846, 420, 56, fill=FILL, stroke=LIGHT, name=f"Message / {msg}")
        s.text(48 + i * 440, 880, msg, 15, "#c33" if "not" in msg.lower() and "Comment" in msg else MID)
    s.text(32, 960, "Simulation note (D-08): sample data and fixed results; no real login, database or "
                    "server-side permission check.", 15, MID)
    s.save()


def auth():
    s = Svg("S-01")
    s.rect(520, 260, 400, 300, stroke=MID, r=8, name="Auth boundary")
    s.text(720, 340, "Mini Issue Tracker", 26, INK, 700, "middle")
    s.text(720, 390, "Authentication entry — mechanism TBD", 15, MID, anchor="middle")
    s.button(620, 450, "Continue", 200, primary=True)
    s.save()


if __name__ == "__main__":
    auth()
    issues_list("S-02-A", "All", ISSUES)
    important = [r for r in ISSUES if r[3] in ("High", "Critical") and r[2] != "Closed"]
    issues_list("S-02-B", "Important", important)
    issues_list("S-02-C", "All", [], "No issues yet")
    create_modal("M-01", validation=False)
    create_modal("M-01-V", validation=True)
    details()
    reference()
    print(sorted(p.name for p in OUT.glob("*.svg")))
