import re
from dataclasses import dataclass
from PIL import Image, ImageDraw

@dataclass
class UIConfig:
    # --- ABSOLUTE STITCH TOKENS (V4.0 — No Absolute Black) ---
    color_bg = "#1f1f22"            # Main Surface (Grey Base)
    color_sidebar = "#19191b"       # Secondary Module (Sidebar)
    color_panel = "#19191b"         # Container Panels
    color_surface_highest = "#2b2c2f" # Floating highlights
    color_terminal = "#0b0b0d"      # Recessed Fields (Darkest Grey)
    color_surface_low = "#131315"   # Layering middle
    color_surface_bright = "#1f1f22" # Row backgrounds (Sync with BG)
    color_surface_variant = "#131315" # Secondary backgrounds
    
    # ACCENTS & EXTENDED PALETTE
    color_primary = "#c0c1ff"       # Lavender
    color_primary_dim = "#b0b2ff"   # Lavender Dim
    color_primary_deep = "#2f2ebe"  # Lavender Container (for gradients)
    color_tertiary = "#c180ff"      # Warning / Icon Purple
    color_secondary = "#48484b"     # Outline / Separators
    color_error = "#ee7d77"         # Violation Red
    
    color_text = "#e7e5e8"          # Main Text
    color_text_dim = "#acaaae"      # Metadata / Dim info
    
    # FONTS
    font_header = ("Manrope", 15, "bold")
    font_subheader = ("Manrope", 12, "bold")
    font_body = ("Inter", 11, "bold")
    font_label = ("Inter", 11)
    font_id = ("Inter", 9)
    font_mono = ("JetBrains Mono", 10)
    
    # DENSITY & RADII
    card_height = 45
    corner_card = 15
    corner_btn = 12
    
    window_title = "SikHelper — Midnight Architect V3.0"
    window_size = "1280x880"
    preview_debounce_ms = 0

    def create_gradient_asset(self, width, height, color1_hex, color2_hex):
        """Generates a PIL Image with a 135-degree linear gradient."""
        c1 = tuple(int(color1_hex.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        c2 = tuple(int(color2_hex.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        
        img = Image.new('RGB', (width, height), c1)
        draw = ImageDraw.Draw(img)
        
        for i in range(width + height):
            ratio = i / (width + height)
            r = int(c1[0] * (1 - ratio) + c2[0] * ratio)
            g = int(c1[1] * (1 - ratio) + c2[1] * ratio)
            b = int(c1[2] * (1 - ratio) + c2[2] * ratio)
            draw.line([(i, 0), (0, i)], fill=(r, g, b))
        return img

APP_CONFIG = UIConfig()

# THEME PRESETS
THEMES = {
    "MIDNIGHT": {
        "bg": "#1f1f22", "panel": "#19191b", "primary": "#c0c1ff", "accent": "#b0b2ff"
    },
    "DEEP CHARCOAL": {
        "bg": "#0a0a0b", "panel": "#141416", "primary": "#818cf8", "accent": "#6366f1"
    },
    "TERMINAL GREEN": {
        "bg": "#020502", "panel": "#0a120a", "primary": "#4ade80", "accent": "#22c55e"
    }
}

# REGEX & LOGIC
NICKNAME_BLOCK_PATTERN = re.compile(r'2\.(.*?)(?:\s+3\.|\s*$)', re.DOTALL)
NICK_STRIP_CHARS = "`*,[]_ "

REASON_DICT = {
    "кос": "КОС (Убийство без причины)",
    "ам": "актив меж",
    "пм": "пассив меж",
    "меж": "межвидовый союз",
    "ос": "оск",
    "м": "мат",
    "ур": "упоминание родни",
    "18": "18+ контент",
}

PERMA_MARKERS = ["p", "перма", "0", "perm"]
PERMA_HEADER = "Бан Перманентно"
TEMP_HEADER = "Бан"
DAY_FORMS = ["день", "дня", "дней"]
