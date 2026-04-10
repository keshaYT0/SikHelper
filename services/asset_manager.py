from pathlib import Path
import customtkinter as ctk
from PIL import Image
from config import APP_CONFIG

ASSETS_DIR = Path(__file__).parent.parent / "assets" / "icons"

class AssetManager:
    @staticmethod
    def get_icon(name: str, size: tuple = (20, 20), color_hex: str = None) -> ctk.CTkImage:
        """Load icon, apply flexible naming and dynamic tinting."""
        if not color_hex:
            color_hex = APP_CONFIG.color_primary
        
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
                
                # Ensure color_hex is a string and remove '#'
                color_clean = color_hex.lstrip('#')
                r = int(color_clean[0:2], 16)
                g = int(color_clean[2:4], 16)
                b = int(color_clean[4:6], 16)
                
                data = img.getdata()
                new_data = [(r, g, b, item[3]) for item in data]
                img.putdata(new_data)
                
                return ctk.CTkImage(light_image=img, dark_image=img, size=size)
            except Exception as e:
                print(f"Icon Error: {e}")
        
        # Return a transparent image if icon not found or loading fails
        return ctk.CTkImage(light_image=Image.new("RGBA", size, (0, 0, 0, 0)), size=size)
