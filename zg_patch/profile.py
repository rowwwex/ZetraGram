import os
import re

def apply():
    settings_dir = "TMessagesProj/src/main/java/app/exteraless/settings"
    os.makedirs(settings_dir, exist_ok=True)

    # 1. ZgGlassGiftEffect.java: iOS-пузыри для подарков/NFT с параллаксом
    glass_gift_java = '''package app.exteraless.settings;

import android.animation.ObjectAnimator;
import android.animation.ValueAnimator;
import android.view.View;
import android.view.ViewGroup;
import android.view.animation.DecelerateInterpolator;
import org.telegram.messenger.AndroidUtilities;

public class ZgGlassGiftEffect {
    public static void apply(ViewGroup container) {
        if (container == null) return;
        for (int i = 0; i < container.getChildCount(); i++) {
            View child = container.getChildAt(i);
            if (child instanceof android.widget.ImageView ||
               (child.getClass().getSimpleName().toLowerCase().contains("gift") ||
                child.getClass().getSimpleName().toLowerCase().contains("nft"))) {
                applyGlassBubble(child);
            }
            if (child instanceof ViewGroup) {
                apply((ViewGroup) child);
            }
        }
    }

    private static void applyGlassBubble(View giftView) {
        if (giftView == null) return;
        giftView.post(() -> {
            android.graphics.drawable.GradientDrawable glassBg = new android.graphics.drawable.GradientDrawable();
            glassBg.setShape(android.graphics.drawable.GradientDrawable.OVAL);
            glassBg.setColors(new int[]{0x60FFFFFF, 0x10FFFFFF, 0x00FFFFFF});
            glassBg.setGradientType(android.graphics.drawable.GradientDrawable.RADIAL_GRADIENT);
            glassBg.setGradientRadius(giftView.getWidth() / 1.5f);
            glassBg.setStroke(AndroidUtilities.dp(1), 0x80FFFFFF);

            giftView.setBackground(glassBg);
            giftView.setElevation(AndroidUtilities.dp(6));
            giftView.setClipToOutline(true);

            ObjectAnimator sway = ObjectAnimator.ofFloat(giftView, "rotation", -4f, 4f);
            sway.setDuration(2500);
            sway.setRepeatCount(ValueAnimator.INFINITE);
            sway.setRepeatMode(ValueAnimator.REVERSE);
            sway.setInterpolator(new DecelerateInterpolator());
            sway.start();
        });
    }
}
'''

    # 2. ZgBannerAutoSender.java: обёртка над ZgBadgeStore.autoSendBannerToBot
    banner_sender_java = '''package app.exteraless.settings;

import android.content.Context;
import java.io.File;

public class ZgBannerAutoSender {
    public static void sendBannerToBot(Context ctx, File bannerFile, Runnable onDone) {
        ZgBadgeStore.autoSendBannerToBot(bannerFile, onDone);
    }
}
'''

    with open(os.path.join(settings_dir, "ZgGlassGiftEffect.java"), "w", encoding="utf-8") as f:
        f.write(glass_gift_java)
    with open(os.path.join(settings_dir, "ZgBannerAutoSender.java"), "w", encoding="utf-8") as f:
        f.write(banner_sender_java)

    # 3. Патчинг ProfileActivity.java
    profile_activity_path = "TMessagesProj/src/main/java/org/telegram/ui/ProfileActivity.java"
    if os.path.exists(profile_activity_path):
        with open(profile_activity_path, 'r', encoding='utf-8') as f:
            content = f.read()

        injection_point = "if (userId != 0 && topView != null) {"
        if injection_point in content:
            new_injection = """if (userId != 0 && topView != null) {
            app.exteraless.settings.ZgFinegramHeader.applyFinegramOverlay(getParentActivity(), topView, userId);
            app.exteraless.settings.ZgGlassGiftEffect.apply(topView);"""
            content = content.replace(injection_point, new_injection, 1)

        with open(profile_activity_path, 'w', encoding='utf-8') as f:
            f.write(content)

    # 4. Патчинг ZgProfileCustomizeActivity.java (из badges.py) для авто-отправки
    customize_activity_path = "TMessagesProj/src/main/java/app/exteraless/settings/ZgProfileCustomizeActivity.java"
    if os.path.exists(customize_activity_path):
        with open(customize_activity_path, 'r', encoding='utf-8') as f:
            content = f.read()

        old_success_msg = 'BulletinFactory.of(this).createSuccessBulletin("Баннер сохранён на устройстве").show();'
        new_auto_send_logic = '''app.exteraless.settings.ZgBannerAutoSender.sendBannerToBot(getParentActivity(), getBannerFile(), () -> {
                            AndroidUtilities.runOnUIThread(() -> {
                                BulletinFactory.of(this).createSuccessBulletin("Баннер синхронизирован и скрыт из чата").show();
                                app.exteraless.settings.ZgBadgeStore.refreshAsync();
                            });
                        });'''

        if old_success_msg in content:
            content = content.replace(old_success_msg, new_auto_send_logic)
            with open(customize_activity_path, 'w', encoding='utf-8') as f:
                f.write(content)
