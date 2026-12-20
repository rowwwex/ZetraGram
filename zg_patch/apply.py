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
import peek_online


def main():
    print("=== ZetraGram v5 Patch Start ===")

    print("[1/10] Applying icons...")
    icons.apply()

    print("[2/10] Applying fonts...")
    fonts.apply()

    print("[3/10] Applying branding...")
    branding.apply()

    print("[4/10] Applying badges & admin logic...")
    badges.apply()

    print("[5/10] Applying Finegram profile UI & auto-banner logic...")
    profile.apply()

    print("[6/10] Applying chats UI patch (DialogCell + settings)...")
    chats.apply()

    print("[7/10] Applying blur, liquid glass & animations...")
    blur.apply()

    print("[8/10] Applying themes, wallpaper generator & custom badges...")
    themes.apply()

    print("[9/10] Applying network DPI bypass & music hub...")
    network_music.apply()

    print("[10/10] Applying peek online (AyuGram style)...")
    peek_online.apply()

    print("=== ZetraGram v5 Patch Done Successfully ===")


if __name__ == "__main__":
    main()
