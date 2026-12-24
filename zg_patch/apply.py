import os
import sys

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
    print("=== ZetraGram Patch Start ===")

    print("[1/10] icons...")
    icons.apply()

    print("[2/10] fonts...")
    fonts.apply()

    print("[3/10] branding...")
    branding.apply()

    print("[4/10] badges...")
    badges.apply()

    print("[5/10] profile...")
    profile.apply()

    print("[6/10] chats (OwedReply / DialogCell)...")
    chats.apply()

    print("[7/10] blur (glass disabled)...")
    blur.apply()

    print("[8/10] themes...")
    themes.apply()

    print("[9/10] network_music...")
    network_music.apply()

    print("[10/10] peek_online...")
    peek_online.apply()

    print("=== ZetraGram Patch Done ===")


if __name__ == "__main__":
    main()
