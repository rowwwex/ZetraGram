import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import icons
import fonts
import branding
import badges
import profile
import chats
import themes
import network_music
import peek_online


def main():
    print("=== ZetraGram Patch Start ===")

    print("[1/9] icons...")
    icons.apply()

    print("[2/9] fonts...")
    fonts.apply()

    print("[3/9] branding...")
    branding.apply()

    print("[4/9] badges...")
    badges.apply()

    print("[5/9] profile...")
    profile.apply()

    print("[6/9] chats (OwedReply / DialogCell)...")
    chats.apply()

    print("[7/9] themes...")
    themes.apply()

    print("[8/9] network_music...")
    network_music.apply()

    print("[9/9] peek_online...")
    peek_online.apply()

    print("=== ZetraGram Patch Done ===")


if __name__ == "__main__":
    main()
