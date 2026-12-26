"""
ZetraGram chats patch: «Ждут ответа» (OwedReply)

Logic and drawing ported from Finegram FGOwedReplyTracker by Th3Nekit
https://github.com/Th3Nekit/Finegram
https://t.me/th3nek1t_projects
with explicit attribution. Only package / prefs / settings wiring adapted.
"""
import os
import re

SRC = "TMessagesProj/src/main/java"
HELPER = os.path.join(SRC, "org/telegram/zg/ZgOwedReplyTracker.java")
OLD_HELPER = os.path.join(SRC, "org/telegram/zg/ZgUnansweredRingHelper.java")
DIALOG_CELL = os.path.join(SRC, "org/telegram/ui/Cells/DialogCell.java")
OES = os.path.join(SRC, "app/exteraless/settings/OpenExteraSettingsActivity.java")
README = "README.md"


def _write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def _read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _put(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def apply():
    helper_src = None
    for cand in (
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "ZgOwedReplyTracker.java"),
        "zg_patch/ZgOwedReplyTracker.java",
        "ZgOwedReplyTracker.java",
    ):
        if os.path.exists(cand):
            with open(cand, "r", encoding="utf-8") as f:
                helper_src = f.read()
            break
    if not helper_src:
        raise RuntimeError(
            "ZgOwedReplyTracker.java not found next to chats.py — put it in zg_patch/"
        )

    _write(HELPER, helper_src)
    if os.path.exists(OLD_HELPER):
        try:
            os.remove(OLD_HELPER)
            print("[chats] removed old ZgUnansweredRingHelper.java")
        except OSError:
            pass
    print("[chats] ZgOwedReplyTracker written (Finegram/Th3Nekit OwedReply)")

    if not os.path.exists(DIALOG_CELL):
        print("[chats] DialogCell missing")
        return
    s = _read(DIALOG_CELL)

    if "zgOwedReplyState" not in s:
        marker = "public boolean update(int mask) {"
        if marker in s:
            s = s.replace(
                marker,
                "private org.telegram.zg.ZgOwedReplyTracker.State zgOwedReplyState;\n"
                "    private int zgOwedReplyBgColor;\n\n"
                "    " + marker,
                1,
            )
            print("[chats] DialogCell fields")
    else:
        print("[chats] DialogCell fields already present")

    if "updateZgOwedReplyState" not in s:
        method = (
            "\n    private void updateZgOwedReplyState() {\n"
            "        try {\n"
            "            if (customDialog == null && isDialogCell && !isDialogFolder() && !isTopic && !isShareToStoryCell) {\n"
            "                zgOwedReplyState = org.telegram.zg.ZgOwedReplyTracker.evaluate(currentAccount, currentDialogId, message);\n"
            "                zgOwedReplyBgColor = Theme.getColor(Theme.key_windowBackgroundWhite, resourcesProvider);\n"
            "            } else {\n"
            "                zgOwedReplyState = null;\n"
            "            }\n"
            "        } catch (Throwable ignored) {\n"
            "            zgOwedReplyState = null;\n"
            "        }\n"
            "    }\n"
        )
        if "public void setTitleOverride" in s:
            s = s.replace("public void setTitleOverride", method + "\n    public void setTitleOverride", 1)
        else:
            s = s.replace(
                "public boolean update(int mask) {",
                method + "\n    public boolean update(int mask) {",
                1,
            )
        print("[chats] updateZgOwedReplyState method")

    if "updateZgOwedReplyState();" not in s:
        if "updateThumbsPosition();" in s:
            s = s.replace(
                "updateThumbsPosition();",
                "updateThumbsPosition();\n        updateZgOwedReplyState();",
                1,
            )
            print("[chats] call after updateThumbsPosition")
        else:
            print("[chats] WARN: no updateThumbsPosition marker")

    if "ZgOwedReplyTracker.drawOnAvatar" not in s and "zgOwedReplyState" in s:
        draw_snip = (
            "\n                if (zgOwedReplyState != null && isDialogCell && !isDialogFolder() && !isTopic && !isShareToStoryCell) {\n"
            "                    try {\n"
            "                        android.graphics.RectF ringBounds = storyParams != null ? storyParams.originalAvatarRect : null;\n"
            "                        if (ringBounds == null || ringBounds.isEmpty()) {\n"
            "                            if (avatarImage.getImageWidth() > 0 && avatarImage.getImageHeight() > 0) {\n"
            "                                AndroidUtilities.rectTmp.set(avatarImage.getImageX(), avatarImage.getImageY(), avatarImage.getImageX2(), avatarImage.getImageY2());\n"
            "                                ringBounds = AndroidUtilities.rectTmp;\n"
            "                            }\n"
            "                        }\n"
            "                        if (ringBounds != null && !ringBounds.isEmpty()) {\n"
            "                            org.telegram.zg.ZgOwedReplyTracker.drawOnAvatar(\n"
            "                                    canvas,\n"
            "                                    ringBounds,\n"
            "                                    zgOwedReplyState,\n"
            "                                    zgOwedReplyBgColor != 0 ? zgOwedReplyBgColor : Theme.getColor(Theme.key_windowBackgroundWhite, resourcesProvider)\n"
            "                            );\n"
            "                        }\n"
            "                    } catch (Throwable ignored) {\n"
            "                    }\n"
            "                }\n"
        )
        injected = False
        for m in ("storyParams.forceState = s;", "avatarImage.draw(canvas);"):
            if m in s:
                s = s.replace(m, m + draw_snip, 1)
                injected = True
                print("[chats] draw injected after", m[:40])
                break
        if not injected:
            print("[chats] WARN: could not find draw injection point")

    if "ZgUnansweredRingHelper" in s:
        s = re.sub(r"[^\n]*ZgUnansweredRingHelper[^\n]*\n", "", s)
        print("[chats] stripped old ZgUnansweredRingHelper from DialogCell")

    _put(DIALOG_CELL, s)

    if os.path.exists(OES):
        o = _read(OES)
        # Safe replacements only — do NOT delete method bodies with regex (breaks braces).
        o = o.replace("org.telegram.zg.ZgUnansweredRingHelper", "org.telegram.zg.ZgOwedReplyTracker")
        o = o.replace("Кольцо неответа", "Ждут ответа")
        o = o.replace("showRingHoursSlider()",
                      "org.telegram.zg.ZgOwedReplyTracker.setEnabled(!org.telegram.zg.ZgOwedReplyTracker.isEnabled()); "
                      "if (listAdapter != null) listAdapter.notifyItemChanged(ringRow)")
        # hoursLabel / enabled display
        o = o.replace(
            "org.telegram.zg.ZgOwedReplyTracker.hoursLabel()",
            'org.telegram.zg.ZgOwedReplyTracker.isEnabled() ? "Вкл · Th3Nekit" : "Выкл · Th3Nekit"',
        )
        o = o.replace(
            'org.telegram.zg.ZgOwedReplyTracker.isEnabled() ? "Вкл" : "Выкл"',
            'org.telegram.zg.ZgOwedReplyTracker.isEnabled() ? "Вкл · Th3Nekit" : "Выкл · Th3Nekit"',
        )
        # Disable glass row if still present as addRow
        import re as _re
        o = _re.sub(r'glassRow\s*=\s*addRow\("[^"]*"\);', 'glassRow = -1;', o)
        _put(OES, o)
        print("[chats] OES safe patch (no method-body regex)")


    if os.path.exists(README):
        r = _read(README)
        if "Th3Nekit" not in r:
            r = r.rstrip() + (
                "\n\n## Credits / Благодарности\n\n"
                "- **exteraless** — основа клиента.\n"
                "- **Th3Nekit / Finegram** — функция «Ждут ответа» (OwedReply): "
                "логика и отрисовка кольца портированы из "
                "[FGOwedReplyTracker](https://github.com/Th3Nekit/Finegram/blob/main/"
                "TMessagesProj/src/main/java/com/th3nekit/finegram/chats/FGOwedReplyTracker.java) "
                "с разрешения автора. Telegram: "
                "[@th3nek1t_projects](https://t.me/th3nek1t_projects).\n"
            )
            _put(README, r)
            print("[chats] README credits")
        else:
            print("[chats] README already credits Th3Nekit")

    print("[chats] done")
