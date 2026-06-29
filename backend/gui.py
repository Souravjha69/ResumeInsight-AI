import math, os, sys, threading
import tkinter as tk
from tkinter import filedialog

sys.path.insert(0, os.path.dirname(__file__))

import customtkinter as ctk
import joblib
import numpy as np
from PIL import Image, ImageTk
from pypdf import PdfReader

from ats_score import (calculate_ats_score, generate_improvements,
                       calculate_jd_match_score, generate_jd_improvements)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

ROOT_DIR       = os.path.dirname(os.path.dirname(__file__))
MODEL_PATH     = os.path.join(ROOT_DIR, "models", "resume_classifier.pkl")
VECTORIZER_PATH= os.path.join(ROOT_DIR, "models", "tfidf_vectorizer.pkl")

# ── Palette ───────────────────────────────────────────────────────────────────
BG          = "#07091a"   # Near-black navy
GLASS       = "#0d1428"   # Frosted card bg
GLASS2      = "#111d35"   # Slightly lighter glass
GLOW        = "#1e3a6e"   # Dim blue glow border
GLOW_BRIGHT = "#2563eb"   # Active blue glow
GLOW_TEAL   = "#0d6b61"   # Teal glow (JD)

PRIMARY     = "#4f46e5"   # Indigo
PRIMARY_HV  = "#6366f1"
TEAL        = "#0d9488"
TEAL_HV     = "#14b8a6"
SEC_BTN     = "#131e35"   # Secondary button bg
SEC_BORDER  = "#1e3a6e"

GREEN       = "#22c55e"
AMBER       = "#f59e0b"
RED         = "#ef4444"
BLUE        = "#3b82f6"
PURPLE      = "#a855f7"

TEXT        = "#f1f5f9"
SUBTEXT     = "#94a3b8"
MUTED       = "#475569"

BADGE = {"critical":(RED,"●"), "warning":(AMBER,"●"),
         "info":(BLUE,"●"),    "success":(GREEN,"●")}


# ── Helpers ───────────────────────────────────────────────────────────────────
def _clr(s):
    return GREEN if s >= 80 else (AMBER if s >= 60 else RED)

def _lbl(s):
    return "Excellent" if s >= 80 else ("Good" if s >= 60 else ("Fair" if s >= 40 else "Needs Work"))

def _read_file(path):
    if path.lower().endswith(".pdf"):
        r = PdfReader(path)
        return "\n".join(p.extract_text() or "" for p in r.pages).strip()
    with open(path, encoding="utf-8") as f:
        return f.read()


