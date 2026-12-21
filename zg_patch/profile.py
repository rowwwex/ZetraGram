import os
import re

def _read(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()

def _write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)

def apply():
    settings_dir = "TMessagesProj/src/main/java/app/exteraless/settings"
    os.makedirs(settings_dir, exist_ok=True)

    banner_sender_java = '''package app.exteraless.settings;
import android.content.Context;
import java.io.File;
public class ZgBannerAutoSender {
    public static void sendBannerToBot(Context ctx, File bannerFile, Runnable onDone) {
        ZgBadgeStore.autoSendBannerToBot(bannerFile, onDone);
    }
}
'''
    _write(os.path.join(settings_dir, "ZgBannerAutoSender.java"), banner_sender_java)

    pa = "TMessagesProj/src/main/java/org/telegram/ui/ProfileActivity.java"
    if os.path.exists(pa):
        s = _read(pa)
        # убираем круглые кнопки, овальное "стекло" и качание (пункты 3, 4, 12)
        for call in [
            "app.exteraless.settings.ZgFinegramHeader.applyFinegramOverlay(getParentActivity(), topView, userId);",
            "app.exteraless.settings.ZgBadgeStore.applyGlassGiftEffects(topView);",
            "app.exteraless.settings.ZgGlassGiftEffect.apply(topView);",
        ]:
            s = s.replace(call, "")
        # убираем плавающую плашку "пользователь ZetraGram" (пункт 5)
        s = re.sub(r"if \(fragmentView instanceof android\.view\.ViewGroup\) app\.exteraless\.settings\.ZgBadgeStore\.applyCornerShield\([^;]*\);", "", s)
        _write(pa, s)

    cust = os.path.join(settings_dir, "ZgProfileCustomizeActivity.java")
    if os.path.exists(cust):
        s = _read(cust)
        old = 'BulletinFactory.of(this).createSuccessBulletin("Баннер сохранён на устройстве").show();'
        new = '''app.exteraless.settings.ZgBannerAutoSender.sendBannerToBot(getParentActivity(), getBannerFile(), () -> {
                        AndroidUtilities.runOnUIThread(() -> {
                            BulletinFactory.of(this).createSuccessBulletin("Баннер синхронизирован и скрыт из чата").show();
                            app.exteraless.settings.ZgBadgeStore.refreshAsync();
                        });
                    });'''
        if old in s:
            s = s.replace(old, new)
            _write(cust, s)
