"""
blur.py — liquid glass DISABLED for ZetraGram.
Removes glass menu entry if present; does not install ZgGlassActivity.
"""
import os
import re

OES = "TMessagesProj/src/main/java/app/exteraless/settings/OpenExteraSettingsActivity.java"


def apply():
    # intentionally no glass feature
    if os.path.exists(OES):
        with open(OES, "r", encoding="utf-8") as f:
            s = f.read()
        orig = s
        # drop glass row labels / navigations if our older patch left them
        s = re.sub(r'[^\n]*[Жж]идкое стекло[^\n]*\n', '', s)
        s = re.sub(r'[^\n]*ZgGlassActivity[^\n]*\n', '', s)
        s = re.sub(r'[^\n]*glassRow[^\n]*\n', '', s)
        if s != orig:
            with open(OES, "w", encoding="utf-8") as f:
                f.write(s)
            print("[blur] stripped liquid glass refs from OES")
        else:
            print("[blur] liquid glass not present / already clean")
    print("[blur] glass feature disabled")