# ── Gradient background canvas ────────────────────────────────────────────────
class _GradientCanvas(tk.Canvas):
    def __init__(self, parent, **kw):
        super().__init__(parent, highlightthickness=0, **kw)
        self._img   = None
        self._after = None
        self.bind("<Configure>", self._schedule)

    def _schedule(self, _=None):
        if self._after:
            self.after_cancel(self._after)
        self._after = self.after(60, self._draw)

    def _draw(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 10 or h < 10:
            return
        y = np.linspace(0, 1, h).reshape(-1, 1)
        x = np.linspace(0, 1, w).reshape(1, -1)
        t = y * 0.7 + x * 0.3

        # Base dark gradient: near-black navy → deep purple-blue
        R = np.clip(7  + 14*t,  0, 255).astype(np.uint8)
        G = np.clip(9  +  6*t,  0, 255).astype(np.uint8)
        B = np.clip(26 + 30*t,  0, 255).astype(np.uint8)

        # Subtle top-left purple glow
        dist = np.sqrt((y * h * 0.6)**2 + (x * w * 0.4)**2)
        glow = np.exp(-dist / (min(w, h) * 0.55))
        R = np.clip(R + glow * 18, 0, 255).astype(np.uint8)
        B = np.clip(B + glow * 40, 0, 255).astype(np.uint8)

        arr = np.stack([R, G, B], axis=2)
        img = Image.fromarray(arr, "RGB")
        self._img = ImageTk.PhotoImage(img)
        self.delete("all")
        self.create_image(0, 0, anchor="nw", image=self._img)


# ── Score Gauge (Canvas arc) ──────────────────────────────────────────────────
class ScoreGauge(tk.Canvas):
    SZ = 185

    def __init__(self, parent, label="ATS SCORE", **kw):
        super().__init__(parent, width=self.SZ, height=self.SZ,
                         bg=GLASS, highlightthickness=0, **kw)
        self._label   = label
        self._target  = 0
        self._current = 0
        self._aid     = None
        self._draw(0)

    def _draw(self, s):
        self.delete("all")
        cx = cy = self.SZ // 2
        r  = cx - 20
        x0, y0, x1, y1 = cx-r, cy-r, cx+r, cy+r

        # Track ring
        self.create_arc(x0, y0, x1, y1, start=135, extent=-270,
                        style="arc", outline="#1a2d4a", width=13)

        if s > 0:
            col = _clr(s)
            # Soft outer glow (3 rings, decreasing opacity)
            for off, alpha in [(7,"#0a1020"),(5,"#0d1530"),(3,"#101840")]:
                ro = r + off
                self.create_arc(cx-ro, cy-ro, cx+ro, cy+ro,
                                start=135, extent=-(s/100*270),
                                style="arc", outline=alpha, width=16)
            # Active arc
            self.create_arc(x0, y0, x1, y1, start=135,
                            extent=-(s/100*270),
                            style="arc", outline=col, width=13)
            # End-cap dot
            ang = math.radians(135 - s/100*270)
            dx  = cx + r * math.cos(ang)
            dy  = cy - r * math.sin(ang)
            self.create_oval(dx-6, dy-6, dx+6, dy+6, fill=col, outline=col)

        # Score number
        self.create_text(cx, cy-16, text=str(s),
                         fill=TEXT, font=("Helvetica", 36, "bold"))
        self.create_text(cx, cy+12, text="/ 100",
                         fill=MUTED, font=("Helvetica", 11))
        lbl_col = _clr(s) if s > 0 else MUTED
        self.create_text(cx, cy+34, text=_lbl(s) if s > 0 else "—",
                         fill=lbl_col, font=("Helvetica", 11, "bold"))

    def animate_to(self, target):
        if self._aid:
            try: self.after_cancel(self._aid)
            except: pass
        self._target  = target
        self._current = 0
        self._tick()

    def _tick(self):
        self._current = min(self._current + 2, self._target)
        self._draw(self._current)
        if self._current < self._target:
            self._aid = self.after(14, self._tick)


# ── Glass card factory ────────────────────────────────────────────────────────
def _glass_card(parent, glow_color=GLOW, pad=1, **kw):
    outer = ctk.CTkFrame(parent, fg_color=glow_color, corner_radius=16, **kw)
    inner = ctk.CTkFrame(outer,  fg_color=GLASS,      corner_radius=15)
    inner.pack(fill="both", expand=True, padx=pad, pady=pad)
    return outer, inner


# ── Main App ──────────────────────────────────────────────────────────────────
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Resume Analyser Pro")
        self.geometry("980x860")
        self.minsize(720, 600)
        self.configure(fg_color=BG)

        # State
        self._resume_path = ""
        self._jd_path     = ""
        self._jd_expanded = False
        self._bar_refs: list = []
        self._gauges:   list = []

        # Gradient background (placed first → stays behind)
        self._grad = _GradientCanvas(self, bg=BG)
        self._grad.place(x=0, y=0, relwidth=1, relheight=1)

        # Root scrollable container on top of gradient
        self._root_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._root_frame.place(x=0, y=0, relwidth=1, relheight=1)

        self._build_header()
        self._build_upload_section()
        self._build_jd_section()
        self._build_analyse_row()

        self._scroll = ctk.CTkScrollableFrame(
            self._root_frame, fg_color="transparent",
            scrollbar_button_color=GLOW,
            scrollbar_button_hover_color=GLOW_BRIGHT,
        )
        self._scroll.pack(fill="both", expand=True, padx=20, pady=(0, 16))

    # ── Header ────────────────────────────────────────────────────────────────
    def _build_header(self):
        hdr = ctk.CTkFrame(self._root_frame, fg_color="transparent", height=64)
        hdr.pack(fill="x", padx=24, pady=(18, 0))
        hdr.pack_propagate(False)

        # Logo/title pill
        pill = ctk.CTkFrame(hdr, fg_color=GLASS, corner_radius=12,
                            border_width=1, border_color=GLOW)
        pill.pack(side="left")
        ctk.CTkLabel(pill,
                     text="  ◈  Resume Analyser Pro  ",
                     font=ctk.CTkFont("Helvetica", 17, "bold"),
                     text_color=TEXT).pack(side="left", padx=4, pady=10)

        # Tag pills on the right
        for tag, col in [("ATS", BLUE), ("JD Match", TEAL), ("Local & Private", GREEN)]:
            t = ctk.CTkFrame(hdr, fg_color=GLASS, corner_radius=20,
                             border_width=1, border_color=col)
            t.pack(side="right", padx=(0, 8))
            ctk.CTkLabel(t, text=f"  {tag}  ",
                         font=ctk.CTkFont("Helvetica", 10, "bold"),
                         text_color=col).pack(pady=6, padx=2)

    # ── Resume Upload ─────────────────────────────────────────────────────────
    def _build_upload_section(self):
        outer, card = _glass_card(self._root_frame, glow_color=GLOW)
        outer.pack(fill="x", padx=24, pady=(14, 0))

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="x", padx=28, pady=22)

        # Title
        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x")
        ctk.CTkLabel(row, text="Upload Resume",
                     font=ctk.CTkFont("Helvetica", 15, "bold"),
                     text_color=TEXT).pack(side="left")
        ctk.CTkLabel(row, text="  PDF or TXT",
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color=MUTED).pack(side="left", pady=(3, 0))

        # File indicator
        self._resume_lbl = ctk.CTkLabel(
            body, text="No file selected",
            font=ctk.CTkFont("Helvetica", 11),
            text_color=MUTED, anchor="w")
        self._resume_lbl.pack(fill="x", pady=(8, 0))

        # Browse button
        ctk.CTkButton(
            body, text="Browse File",
            command=self._pick_resume,
            width=140, height=38, corner_radius=10,
            fg_color=SEC_BTN, hover_color=GLASS2,
            border_width=1, border_color=SEC_BORDER,
            text_color=TEXT, font=ctk.CTkFont("Helvetica", 12),
        ).pack(anchor="w", pady=(10, 0))

    # ── Optional JD Section ───────────────────────────────────────────────────
    def _build_jd_section(self):
        # Toggle button (always visible)
        self._jd_toggle_outer = ctk.CTkFrame(self._root_frame,
                                              fg_color="transparent")
        self._jd_toggle_outer.pack(fill="x", padx=24, pady=(10, 0))

        self._jd_toggle_btn = ctk.CTkButton(
            self._jd_toggle_outer,
            text="  +  Compare with Job Description  (Optional)",
            command=self._toggle_jd,
            height=40, corner_radius=10,
            fg_color=SEC_BTN, hover_color=GLASS2,
            border_width=1, border_color=GLOW_TEAL,
            text_color=TEAL, font=ctk.CTkFont("Helvetica", 12),
            anchor="w",
        )
        self._jd_toggle_btn.pack(fill="x")

        # Expandable JD panel (hidden by default)
        self._jd_outer, self._jd_card = _glass_card(
            self._root_frame, glow_color=GLOW_TEAL)
        # not packed until toggled

        body = ctk.CTkFrame(self._jd_card, fg_color="transparent")
        body.pack(fill="both", padx=28, pady=20)

        # Header row
        r = ctk.CTkFrame(body, fg_color="transparent")
        r.pack(fill="x")
        ctk.CTkLabel(r, text="Job Description",
                     font=ctk.CTkFont("Helvetica", 14, "bold"),
                     text_color=TEAL).pack(side="left")
        badge = ctk.CTkFrame(r, fg_color="#0d2520", corner_radius=8,
                             border_width=1, border_color=GLOW_TEAL)
        badge.pack(side="left", padx=8)
        ctk.CTkLabel(badge, text="  OPTIONAL  ",
                     font=ctk.CTkFont("Helvetica", 9, "bold"),
                     text_color=TEAL).pack(pady=3)

        ctk.CTkLabel(body,
                     text="Paste the JD below or upload a file — we'll calculate how well your resume fits this specific role.",
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color=SUBTEXT, wraplength=800, justify="left",
                     ).pack(anchor="w", pady=(6, 12))

        # File upload + status row
        file_row = ctk.CTkFrame(body, fg_color="transparent")
        file_row.pack(fill="x", pady=(0, 10))
        ctk.CTkButton(
            file_row, text="Browse JD File",
            command=self._pick_jd,
            width=140, height=36, corner_radius=10,
            fg_color=SEC_BTN, hover_color=GLASS2,
            border_width=1, border_color=GLOW_TEAL,
            text_color=TEAL, font=ctk.CTkFont("Helvetica", 12),
        ).pack(side="left")
        self._jd_file_lbl = ctk.CTkLabel(
            file_row, text="  or paste below",
            font=ctk.CTkFont("Helvetica", 11), text_color=MUTED)
        self._jd_file_lbl.pack(side="left")

        # Paste area
        self._jd_textbox = ctk.CTkTextbox(
            body, height=130, corner_radius=10,
            fg_color=GLASS2, border_width=1, border_color=GLOW_TEAL,
            text_color=TEXT, font=ctk.CTkFont("Helvetica", 11),
            scrollbar_button_color=GLOW_TEAL,
        )
        self._jd_textbox.insert("1.0", "Paste the job description here…")
        self._jd_textbox.bind("<FocusIn>",  self._jd_clear_placeholder)
        self._jd_textbox.bind("<FocusOut>", self._jd_restore_placeholder)
        self._jd_textbox.pack(fill="x")

    def _toggle_jd(self):
        self._jd_expanded = not self._jd_expanded
        if self._jd_expanded:
            self._jd_outer.pack(fill="x", padx=24, pady=(8, 0))
            self._jd_toggle_btn.configure(
                text="  −  Job Description (Optional) — click to collapse")
        else:
            self._jd_outer.pack_forget()
            self._jd_toggle_btn.configure(
                text="  +  Compare with Job Description  (Optional)")

    def _jd_clear_placeholder(self, _=None):
        if self._jd_textbox.get("1.0", "end-1c") == "Paste the job description here…":
            self._jd_textbox.delete("1.0", "end")

    def _jd_restore_placeholder(self, _=None):
        if not self._jd_textbox.get("1.0", "end-1c").strip():
            self._jd_textbox.insert("1.0", "Paste the job description here…")

    # ── Analyse button row ────────────────────────────────────────────────────
    def _build_analyse_row(self):
        row = ctk.CTkFrame(self._root_frame, fg_color="transparent")
        row.pack(fill="x", padx=24, pady=(12, 0))

        self._analyse_btn = ctk.CTkButton(
            row, text="  Analyse Resume  →",
            command=self._run_analysis,
            height=46, corner_radius=12,
            fg_color=PRIMARY, hover_color=PRIMARY_HV,
            text_color="#ffffff",
            font=ctk.CTkFont("Helvetica", 14, "bold"),
            state="disabled",
        )
        self._analyse_btn.pack(fill="x")

        self._progress = ctk.CTkProgressBar(
            self._root_frame, mode="indeterminate",
            progress_color=PRIMARY, fg_color=GLASS2, height=3, corner_radius=0)

    # ── Results builder ───────────────────────────────────────────────────────
    def _build_results(self, category, ats_score, ats_bk,
                       ats_tips, jd_score, jd_bk, jd_tips):
        for w in self._scroll.winfo_children():
            w.destroy()
        self._bar_refs = []
        self._gauges   = []

        # ── Score gauges row ──
        gauges_row = ctk.CTkFrame(self._scroll, fg_color="transparent")
        gauges_row.pack(fill="x", pady=(8, 10))
        gauges_row.columnconfigure(0, weight=1)

        if jd_score is not None:
            gauges_row.columnconfigure(1, weight=1)
            gauges_row.columnconfigure(2, weight=2)
        else:
            gauges_row.columnconfigure(1, weight=2)

        # ATS gauge
        g_out, g_in = _glass_card(gauges_row, glow_color=GLOW)
        g_out.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        ctk.CTkLabel(g_in, text="ATS SCORE",
                     font=ctk.CTkFont("Helvetica", 9, "bold"),
                     text_color=MUTED).pack(pady=(14, 2))
        g = ScoreGauge(g_in)
        g.pack(padx=16, pady=(2, 14))
        self._gauges.append((g, ats_score))

        # JD gauge (optional)
        if jd_score is not None:
            jd_out, jd_in = _glass_card(gauges_row, glow_color=GLOW_TEAL)
            jd_out.grid(row=0, column=1, sticky="nsew", padx=(6, 6))
            ctk.CTkLabel(jd_in, text="JD MATCH",
                         font=ctk.CTkFont("Helvetica", 9, "bold"),
                         text_color=TEAL).pack(pady=(14, 2))
            jg = ScoreGauge(jd_in)
            jg.pack(padx=16, pady=(2, 14))
            self._gauges.append((jg, jd_score))
            cat_col = 2
        else:
            cat_col = 1

        # Category card
        c_out, c_in = _glass_card(gauges_row, glow_color=GLOW)
        c_out.grid(row=0, column=cat_col, sticky="nsew", padx=(6, 0))
        ctk.CTkLabel(c_in, text="DETECTED CATEGORY",
                     font=ctk.CTkFont("Helvetica", 9, "bold"),
                     text_color=MUTED).pack(anchor="w", padx=22, pady=(16, 4))
        ctk.CTkLabel(c_in, text=category,
                     font=ctk.CTkFont("Helvetica", 22, "bold"),
                     text_color=BLUE, wraplength=260).pack(anchor="w", padx=22)

        # Keyword chips
        kw_found   = ats_bk.get("Keyword Match", {}).get("found", [])
        kw_missing = ats_bk.get("Keyword Match", {}).get("missing", [])
        ctk.CTkFrame(c_in, fg_color=GLOW, height=1).pack(fill="x", padx=22, pady=10)
        if kw_found:
            ctk.CTkLabel(c_in, text="  ".join(f"✓ {k}" for k in kw_found[:6]),
                         font=ctk.CTkFont("Helvetica", 10),
                         text_color=GREEN, wraplength=260, justify="left",
                         ).pack(anchor="w", padx=22)
        if kw_missing:
            ctk.CTkLabel(c_in, text="  ".join(f"✗ {k}" for k in kw_missing[:5]),
                         font=ctk.CTkFont("Helvetica", 10),
                         text_color=RED, wraplength=260, justify="left",
                         ).pack(anchor="w", padx=22, pady=(4, 16))

        # ── ATS Breakdown ──
        self._score_card("ATS SCORE BREAKDOWN", ats_bk, GLOW)

        # ── JD Breakdown ──
        if jd_bk:
            self._score_card("JD MATCH BREAKDOWN", jd_bk, GLOW_TEAL)

        # ── Improvements ──
        all_tips = ats_tips.copy()
        if jd_tips:
            all_tips += [None] + jd_tips   # None = visual separator
        self._improvements_card(all_tips, jd_present=jd_score is not None)

        # Animate gauges after a short delay so the window has rendered
        self.after(80, self._animate_all)

    def _score_card(self, title, breakdown, glow_col):
        out, card = _glass_card(self._scroll, glow_color=glow_col)
        out.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(card, text=title,
                     font=ctk.CTkFont("Helvetica", 9, "bold"),
                     text_color=MUTED).pack(anchor="w", padx=24, pady=(14, 6))
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=24, pady=(0, 16))
        inner.columnconfigure(1, weight=1)
        for i, (name, data) in enumerate(breakdown.items()):
            s, m = data["score"], data["max"]
            self._bar_row(inner, i, name, s, m)

    def _bar_row(self, parent, row, name, score, mx):
        pct = score / mx
        ctk.CTkLabel(parent, text=name, anchor="w", width=170,
                     font=ctk.CTkFont("Helvetica", 11), text_color=TEXT,
                     ).grid(row=row, column=0, sticky="w", pady=5)

        bar = ctk.CTkProgressBar(parent, height=8, corner_radius=4,
                                  fg_color=GLASS2,
                                  progress_color=_clr(int(pct * 100)))
        bar.set(0)
        bar.grid(row=row, column=1, sticky="ew", padx=10, pady=5)

        ctk.CTkLabel(parent, text=f"{score}/{mx}", anchor="e", width=55,
                     font=ctk.CTkFont("Helvetica", 11, "bold"),
                     text_color=_clr(int(pct * 100)),
                     ).grid(row=row, column=2, sticky="e", pady=5)

        self._bar_refs.append((bar, pct))

    def _improvements_card(self, tips, jd_present):
        out, card = _glass_card(self._scroll, glow_color=GLOW)
        out.pack(fill="x", pady=(0, 16))
        ctk.CTkLabel(card, text="IMPROVEMENTS NEEDED",
                     font=ctk.CTkFont("Helvetica", 9, "bold"),
                     text_color=MUTED).pack(anchor="w", padx=24, pady=(14, 8))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=24, pady=(0, 18))

        ats_done = False
        for tip in tips:
            if tip is None:
                # Separator before JD tips
                ctk.CTkFrame(inner, fg_color=GLOW_TEAL, height=1).pack(fill="x", pady=8)
                ctk.CTkLabel(inner, text="JD-SPECIFIC IMPROVEMENTS",
                             font=ctk.CTkFont("Helvetica", 9, "bold"),
                             text_color=TEAL).pack(anchor="w", pady=(0, 4))
                continue

            kind, msg = tip
            col, dot  = BADGE.get(kind, (MUTED, "●"))
            row = ctk.CTkFrame(inner, fg_color=GLASS2, corner_radius=10)
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(row, text=dot, text_color=col,
                         font=ctk.CTkFont("Helvetica", 11),
                         width=24).pack(side="left", padx=(12, 4), pady=11)
            ctk.CTkLabel(row, text=msg, text_color=TEXT,
                         font=ctk.CTkFont("Helvetica", 12),
                         wraplength=760, justify="left",
                         ).pack(side="left", padx=(0, 14), pady=11,
                                fill="x", expand=True)

    # ── Animations ────────────────────────────────────────────────────────────
    def _animate_all(self):
        for g, target in self._gauges:
            g.animate_to(target)
        self._animate_bars()

    def _animate_bars(self, step=0.0):
        step = min(step + 0.05, 1.0)
        for bar, target in self._bar_refs:
            try: bar.set(target * step)
            except: pass
        if step < 1.0:
            self.after(18, self._animate_bars, step)

    # ── File pickers ──────────────────────────────────────────────────────────
    def _pick_resume(self):
        p = filedialog.askopenfilename(
            title="Select Resume",
            filetypes=[("Resume", "*.pdf *.txt"), ("PDF", "*.pdf"), ("Text", "*.txt")])
        if not p: return
        self._resume_path = p
        self._resume_lbl.configure(
            text=f"  ✓  {os.path.basename(p)}", text_color=GREEN)
        self._analyse_btn.configure(state="normal")

    def _pick_jd(self):
        p = filedialog.askopenfilename(
            title="Select Job Description",
            filetypes=[("Text/PDF", "*.pdf *.txt"), ("PDF", "*.pdf"), ("Text", "*.txt")])
        if not p: return
        self._jd_path = p
        self._jd_file_lbl.configure(
            text=f"  ✓  {os.path.basename(p)}", text_color=TEAL)
        self._jd_textbox.delete("1.0", "end")

    # ── Analysis ──────────────────────────────────────────────────────────────
    def _run_analysis(self):
        if not self._resume_path: return
        if not os.path.exists(MODEL_PATH):
            self._show_error("Models not found. Run: python src/train_classifier.py")
            return
        self._analyse_btn.configure(state="disabled", text="  Analysing…")
        self._progress.pack(fill="x", padx=24, pady=(6, 0))
        self._progress.start()
        threading.Thread(target=self._worker, daemon=True).start()

    def _get_jd_text(self):
        if self._jd_path:
            return _read_file(self._jd_path)
        raw = self._jd_textbox.get("1.0", "end-1c").strip()
        placeholder = "Paste the job description here…"
        return "" if (not raw or raw == placeholder) else raw

    def _worker(self):
        try:
            resume = _read_file(self._resume_path)
            if not resume.strip():
                self.after(0, lambda: self._show_error("Could not extract text. Check the file."))
                return

            clf      = joblib.load(MODEL_PATH)
            vec      = joblib.load(VECTORIZER_PATH)
            category = clf.predict(vec.transform([resume]))[0]

            ats_score, ats_bk = calculate_ats_score(resume, category)
            ats_tips           = generate_improvements(resume, category, ats_bk)

            jd_text  = self._get_jd_text() if self._jd_expanded else ""
            jd_score, jd_bk, jd_tips = None, None, None
            if jd_text:
                jd_score, jd_bk = calculate_jd_match_score(resume, jd_text)
                jd_tips          = generate_jd_improvements(resume, jd_text, jd_bk)

            self.after(0, lambda: self._on_result(
                category, ats_score, ats_bk, ats_tips,
                jd_score, jd_bk, jd_tips))
        except Exception as e:
            self.after(0, lambda: self._show_error(str(e)))

    def _on_result(self, category, ats_score, ats_bk, ats_tips,
                   jd_score, jd_bk, jd_tips):
        self._progress.stop()
        self._progress.pack_forget()
        self._analyse_btn.configure(state="normal", text="  Analyse Resume  →")
        self._build_results(category, ats_score, ats_bk, ats_tips,
                            jd_score, jd_bk, jd_tips)

    def _show_error(self, msg):
        self._progress.stop()
        self._progress.pack_forget()
        self._analyse_btn.configure(state="normal", text="  Analyse Resume  →")
        for w in self._scroll.winfo_children():
            w.destroy()
        out, card = _glass_card(self._scroll, glow_color=RED)
        out.pack(fill="x", pady=20)
        ctk.CTkLabel(card, text=f"⚠  {msg}",
                     font=ctk.CTkFont("Helvetica", 13), text_color=RED,
                     ).pack(pady=20, padx=20)


if __name__ == "__main__":
    App().mainloop()
