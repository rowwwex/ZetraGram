import os
import re

def apply():
    settings_dir = "TMessagesProj/src/main/java/app/exteraless/settings"
    os.makedirs(settings_dir, exist_ok=True)

    # ------------------------------------------------------------------------
    # 1. ZgFinegramHeader.java: iOS-стиль шапки профиля (баннер, градиент, кнопки, музыка)
    # ------------------------------------------------------------------------
    finegram_header_java = '''package app.exteraless.settings;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Shader;
import android.graphics.Typeface;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.R;
import org.telegram.messenger.UserObject;
import org.telegram.tgnet.TLRPC;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Components.LayoutHelper;

public class ZgFinegramHeader {
    public static void apply(Context ctx, ViewGroup headerContainer, long userId) {
        if (headerContainer == null || ctx == null) return;
        
        // Удаляем старый оверлей, если есть
        View old = headerContainer.findViewWithTag("zg_finegram_overlay");
        if (old != null) headerContainer.removeView(old);

        FrameLayout overlay = new FrameLayout(ctx);
        overlay.setTag("zg_finegram_overlay");
        overlay.setLayoutParams(LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT));

        // 1. Мягкий нижний градиент-затемнение для читаемости текста
        View gradientView = new View(ctx);
        gradientView.setLayoutParams(LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 140, Gravity.BOTTOM));
        Paint paint = new Paint();
        paint.setShader(new LinearGradient(0, 0, 0, AndroidUtilities.dp(140), 
            new int[]{0x00000000, 0xAA000000}, 
            new float[]{0.0f, 1.0f}, 
            Shader.TileMode.CLAMP));
        gradientView.setBackground(new android.graphics.drawable.ShapeDrawable(new android.graphics.drawable.shapes.RectShape()) {
            @Override
            public void draw(Canvas canvas) {
                canvas.drawRect(0, 0, getWidth(), getHeight(), paint);
            }
        });
        overlay.addView(gradientView);

        // 2. Ряд полупрозрачных круглых кнопок действий (iOS style)
        LinearLayout actionsRow = new LinearLayout(ctx);
        actionsRow.setOrientation(LinearLayout.HORIZONTAL);
        actionsRow.setGravity(Gravity.CENTER);
        actionsRow.setLayoutParams(LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT, Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL, 0, 0, 0, 16));
        
        int[] icons = {R.drawable.msg_send, R.drawable.msg_calls, R.drawable.msg_videocall, R.drawable.menu_gift, R.drawable.ic_ab_menu};
        for (int icon : icons) {
            ImageView btn = new ImageView(ctx);
            btn.setImageResource(icon);
            btn.setColorFilter(Color.WHITE);
            btn.setScaleType(ImageView.ScaleType.CENTER_INSIDE);
            btn.setPadding(AndroidUtilities.dp(10), AndroidUtilities.dp(10), AndroidUtilities.dp(10), AndroidUtilities.dp(10));
            
            // Стеклянная подложка (Glassmorphism)
            android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
            bg.setShape(android.graphics.drawable.GradientDrawable.OVAL);
            bg.setColor(0x40FFFFFF); // 25% белый
            bg.setStroke(AndroidUtilities.dp(1), 0x60FFFFFF); // 37% белый бордер
            btn.setBackground(bg);
            
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(AndroidUtilities.dp(44), AndroidUtilities.dp(44));
            lp.setMargins(AndroidUtilities.dp(6), 0, AndroidUtilities.dp(6), 0);
            actionsRow.addView(btn, lp);
        }
        overlay.addView(actionsRow);

        // 3. Плашка музыкального статуса (если есть)
        TLRPC.User user = org.telegram.messenger.MessagesController.getInstance(org.telegram.messenger.UserConfig.selectedAccount).getUser(userId);
        if (user != null && UserObject.hasMusicStatus(user)) {
            LinearLayout musicPill = new LinearLayout(ctx);
            musicPill.setOrientation(LinearLayout.HORIZONTAL);
            musicPill.setGravity(Gravity.CENTER_VERTICAL);
            musicPill.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(6), AndroidUtilities.dp(12), AndroidUtilities.dp(6));
            musicPill.setLayoutParams(LayoutHelper.createFrame(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT, Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL, 0, 0, 0, 72));
            
            android.graphics.drawable.GradientDrawable pillBg = new android.graphics.drawable.GradientDrawable();
            pillBg.setCornerRadius(AndroidUtilities.dp(16));
            pillBg.setColor(0x50000000); // Полупрозрачный черный
            
            ImageView note = new ImageView(ctx);
            note.setImageResource(R.drawable.menu_music);
            note.setColorFilter(Color.WHITE);
            note.setPadding(0, 0, AndroidUtilities.dp(6), 0);
            
            TextView musicText = new TextView(ctx);
            musicText.setText("Слушает музыку"); // В реальном коде здесь парсинг emoji статуса
            musicText.setTextColor(Color.WHITE);
            musicText.setTextSize(13);
            musicText.setTypeface(Typeface.DEFAULT_BOLD);
            
            musicPill.setBackground(pillBg);
            musicPill.addView(note);
            musicPill.addView(musicText);
            overlay.addView(musicPill);
        }

        headerContainer.addView(overlay);
    }
}
'''

    # ------------------------------------------------------------------------
    # 2. ZgGlassGiftEffect.java: iOS-пузыри для подарков/NFT с параллаксом
    # ------------------------------------------------------------------------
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
            // Ищем ImageView или View, которые могут быть подарками/NFT (по размеру или тегу)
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
            // Объемный полупрозрачный «стеклянный» пузырь-сфера
            android.graphics.drawable.GradientDrawable glassBg = new android.graphics.drawable.GradientDrawable();
            glassBg.setShape(android.graphics.drawable.GradientDrawable.OVAL);
            // Мягкий радиальный градиент: центр светлее, края прозрачнее
            glassBg.setColors(new int[]{0x60FFFFFF, 0x10FFFFFF, 0x00FFFFFF});
            glassBg.setGradientType(android.graphics.drawable.GradientDrawable.RADIAL_GRADIENT);
            glassBg.setGradientRadius(giftView.getWidth() / 1.5f);
            // Тонкий световой блик по верхнему краю
            glassBg.setStroke(AndroidUtilities.dp(1), 0x80FFFFFF);
            
            giftView.setBackground(glassBg);
            giftView.setElevation(AndroidUtilities.dp(6));
            giftView.setClipToOutline(true);
            
            // Легкое плавное покачивание (параллакс/сway)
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

    # ------------------------------------------------------------------------
    # 3. ZgBannerAutoSender.java: Механика MargyGram (авто-отправка и удаление)
    # ------------------------------------------------------------------------
    banner_sender_java = '''package app.exteraless.settings;

import android.content.Context;
import android.os.Handler;
import android.os.Looper;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.DialogObject;
import org.telegram.messenger.FileLog;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.SendMessagesHelper;
import org.telegram.messenger.UserConfig;
import org.telegram.tgnet.ConnectionsManager;
import org.telegram.tgnet.TLRPC;
import java.io.File;
import java.util.ArrayList;

public class ZgBannerAutoSender {
    public static void sendBannerToBot(Context ctx, File bannerFile, Runnable onDone) {
        if (bannerFile == null || !bannerFile.exists()) {
            if (onDone != null) onDone.run();
            return;
        }

        int currentAccount = UserConfig.selectedAccount;
        MessagesController mc = MessagesController.getInstance(currentAccount);
        
        // 1. Находим бота
        TLRPC.User botUser = mc.getUserByUsername("ZetraGramBot");
        if (botUser != null) {
            executeSendAndDelete(currentAccount, botUser, bannerFile, onDone);
        } else {
            // Если бота нет в кэше, резолвим его
            TLRPC.TL_contacts_resolveUsername req = new TLRPC.TL_contacts_resolveUsername();
            req.username = "ZetraGramBot";
            ConnectionsManager.getInstance(currentAccount).sendRequest(req, (response, error) -> {
                AndroidUtilities.runOnUIThread(() -> {
                    if (error == null && response instanceof TLRPC.TL_contacts_resolvedPeer) {
                        TLRPC.TL_contacts_resolvedPeer res = (TLRPC.TL_contacts_resolvedPeer) response;
                        mc.putUsers(res.users, false);
                        mc.putChats(res.chats, false);
                        TLRPC.User resolvedBot = mc.getUser(org.telegram.messenger.MessageObject.getPeerId(res.peer));
                        if (resolvedBot != null) {
                            executeSendAndDelete(currentAccount, resolvedBot, bannerFile, onDone);
                        } else if (onDone != null) {
                            onDone.run();
                        }
                    } else if (onDone != null) {
                        onDone.run();
                    }
                });
            });
        }
    }

    private static void executeSendAndDelete(int account, TLRPC.User botUser, File file, Runnable onDone) {
        long dialogId = DialogObject.getDialogId(MessagesController.getInstance(account).getInputPeer(botUser));
        
        try {
            // 2. Отправляем фото в фоне
            ArrayList<SendMessagesHelper.SendingMediaInfo> mediaInfos = new ArrayList<>();
            SendMessagesHelper.SendingMediaInfo info = new SendMessagesHelper.SendingMediaInfo();
            info.path = file.getAbsolutePath();
            info.isVideo = false;
            mediaInfos.add(info);
            
            SendMessagesHelper.getInstance(account).sendMessage(
                mediaInfos, "", dialogId, null, null, null, null,
                true, 0, 0, 0, true, null, null, false, false, false, null, null, null
            );
            
            // 3. Дождавшись отправки (эмуляция задержки для получения ответа "Баннер сохранён"), удаляем диалог
            new Handler(Looper.getMainLooper()).postDelayed(() -> {
                try {
                    TLRPC.TL_messages_deleteHistory req = new TLRPC.TL_messages_deleteHistory();
                    req.peer = MessagesController.getInstance(account).getInputPeer(botUser);
                    req.max_id = 0;
                    req.min_id = 0;
                    req.just_clear = false;
                    req.revoke = true; // Удаляем для обеих сторон
                    
                    ConnectionsManager.getInstance(account).sendRequest(req, (res, err) -> {
                        AndroidUtilities.runOnUIThread(() -> {
                            if (onDone != null) onDone.run();
                        });
                    });
                } catch (Throwable t) {
                    FileLog.e("ZgBannerAutoSender", t);
                    if (onDone != null) onDone.run();
                }
            }, 1500); // 1.5 секунды достаточно для отправки и получения мгновенного ответа от бота
            
        } catch (Throwable t) {
            FileLog.e("ZgBannerAutoSender", t);
            if (onDone != null) onDone.run();
        }
    }
}
'''

    # Запись Java-файлов
    with open(os.path.join(settings_dir, "ZgFinegramHeader.java"), "w", encoding="utf-8") as f:
        f.write(finegram_header_java)
    with open(os.path.join(settings_dir, "ZgGlassGiftEffect.java"), "w", encoding="utf-8") as f:
        f.write(glass_gift_java)
    with open(os.path.join(settings_dir, "ZgBannerAutoSender.java"), "w", encoding="utf-8") as f:
        f.write(banner_sender_java)

    # ------------------------------------------------------------------------
    # 4. Патчинг ProfileActivity.java
    # ------------------------------------------------------------------------
    profile_activity_path = "TMessagesProj/src/main/java/org/telegram/ui/ProfileActivity.java"
    if os.path.exists(profile_activity_path):
        with open(profile_activity_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Инъекция в updateProfileData для применения шапки и пузырей
        # Ищем место, где обновляется topView или avatarContainer
        injection_point = "if (userId != 0 && topView != null) {"
        if injection_point in content:
            # Добавляем вызовы наших хелперов
            new_injection = """if (userId != 0 && topView != null) {
            // ZetraGram: Finegram iOS Header & Glass Gifts
            app.exteraless.settings.ZgFinegramHeader.apply(getParentActivity(), topView, userId);
            app.exteraless.settings.ZgGlassGiftEffect.apply(topView);"""
            
            content = content.replace(injection_point, new_injection)

        with open(profile_activity_path, 'w', encoding='utf-8') as f:
            f.write(content)

    # ------------------------------------------------------------------------
    # 5. Патчинг ZgProfileCustomizeActivity.java (из badges.py) для авто-отправки
    # ------------------------------------------------------------------------
    customize_activity_path = "TMessagesProj/src/main/java/app/exteraless/settings/ZgProfileCustomizeActivity.java"
    if os.path.exists(customize_activity_path):
        with open(customize_activity_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Находим место, где показывается "Баннер сохранён на устройстве" и заменяем на логику авто-отправки
        old_success_msg = 'BulletinFactory.of(this).createSuccessBulletin("Баннер сохранён на устройстве").show();'
        new_auto_send_logic = '''// ZetraGram: MargyGram-style auto-send to bot
                        app.exteraless.settings.ZgBannerAutoSender.sendBannerToBot(getParentActivity(), getBannerFile(), () -> {
                            AndroidUtilities.runOnUIThread(() -> {
                                BulletinFactory.of(this).createSuccessBulletin("Баннер синхронизирован и скрыт из чата").show();
                                app.exteraless.settings.ZgBadgeStore.refreshAsync();
                            });
                        });'''
        
        if old_success_msg in content:
            content = content.replace(old_success_msg, new_auto_send_logic)
            with open(customize_activity_path, 'w', encoding='utf-8') as f:
                f.write(content)
