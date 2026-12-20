# zg_patch/apply.py
import os
import sys

# Добавляем текущую директорию в путь для импорта модулей
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import icons
import fonts
import branding
import badges
import profile
import chats


def main():
    print("=== ZetraGram v4 Patch Start ===")

    print("[1/6] Applying icons...")
    icons.apply()

    print("[2/6] Applying fonts...")
    fonts.apply()

    print("[3/6] Applying branding...")
    branding.apply()

    print("[4/6] Applying badges & admin logic...")
    badges.apply()

    print("[5/6] Applying Finegram profile UI & auto-banner logic...")
    profile.apply()

    print("[6/6] Applying chats UI patch (DialogCell + settings)...")
    chats.apply()

    print("=== ZetraGram v4 Patch Done Successfully ===")


if __name__ == "__main__":
    main()
