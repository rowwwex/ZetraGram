import os
import sys

# Добавляем текущую директорию в путь для импорта модулей
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import icons
import fonts
import branding
import badges
import profile

def main():
    print("=== ZetraGram v4 Patch Start ===")
    
    print("[1/5] Applying icons...")
    icons.apply()
    
    print("[2/5] Applying fonts...")
    fonts.apply()
    
    print("[3/5] Applying branding...")
    branding.apply()
    
    print("[4/5] Applying badges & admin logic...")
    badges.apply()
    
    print("[5/5] Applying Finegram profile UI & auto-banner logic...")
    profile.apply()
    
    print("=== ZetraGram v4 Patch Done Successfully ===")

if __name__ == "__main__":
    main()
