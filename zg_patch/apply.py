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
import themes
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

    print("[6/8] Applying Finegram OwedReply tracker...")
    chats.apply()

    print("[7/8] Applying Telegram themes screen...")
    themes.apply()

    print("[8/8] Applying privacy-safe online status refresh...")
    peek_online.apply()

    print("=== ZetraGram v5 Patch Done Successfully ===")


if __name__ == "__main__":
    main()
