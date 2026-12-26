import shutil
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import icons
import fonts
import branding
import chats
import themes
import network_music
import peek_online


def cleanup_removed_features():
    settings_dir = "TMessagesProj/src/main/java/app/exteraless/settings"
    generated = (
        "ZgControlActivity.java", "ZgProfileCustomizeActivity.java",
        "ZgBadgeStore.java", "ZgAccountActivity.java",
        "ZgFinegramHeader.java", "ZgBannerAutoSender.java",
        "ForkInfoActivity.java",
    )
    for name in generated:
        path = os.path.join(settings_dir, name)
        if os.path.exists(path):
            os.remove(path)
    drawable_dir = "TMessagesProj/src/main/res/drawable-nodpi"
    if os.path.isdir(drawable_dir):
        for name in os.listdir(drawable_dir):
            if name.startswith("zg_badge_") and name.endswith(".png"):
                os.remove(os.path.join(drawable_dir, name))
    badge_assets = "TMessagesProj/src/main/assets/zg_badges"
    if os.path.isdir(badge_assets):
        for name in os.listdir(badge_assets):
            path = os.path.join(badge_assets, name)
            if os.path.isfile(path):
                os.remove(path)
        os.rmdir(badge_assets)
    # Remove unused ExteraGram badge system.
    badge_sources = "TMessagesProj/src/main/java/com/exteragram/messenger/badges"
    if os.path.isdir(badge_sources):
        shutil.rmtree(badge_sources)
    badge_dto = "TMessagesProj/src/main/java/com/exteragram/messenger/api/dto/BadgeDTO.java"
    if os.path.exists(badge_dto):
        os.remove(badge_dto)

    announcements = "announcements.json"
    if os.path.exists(announcements):
        os.remove(announcements)


def main():
    cleanup_removed_features()
    print("=== ZetraGram Patch Start ===")

    print("[1/7] icons...")
    icons.apply()

    print("[2/7] fonts...")
    fonts.apply()

    print("[3/7] branding...")
    branding.apply()

    print("[4/7] chats (OwedReply / DialogCell)...")
    chats.apply()

    print("[5/7] themes...")
    themes.apply()

    print("[6/7] network_music...")
    network_music.apply()

    print("[7/7] peek_online...")
    peek_online.apply()

    print("=== ZetraGram Patch Done ===")


if __name__ == "__main__":
    main()
