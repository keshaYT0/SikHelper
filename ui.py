import customtkinter as ctk
from PIL import Image, ImageOps, ImageColor
import os
from pathlib import Path
from typing import List, Callable, Dict

from config import APP_CONFIG, REASON_DICT, PERMA_MARKERS, THEMES
from logic import ParserLogic, LinguisticLogic, ClipboardManager, LogManager, LogEntry

# --- ASSET LOADING ---
ASSETS_DIR = Path(__file__).parent / "assets" / "icons"
ICON_FALLBACKS = {
    "search": "🔍", "activity": "📊", "database": "🗄️", "analytics": "📈",
    "settings": "⚙️", "layout_dashboard": "📋", "list": "📜", "shield": "🛡️",
    "description": "📝", "user": "👤", "download": "📲", "bell": "🔔", "monitor": "🖥️"
}

def get_asset_icon(name: str, size: tuple = (20, 20), color_hex: str = None) -> ctk.CTkImage:
    """Load icon, apply flexible naming and dynamic tinting."""
    if not color_hex: color_hex = APP_CONFIG.color_primary # Default to Lavender
    
    # Try both underscore and hyphen
    variants = [name, name.replace("-", "_"), name.replace("_", "-")]
    path = None
    for v in variants:
        p = ASSETS_DIR / f"ic_{v}.png"
        if p.exists():
            path = p
            break
            
    if path:
        try:
            img = Image.open(path).convert("RGBA")
            # Create a colored version (Tinting logic)
            r, g, b = tuple(int(color_hex.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
            data = img.getdata()
            new_data = [(r, g, b, item[3]) for item in data]
            img.putdata(new_data)
            
            return ctk.CTkImage(light_image=img, dark_image=img, size=size)
        except Exception as e: 
            print(f"Icon Error: {e}")
    return None

# --- COMPONENTS ---

class NicknameRow(ctk.CTkFrame):
    """(Section 3.3) Identity Stack Layout (As seen in Reference)."""
    def __init__(self, master, nickname: str, on_change: Callable, on_search: Callable, 
                 initial_dur: str = "", initial_reason: str = ""):
        # Step up the contrast relative to the base canvas
        super().__init__(master, fg_color=APP_CONFIG.color_surface_bright, corner_radius=12, height=65)
        self.pack_propagate(False)
        self.nickname_value = nickname

        # 1. 3px Vertical Accent Stripe
        stripe_color = APP_CONFIG.color_primary
        if initial_dur.lower() in PERMA_MARKERS: stripe_color = APP_CONFIG.color_error
        elif not initial_dur: stripe_color = APP_CONFIG.color_tertiary
        
        self.stripe = ctk.CTkFrame(self, width=3, corner_radius=0, fg_color=stripe_color)
        self.stripe.pack(side="left", fill="y")

        # 3. Structural Grid Alignment (As seen in Reference)
        self.ident = ctk.CTkFrame(self, fg_color="transparent", width=180)
        self.ident.pack_propagate(False)
        self.ident.pack(side="left", padx=10, fill="y")

        ctk.CTkLabel(self.ident, text=nickname, font=("Manrope", 13, "bold"), text_color=APP_CONFIG.color_text, anchor="w").pack(anchor="w", pady=(8, 0))
        uid = f"UID: #{hash(nickname) % 99999:05d}"
        ctk.CTkLabel(self.ident, text=uid, font=("Inter", 10), text_color=APP_CONFIG.color_text_dim, anchor="w").pack(anchor="w")

        # 4. Horizontal Input Alignment (High Velocity)
        self.entry_dur = ctk.CTkEntry(
            self, width=65, height=36, font=("Inter", 11, "bold"), 
            text_color=APP_CONFIG.color_text, fg_color=APP_CONFIG.color_terminal, border_width=0, corner_radius=8, placeholder_text="Dur"
        )
        self.entry_dur.insert(0, initial_dur)
        self.entry_dur.pack(side="left", padx=5)
        self.entry_dur.bind("<KeyRelease>", lambda e: on_change())

        self.entry_reason = ctk.CTkEntry(
            self, width=500, height=36, font=("Inter", 11), 
            text_color=APP_CONFIG.color_text, fg_color=APP_CONFIG.color_terminal, border_width=0, corner_radius=8, placeholder_text="Enter Reason..."
        )
        self.entry_reason.insert(0, initial_reason)
        self.entry_reason.pack(side="left", padx=15)
        self.entry_reason.bind("<KeyRelease>", lambda e: on_change())

        # 5. Search Icon
        img = get_asset_icon("search", (18, 18))
        self.btn_search = ctk.CTkButton(
            self, text="" if img else "🔍", image=img, width=34, height=34, 
            fg_color="transparent", hover_color="#313244", 
            corner_radius=8, command=lambda: on_search(nickname)
        )
        self.btn_search.pack(side="right", padx=10)

    def get_data(self):
        return {
            'nick': self.nickname_value,
            'dur': self.entry_dur.get().strip(),
            'reason': self.entry_reason.get().strip()
        }

class DashboardFrame(ctk.CTkFrame):
    """(Section 3) High-Fidelity Operational Workspace."""
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.rows: List[NicknameRow] = []
        self._build_dashboard()
        
    def _build_dashboard(self):
        self.grid_columnconfigure(0, weight=0) # Registry (30%)
        self.grid_columnconfigure(1, weight=1) # Workspace (70%)
        self.grid_rowconfigure(0, weight=1)

        # --- PANEL A: NICKNAME REGISTRY ---
        reg_col = ctk.CTkFrame(self, width=820, fg_color=APP_CONFIG.color_panel, corner_radius=15)
        reg_col.grid(row=0, column=0, sticky="nsew", padx=(20, 10), pady=20)
        reg_col.grid_propagate(False)
        
        header = ctk.CTkFrame(reg_col, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=15)
        ctk.CTkLabel(header, text="Nickname Registry", font=("Manrope", 14, "bold"), text_color=APP_CONFIG.color_text).pack(side="left")
        
        self.badge = ctk.CTkFrame(header, height=22, corner_radius=11, fg_color=APP_CONFIG.color_surface_highest)
        self.badge.pack(side="left", padx=15)
        self.badge.pack_propagate(False)
        self.cnt_lbl = ctk.CTkLabel(self.badge, text="0 ACTIVE", font=("Manrope", 10, "bold"), text_color=APP_CONFIG.color_primary)
        self.cnt_lbl.pack(padx=10)

        # 1.3 SCROLLABLE NICKNAME AREA
        self.scroll = ctk.CTkScrollableFrame(reg_col, fg_color="transparent", scrollbar_button_color="#2a2a2d")
        self.scroll.pack(fill="both", expand=True, padx=5)

        # 1.5 GLOBAL CONTROLS (Unified at the bottom of Registry)
        self.g_box = ctk.CTkFrame(reg_col, fg_color="transparent", height=45)
        self.g_box.pack(side="bottom", fill="x", padx=15, pady=15)
        
        self.g_dur = ctk.CTkEntry(self.g_box, width=60, height=34, font=("Inter", 10, "bold"), fg_color=APP_CONFIG.color_terminal, border_width=0, corner_radius=8, placeholder_text="Dur", text_color=APP_CONFIG.color_text)
        self.g_dur.pack(side="left", padx=5)
        self.g_dur.bind("<KeyRelease>", self.update_preview)

        self.g_reason = ctk.CTkEntry(self.g_box, width=500, height=34, font=("Inter", 11), fg_color=APP_CONFIG.color_terminal, border_width=0, corner_radius=8, placeholder_text="Global Reason Override...", text_color=APP_CONFIG.color_text)
        self.g_reason.pack(side="left", padx=10)
        self.g_reason.bind("<KeyRelease>", self.update_preview)

        # --- PANEL B: WORKSPACE ---
        work_col = ctk.CTkFrame(self, fg_color=APP_CONFIG.color_panel, corner_radius=15)
        work_col.grid(row=0, column=1, sticky="nsew", padx=15, pady=10)
        work_col.grid_columnconfigure(0, weight=1)
        work_col.grid_rowconfigure((1, 4), weight=1)

        # 1. REPORT PAYLOAD
        p_card = ctk.CTkFrame(work_col, fg_color=APP_CONFIG.color_panel, corner_radius=12)
        p_card.grid(row=1, column=0, sticky="nsew", pady=10)
        
        p_head = ctk.CTkFrame(p_card, fg_color="transparent")
        p_head.pack(fill="x", padx=15, pady=15)
        ctk.CTkLabel(p_head, text="REPORT PAYLOAD", font=("Manrope", 11, "bold"), text_color=APP_CONFIG.color_text_dim).pack(side="left")
        
        # Terminal Preview Icon (As per Mockup)
        icon_box = ctk.CTkFrame(p_head, width=28, height=18, fg_color="transparent", border_width=1.5, border_color=APP_CONFIG.color_text_dim, corner_radius=4)
        icon_box.pack_propagate(False)
        icon_box.pack(side="right")
        ctk.CTkLabel(icon_box, text=">_", font=("Inter", 9, "bold"), text_color=APP_CONFIG.color_text_dim).place(relx=0.5, rely=0.5, anchor="center")

        self.input = ctk.CTkTextbox(
            p_card, fg_color=APP_CONFIG.color_bg, text_color=APP_CONFIG.color_text, corner_radius=12, 
            font=("Manrope", 13), border_width=0, height=150
        )
        self.input.pack(fill="both", expand=False, padx=15, pady=(0, 15))
        self.input.bind("<KeyRelease>", self.on_input_changed)

        # 1.5 GLOBAL CONTROLS
        self.g_ctrl = ctk.CTkFrame(work_col, fg_color="transparent")
        self.g_ctrl.grid(row=2, column=0, sticky="ew", pady=5)
        
        ctk.CTkLabel(self.g_ctrl, text="GLOBAL OVERRIDES", font=("Manrope", 10, "bold"), text_color=APP_CONFIG.color_text_dim).pack(side="left", padx=15)
        
        self.g_dur = ctk.CTkEntry(self.g_ctrl, width=70, height=28, font=("Inter", 10, "bold"), fg_color=APP_CONFIG.color_bg, border_width=0, corner_radius=6, placeholder_text="Dur", text_color=APP_CONFIG.color_text)
        self.g_dur.pack(side="left", padx=5)
        self.g_dur.bind("<KeyRelease>", self.update_preview)

        self.g_reason = ctk.CTkEntry(self.g_ctrl, width=400, height=28, font=("Inter", 10), fg_color=APP_CONFIG.color_bg, border_width=0, corner_radius=6, placeholder_text="Global Reason Overrides...", text_color=APP_CONFIG.color_text)
        self.g_reason.pack(side="left", padx=5)
        self.g_reason.bind("<KeyRelease>", self.update_preview)

        # 2. SYSTEM CONSOLE
        c_card = ctk.CTkFrame(work_col, fg_color=APP_CONFIG.color_terminal, corner_radius=12, border_width=0)
        c_card.grid(row=4, column=0, sticky="nsew", pady=(20, 10))
        
        # Terminal Top Bar
        con_h = ctk.CTkFrame(c_card, height=40, fg_color=APP_CONFIG.color_sidebar, corner_radius=12)
        con_h.pack(fill="x")
        con_h.pack_propagate(False)
        
        # Modern Terminal Controls (Mockup Parity)
        dots_box = ctk.CTkFrame(con_h, fg_color="transparent")
        dots_box.pack(side="left", padx=15)
        for color in ["#ee7d77", "#f9e2af", "#a6e3a1"]: # Red, Yellow, Green
            ctk.CTkFrame(dots_box, width=10, height=10, corner_radius=5, fg_color=color).pack(side="left", padx=4)
        
        ctk.CTkLabel(con_h, text="SYSTEM_CONSOLE_V2.5.0", font=("Inter", 10, "bold"), text_color=APP_CONFIG.color_text_dim).pack(side="right", padx=15)

        self.term = ctk.CTkTextbox(
            c_card, fg_color="transparent", font=("Manrope", 13), 
            text_color=APP_CONFIG.color_primary, state="disabled"
        )
        self.term.pack(fill="both", expand=True, padx=15, pady=10)

        # 3. ACTION BAR (Action Ribbon + Gradient CTA)
        act_bar = ctk.CTkFrame(work_col, fg_color="transparent", height=60)
        act_bar.grid(row=5, column=0, sticky="ew", pady=(10, 15))
        act_bar.pack_propagate(False)

        # Centered Floating Ribbon
        pill = ctk.CTkFrame(act_bar, height=54, corner_radius=27, fg_color=APP_CONFIG.color_panel, border_width=0)
        pill.place(relx=0.4, rely=0.5, anchor="center")
        
        p_inner = ctk.CTkFrame(pill, fg_color="transparent")
        p_inner.pack(padx=20, pady=8)
        
        actions = [("REFRESH", "activity"), ("PURGE", "database"), ("SAVED", "shield")]
        for i, (t, ic) in enumerate(actions):
            img = get_asset_icon(ic, (16, 16))
            ctk.CTkButton(
                p_inner, text=f"  {t}", image=img, font=("Inter", 9, "bold"), 
                width=80, fg_color="transparent", text_color=APP_CONFIG.color_text_dim, 
                hover_color=APP_CONFIG.color_surface_highest
            ).pack(side="left")
            if i < 2: ctk.CTkFrame(p_inner, width=1, height=14, fg_color="#2a2a2d").pack(side="left", padx=5)

        # Gradient Copy Button
        self.btn_copy = ctk.CTkButton(
            act_bar, text="COPY SYSTEM REPORT", 
            width=280, height=54, corner_radius=12, 
            fg_color=APP_CONFIG.color_primary, text_color=APP_CONFIG.color_bg,
            hover_color=APP_CONFIG.color_primary_dim,
            font=("Manrope", 12, "bold"), 
            command=self.do_copy
        )
        self.btn_copy.pack(side="right", padx=40)
        
        # Hotkey Badge
        self.badge_key = ctk.CTkLabel(self.btn_copy, text="CMD+C", font=("Inter", 8, "bold"), text_color=APP_CONFIG.color_primary, fg_color="#131315", corner_radius=4)
        self.badge_key.place(relx=0.88, rely=0.5, anchor="center")

    def on_input_changed(self, e=None):
        raw = self.input.get("1.0", "end")
        nicks = ParserLogic.extract_nicknames(raw)
        for w in self.scroll.winfo_children(): w.destroy()
        self.rows.clear()
        for n in nicks:
            r = NicknameRow(self.scroll, n, self.update_preview, self.do_search)
            r.pack(fill="x", pady=5)
            self.rows.append(r)
        self.cnt_lbl.configure(text=f"{len(self.rows)} ACTIVE")
        self.update_preview()

    def update_preview(self, e=None):
        data = [r.get_data() for r in self.rows]
        g_d = self.g_dur.get().strip()
        g_r = self.g_reason.get().strip()
        v = LinguisticLogic.format_ladder_verdict(data, g_d, g_r)
        self.term.configure(state="normal")
        self.term.delete("1.0", "end")
        self.term.insert("1.0", f"[SYSTEM] Connection established...\n[LOG] Found {len(self.rows)} active entities.\n\n" + v)
        self.term.configure(state="disabled")

    def do_copy(self):
        v = self.term.get("1.0", "end").split("\n\n")[-1].strip()
        if ClipboardManager.copy(v): 
             # Pluck first meaningful dur/reason for log context
             d = self.g_dur.get().strip() or (self.rows[0].entry_dur.get() if self.rows else "")
             r = self.g_reason.get().strip() or (self.rows[0].entry_reason.get() if self.rows else "")
             LogManager.add_log([r.nickname_value for r in self.rows], d, r, v)

    def do_search(self, n): ClipboardManager.copy(n)

class LogsFrame(ctk.CTkFrame):
    """(Section 5) Premium Archive Screen."""
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self._build_logs()
        
    def _build_logs(self):
        h = ctk.CTkFrame(self, fg_color="transparent")
        h.pack(fill="x", padx=40, pady=(40, 10))
        ctk.CTkLabel(h, text="System Logs", font=("Manrope", 32, "bold"), text_color=APP_CONFIG.color_text).pack(side="left")
        ctk.CTkLabel(self, text="SikHelper V2.5 Monitoring Instance", font=("Inter", 12), text_color=APP_CONFIG.color_text_dim).pack(anchor="w", padx=45, pady=(0, 20))
        
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=30)
        
        self.f = ctk.CTkFrame(self, fg_color="transparent", height=40)
        self.f.pack(fill="x", side="bottom", padx=45, pady=20)
        self.info = ctk.CTkLabel(self.f, text="Showing 0 of 0 entries", font=("Inter", 11), text_color=APP_CONFIG.color_text_dim)
        self.info.pack(side="left")
        
        actions = ctk.CTkFrame(self.f, fg_color="transparent")
        actions.pack(side="right")
        for t in ["DOWNLOAD JSON", "VIEW ALL"]:
            ctk.CTkButton(actions, text=t, font=("Inter", 11, "bold"), text_color=APP_CONFIG.color_text_dim, fg_color="transparent", width=120, hover_color=APP_CONFIG.color_panel).pack(side="left")
            
        self.refresh()

    def refresh(self):
        logs = LogManager.get_logs()
        for w in self.scroll.winfo_children(): w.destroy()
        
        # Column Headers (Mockup Style)
        hdr = ctk.CTkFrame(self.scroll, fg_color="transparent", height=30)
        hdr.pack(fill="x", padx=25, pady=(0, 20))
        cols = [("DATE", 120), ("NICKNAME", 220), ("REASON", 350), ("DURATION", 120), ("ACTIONS", 100)]
        for t, wl in cols:
             ctk.CTkLabel(hdr, text=t, font=("Inter", 10, "bold"), text_color=APP_CONFIG.color_text_dim, width=wl, anchor="w").pack(side="left")

        for i, e in enumerate(logs):
            r = ctk.CTkFrame(self.scroll, fg_color="transparent", height=50)
            r.pack(fill="x", pady=2)
            
            ctk.CTkLabel(r, text=f"{e.timestamp}", font=("Inter", 11), text_color=APP_CONFIG.color_text_dim, width=120, anchor="w").pack(side="left", padx=25)
            
            # Nick with Dot
            n_box = ctk.CTkFrame(r, fg_color="transparent")
            n_box.pack(side="left", padx=0)
            ctk.CTkFrame(n_box, width=6, height=6, corner_radius=3, fg_color=APP_CONFIG.color_primary).pack(side="left", padx=(0, 10))
            ctk.CTkLabel(n_box, text=", ".join(e.nicknames[:1]) + ("..." if len(e.nicknames)>1 else ""), font=("Inter", 13, "bold"), text_color=APP_CONFIG.color_text, anchor="w").pack(side="left")
            
            # Pad nickname to 220 total width
            ctk.CTkFrame(r, width=220 - 150, fg_color="transparent").pack(side="left") # Fixed spacing
            
            ctk.CTkLabel(r, text=e.reason or "No Context", font=("Inter", 11), text_color=APP_CONFIG.color_text_dim, width=350, anchor="w").pack(side="left")
            
            # Duration Pill
            d_box = ctk.CTkFrame(r, fg_color=APP_CONFIG.color_terminal, corner_radius=12, height=24)
            d_box.pack(side="left", padx=0)
            ctk.CTkLabel(d_box, text=e.duration or "?", font=("Inter", 10, "bold"), text_color="#7171f5" if "?" in (e.duration or "") else APP_CONFIG.color_primary).pack(padx=12, pady=2)
            
            # Actions
            acts = ctk.CTkFrame(r, fg_color="transparent", width=120)
            acts.pack(side="right", padx=15)
            
            # Vector-Style Fallbacks
            ctk.CTkButton(acts, text="📄", width=34, height=34, fg_color="transparent", hover_color=APP_CONFIG.color_panel, command=lambda x=e.verdict: ClipboardManager.copy(x)).pack(side="left", padx=2)
            ctk.CTkButton(acts, text="🗑️", width=34, height=34, fg_color="transparent", hover_color=APP_CONFIG.color_panel, text_color=APP_CONFIG.color_error, command=lambda x=i: self.delete_log(x)).pack(side="left", padx=2)

        self.info.configure(text=f"Showing {len(logs)} of {len(logs)} entries")

    def delete_log(self, idx):
        LogManager.remove_log(idx)
        self.refresh()

class SettingsFrame(ctk.CTkFrame):
    """(Section 5) Multi-tonal Settings HUD."""
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self._build_settings()
        
    def _build_settings(self):
        c = ctk.CTkFrame(self, fg_color=APP_CONFIG.color_panel, corner_radius=20, border_width=1, border_color="#2a2a2d")
        c.pack(fill="x", padx=60, pady=60)
        
        ctk.CTkLabel(c, text="Interface Geometry", font=("Manrope", 18, "bold")).pack(anchor="w", padx=30, pady=(25, 10))
        sl = ctk.CTkSlider(c, from_=0, to=30, width=400, command=self.app.update_radius, button_color=APP_CONFIG.color_primary, progress_color=APP_CONFIG.color_primary)
        sl.set(APP_CONFIG.corner_card)
        sl.pack(anchor="w", padx=30, pady=(0, 40))

        ctk.CTkLabel(self, text="BUILD V3.0 — MIDNIGHT ARCHITECT", font=("JetBrains Mono", 10), text_color=APP_CONFIG.color_secondary).pack(side="bottom", pady=40)

class SikHelperApp(ctk.CTk):
    """(Section 1) High-Fidelity SPA Shell (Rail Navigation)."""
    def __init__(self):
        super().__init__()
        self.title("SikHelper")
        self.geometry(APP_CONFIG.window_size)
        self.configure(fg_color=APP_CONFIG.color_bg)
        self.frames = {}
        self.btns = {}
        self.icon_names = {} # Track original names for re-tinting
        self._build_shell()
        
    def update_radius(self, v):
        APP_CONFIG.corner_card = int(v)
        self.show_screen(self.curr_name)

    def _build_shell(self):
        self.grid_columnconfigure(0, weight=0) # Sidebar Rail
        self.grid_columnconfigure(1, weight=1) # Viewport
        self.grid_rowconfigure(0, weight=1)

        # 1. Sidebar Rail (80px)
        self.side = ctk.CTkFrame(self, width=80, corner_radius=0, fg_color=APP_CONFIG.color_sidebar)
        self.side.grid(row=0, column=0, sticky="nsew")
        self.side.grid_propagate(False)

        logo = ctk.CTkFrame(self.side, width=48, height=48, corner_radius=12, fg_color=APP_CONFIG.color_primary)
        logo.pack(pady=(32, 40))
        ctk.CTkLabel(logo, text="SH", font=("Manrope", 15, "bold"), text_color=APP_CONFIG.color_bg).place(relx=0.5, rely=0.5, anchor="center")

        # Navigation Stack
        for n, ic in [("Dashboard", "layout-dashboard"), ("Archive", "list"), ("Settings", "settings")]:
            img = get_asset_icon(ic, (22, 22))
            btn = ctk.CTkButton(
                self.side, text="", 
                image=img, width=54, height=54, 
                fg_color="transparent", corner_radius=12, 
                hover_color=APP_CONFIG.color_surface_highest,
                command=lambda x=n: self.show_screen(x)
            )
            btn.pack(pady=10)
            self.btns[n] = btn
            self.icon_names[n] = ic

        # 2. Viewport (Header + Content)
        self.vp = ctk.CTkFrame(self, fg_color="transparent")
        self.vp.grid(row=0, column=1, sticky="nsew")
        self.vp.grid_columnconfigure(0, weight=1)
        self.vp.grid_rowconfigure(1, weight=1)

        # Professional Header Bar
        h = ctk.CTkFrame(self.vp, height=70, fg_color="transparent")
        h.grid(row=0, column=0, sticky="ew", padx=30, pady=(25, 0))
        
        # Breadcrumbs
        bread = ctk.CTkFrame(h, fg_color="transparent")
        bread.pack(side="left")
        ctk.CTkLabel(bread, text="The Midnight Architect", font=("Manrope", 14, "bold"), text_color=APP_CONFIG.color_text).pack(side="left")
        ctk.CTkLabel(bread, text=" | ", font=("Inter", 14), text_color="#2a2a2d").pack(side="left")
        self.title_lbl = ctk.CTkLabel(bread, text="System Dashboard", font=("Inter", 12, "bold"), text_color=APP_CONFIG.color_text_dim)
        self.title_lbl.pack(side="left")
        
        # Utilities
        utils = ctk.CTkFrame(h, fg_color="transparent")
        utils.pack(side="right")
        for ic in ["search", "bell", "user"]:
            img = get_asset_icon(ic, (22, 22))
            ctk.CTkButton(
                utils, text=ICON_FALLBACKS.get(ic, "•") if not img else "", image=img,
                width=40, height=40, fg_color="transparent", hover_color=APP_CONFIG.color_surface_highest,
                corner_radius=10, font=("Inter", 16)
            ).pack(side="left", padx=4)

        # Content Container
        self.box = ctk.CTkFrame(self.vp, fg_color="transparent")
        self.box.grid(row=1, column=0, sticky="nsew")
        
        self.frames = {
            "Dashboard": DashboardFrame(self.box, self),
            "Archive": LogsFrame(self.box, self),
            "Settings": SettingsFrame(self.box, self)
        }
        self.show_screen("Dashboard")

    def show_screen(self, n):
        self.curr_name = n
        for f in self.frames.values(): f.pack_forget()
        self.title_lbl.configure(text=n)
        self.frames[n].pack(fill="both", expand=True)
        if hasattr(self.frames[n], "refresh"): self.frames[n].refresh()
        
        # Update Button Styles & Icons (Dynamic States)
        for k, b in self.btns.items():
            if k == n:
                # Active: Lavender Bg, Black Icon
                img = AssetManager.get_icon(self.icon_names[k], (22, 22), color_hex="#000000")
                b.configure(fg_color=APP_CONFIG.color_primary, image=img)
            else:
                # Inactive: Transparent Bg, Lavender Icon
                img = AssetManager.get_icon(self.icon_names[k], (22, 22), color_hex=APP_CONFIG.color_primary)
                b.configure(fg_color="transparent", image=img)
>>>>>>>

