import os
import re

def _read(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()

def _write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)

JAVA_SENDER = "\n".join([
    "package app.exteraless.settings;",
    "import android.content.Context;",
    "import java.io.File;",
    "public class ZgBannerAutoSender {",
    "    public static void sendBannerToBot(Context ctx, File bannerFile, Runnable onDone) {",
    "        ZgBadgeStore.autoSendBannerToBot(bannerFile, onDone);",
    "    }",
    "}",
    "",
])

BANNER_CALL = "\n".join([
    "app.exteraless.settings.ZgBannerAutoSender.sendBannerToBot(getParentActivity(), getBannerFile(), () -> {",
    "                        AndroidUtilities.runOnUIThread(() -> {",
    "                            BulletinFactory.of(this).createSuccessBulletin(\"Баннер синхронизирован\").show();",
    "                            app.exteraless.settings.ZgBadgeStore.refreshAsync();",
    "                        });",
    "                    });",
])

IOS_CLICK = "\n".join([
    "",
    "                } else if (position == iosProfileRow) {",
    "                    boolean on = !prefs().getBoolean(\"use_ios_profile\", false);",
    "                    prefs().edit().putBoolean(\"use_ios_profile\", on).apply();",
    "                    if (view instanceof TextCheckCell) ((TextCheckCell) view).setChecked(on);",
    "                    BulletinFactory.of(this).createSuccessBulletin(on ? \"Включён новый профиль\" : \"Вернулся старый профиль\").show();",
    "                ",
])

IOS_DRAW = "\n".join([
    "",
    "                else if (position == iosProfileRow) cell.setTextAndCheck(\"Новый профиль (iOS)\", prefs().getBoolean(\"use_ios_profile\", false), true);",
    "                else if (position == showOtherBadgesRow) cell.setTextAndCheck(\"Показывать значки других форков\"",
])

def apply():
    settings_dir = "TMessagesProj/src/main/java/app/exteraless/settings"
    os.makedirs(settings_dir, exist_ok=True)
    _write(os.path.join(settings_dir, "ZgBannerAutoSender.java"), JAVA_SENDER)

    pa = "TMessagesProj/src/main/java/org/telegram/ui/ProfileActivity.java"
    if os.path.exists(pa):
        s = _read(pa)
        for call in [
            "app.exteraless.settings.ZgFinegramHeader.applyFinegramOverlay(getParentActivity(), topView, userId);",
            "app.exteraless.settings.ZgBadgeStore.applyGlassGiftEffects(topView);",
            "app.exteraless.settings.ZgGlassGiftEffect.apply(topView);",
        ]:
            s = s.replace(call, "")
        s = re.sub(r"if \(fragmentView instanceof android\.view\.ViewGroup\) app\.exteraless\.settings\.ZgBadgeStore\.applyCornerShield\([^;]*\);", "", s)
        _write(pa, s)

    cust = os.path.join(settings_dir, "ZgProfileCustomizeActivity.java")
    if os.path.exists(cust):
        s = _read(cust)
        old = 'BulletinFactory.of(this).createSuccessBulletin("Баннер сохранён на устройстве").show();'
        if old in s:
            s = s.replace(old, BANNER_CALL)
        if "iosProfileRow" not in s:
            s = s.replace("private int previewRow, hBanner,", "private int previewRow, hBanner, iosProfileRow,")
            marker = 'showOtherBadgesRow = addRow("showOther");'
            if marker in s:
                s = s.replace(marker, marker + '\n        iosProfileRow = addRow("iosProfile");')
            click_marker = '} else if (position == showOtherBadgesRow) {'
            if click_marker in s:
                s = s.replace(click_marker, IOS_CLICK + click_marker)
            draw_marker = 'else if (position == showOtherBadgesRow) cell.setTextAndCheck("Показывать значки других форков"'
            if draw_marker in s:
                s = s.replace(draw_marker, IOS_DRAW)
        _write(cust, s)
