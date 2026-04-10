"""
SikHelper — Entry Point

Run this script to start the Discord Moderator tool.
This version includes an automated icon downloader to fetch high-quality 
Material Design assets from GitHub on first run.
"""

import os
import requests
from pathlib import Path
from ui import SikHelperApp

def ensure_icons_available():
    """Download professional PNG icons from GitHub if missing."""
    assets_dir = Path(__file__).parent / "assets" / "icons"
    os.makedirs(assets_dir, exist_ok=True)
    
    # Official material-icons-png mirror pattern
    # Pattern: https://raw.githubusercontent.com/material-icons/material-icons-png/master/png/white/{name}/baseline-2x.png
    base_url = "https://raw.githubusercontent.com/material-icons/material-icons-png/master/png/white/{name}/baseline-2x.png"
    
    icon_mapping = {
        "search": ("search", "🔍"),
        "activity": ("timeline", "📊"),
        "database": ("storage", "🗄️"),
        "analytics": ("assessment", "📈"),
        "settings": ("settings", "⚙️"),
        "layout-dashboard": ("dashboard", "📋"), 
        "list": ("description", "📝"),    
        "shield": ("security", "🛡️")
    }
    
    print("Checking UI assets...")
    for internal_name, (md_name, emoji) in icon_mapping.items():
        target_path = assets_dir / f"ic_{internal_name}.png"
        if not target_path.exists():
            print(f"  Attempting asset fetch: {internal_name}... ", end="")
            url = base_url.format(name=md_name)
            try:
                response = requests.get(url, timeout=2) # Strict 2s timeout
                if response.status_code == 200:
                    with open(target_path, "wb") as f:
                        f.write(response.content)
                    print(f"[OK]")
                else:
                    print(f"[404] Using fallback '{emoji}'")
            except Exception:
                print(f"[TIMEOUT] Using fallback '{emoji}'")
    print("Asset check complete.\n")

def main():
    # Wrap entire initialization in safety block
    try:
        ensure_icons_available()
    except Exception as e:
        print(f"Warning: Icon downloader encountered an error (skipping): {e}")
    
    try:
        app = SikHelperApp()
        app.mainloop()
    except Exception as e:
        print(f"A critical error occurred while running the application: {e}")

if __name__ == "__main__":
    main()
