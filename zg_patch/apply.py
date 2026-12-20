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
import blur
import themes
import network_music


def main():
    print("=== ZetraGram v4 Patch Start ===")

    print("[1/9] Applying icons...")
    icons.apply()

    print("[2/9] Applying fonts...")
    fonts.apply()

    print("[3/9] Applying branding...")
    branding.apply()

    print("[4/9] Applying badges & admin logic...")
    badges.apply()

    print("[5/9] Applying Finegram profile UI & auto-banner logic...")
    profile.apply()

    print("[6/9] Applying chats UI patch (DialogCell + settings)...")
    chats.apply()

    print("[7/9] Applying blur, liquid glass & animations...")
    blur.apply()

    print("[8/9] Applying themes, wallpaper generator & custom badges...")
    themes.apply()

    print("[9/9] Applying network DPI bypass & music hub...")
    network_music.apply()

    print("=== ZetraGram v4 Patch Done Successfully ===")


if __name__ == "__main__":
    main()
