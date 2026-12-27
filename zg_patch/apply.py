import os
import sys

# Добавляем текущую директорию в путь для импорта модулей
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import icons
import fonts
import branding
import chats
import themes
import changelog
import peek_online


def main():
    print("=== ZetraGram Patch Start ===")

    print("[1/7] Applying icons...")
    icons.apply()

    print("[2/7] Applying fonts...")
    fonts.apply()

    print("[3/7] Applying branding...")
    branding.apply()

    print("[4/7] Applying standalone changelog dialog...")
    changelog.apply()

    print("[5/7] Applying Finegram OwedReply tracker...")
    chats.apply()

    print("[6/7] Applying Telegram themes screen...")
    themes.apply()

    print("[7/7] Applying privacy-safe online status refresh...")
    peek_online.apply()

    print("=== ZetraGram Patch Done Successfully ===")


if __name__ == "__main__":
    main()
