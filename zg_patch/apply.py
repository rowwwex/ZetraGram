import os
import sys

# Добавляем текущую директорию в путь для импорта модулей
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import icons
import fonts
import branding
import chats
import changelog
import peek_online


def main():
    print("=== ZetraGram Patch Start ===")

    print("[1/6] Applying icons...")
    icons.apply()

    print("[2/6] Applying fonts...")
    fonts.apply()

    print("[3/6] Applying branding...")
    branding.apply()

    print("[4/6] Applying standalone changelog dialog...")
    changelog.apply()

    print("[5/6] Applying Finegram OwedReply tracker...")
    chats.apply()

    print("[6/6] Applying privacy-safe online status refresh...")
    peek_online.apply()

    print("=== ZetraGram Patch Done Successfully ===")


if __name__ == "__main__":
    main()
