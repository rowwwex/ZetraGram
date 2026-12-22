import os
import re

SRC = "TMessagesProj/src/main/java"
RING_HELPER = os.path.join(SRC, "org/telegram/zg/ZgUnansweredRingHelper.java")
DIALOG_CELL = os.path.join(SRC, "org/telegram/ui/Cells/DialogCell.java")
CHATS_SETTINGS = os.path.join(SRC, "app/exteraless/settings/OpenExteraChatsActivity.java")

# --- Код хелпера (логика времени и настроек) ---
HELPER_SRC = '''package org.telegram.zg;

import android.content.Context;
import android.content.SharedPreferences;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.LocaleController;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.UserConfig;
import org.telegram.tgnet.TLRPC;

public class ZgUnansweredRingHelper {
    public static SharedPreferences prefs() {
        return ApplicationLoader.applicationContext.getSharedPreferences("zgconfig", Context.MODE_PRIVATE);
    }

    public static boolean isEnabled() {
        return prefs().getBoolean("zg_unanswered_ring", false);
    }

    public static void setEnabled(boolean enabled) {
        prefs().edit().putBoolean("zg_unanswered_ring", enabled).apply();
    }

    // Возвращает время последнего сообщения ОТ собеседника, если мы ему еще не ответили
    // Если ответили или сообщений нет - возвращает 0
    public static long getLastUnansweredTime(long dialogId, int currentAccount) {
        if (!isEnabled()) return 0;
        
        TLRPC.Dialog dialog = MessagesController.getInstance(currentAccount).getDialog(dialogId);
        if (dialog == null || dialog.read_inbox_max_id >= dialog.top_message) {
            return 0; // Все прочитано или диалога нет
        }
        
        // Здесь нужна более сложная логика поиска последнего НЕпрочитанного сообщения от другого пользователя
        // Для простоты пока берем время последнего сообщения в диалоге, если есть непрочитанные
        // В полной версии нужно сканировать историю сообщений
        if (dialog.unread_count > 0 && dialog.last_message_date > 0) {
             // Проверяем, что последнее сообщение не от нас
             if (dialog.last_message_from_id != UserConfig.getInstance(currentAccount).getClientUserId()) {
                 return dialog.last_message_date;
             }
        }
        return 0;
    }

    // Форматирует время в строку типа "3н", "2ч", "15м"
    public static String formatTimeDiff(long date) {
        if (date == 0) return "";
        long now = System.currentTimeMillis() / 1000;
        long diff = now - date;
        if (diff < 60) return diff + "с";
        if (diff < 3600) return (diff / 60) + "м";
        if (diff < 86400) return (diff / 3600) + "ч";
        return (diff / 86400) + "д";
    }
    
    public static int getRingColor() {
        return 0xFFE53935; // Красный цвет (можно вынести в настройки)
    }
}
'''

def _read(p):
    with open(p, "r", encoding="utf-8") as f: return f.read()

def _write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(s)

def apply():
    # 1. Создаем хелпер
    _write(RING_HELPER, HELPER_SRC)

    # 2. Патчим DialogCell (добавляем отрисовку кольца и бейджа)
    if os.path.exists(DIALOG_CELL):
        s = _read(DIALOG_CELL)
        
        # А. Добавляем импорт
        if "import org.telegram.zg.ZgUnansweredRingHelper;" not in s:
            s = s.replace("import org.telegram.messenger.AndroidUtilities;", 
                          "import org.telegram.messenger.AndroidUtilities;\nimport org.telegram.zg.ZgUnansweredRingHelper;")
        
        # Б. Находим метод onDraw(Canvas canvas) и добавляем вызов отрисовки кольца ПЕРЕД super.onDraw или в конец
        # Ищем место, где рисуется аватарка или сразу после нее
        marker = "avatarDrawable.draw(canvas);"
        if marker in s and "ZgUnansweredRingHelper" not in s:
            # Вставляем код отрисовки кольца ПОСЛЕ отрисовки аватарки
            ring_code = '''
            // ZetraGram: Рисуем кольцо неответа
            if (dialog != null && ZgUnansweredRingHelper.isEnabled()) {
                long lastTime = ZgUnansweredRingHelper.getLastUnansweredTime(dialog.dialog_id, currentAccount);
                if (lastTime > 0) {
                    int radius = AndroidUtilities.dp(24); // Радиус аватарки примерно
                    float cx = avatarLeft + radius;
                    float cy = avatarTop + radius;
                    
                    // Рисуем кольцо
                    android.graphics.Paint ringPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
                    ringPaint.setColor(ZgUnansweredRingHelper.getRingColor());
                    ringPaint.setStyle(android.graphics.Paint.Style.STROKE);
                    ringPaint.setStrokeWidth(AndroidUtilities.dp(3));
                    canvas.drawCircle(cx, cy, radius + AndroidUtilities.dp(2), ringPaint);
                    
                    // Рисуем бейдж с временем (опционально, можно вынести в отдельный виджет)
                    String timeStr = ZgUnansweredRingHelper.formatTimeDiff(lastTime);
                    if (!timeStr.isEmpty()) {
                        android.graphics.Paint textPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
                        textPaint.setColor(0xFFFFFFFF);
                        textPaint.setTextSize(AndroidUtilities.dp(12));
                        textPaint.setTypeface(AndroidUtilities.bold());
                        android.graphics.Rect textBounds = new android.graphics.Rect();
                        textPaint.getTextBounds(timeStr, 0, timeStr.length(), textBounds);
                        
                        float badgeCx = cx + radius - AndroidUtilities.dp(2);
                        float badgeCy = cy + radius - AndroidUtilities.dp(2);
                        float badgeRadius = Math.max(textBounds.width(), textBounds.height()) / 2f + AndroidUtilities.dp(4);
                        
                        android.graphics.Paint badgeBgPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
                        badgeBgPaint.setColor(ZgUnansweredRingHelper.getRingColor());
                        canvas.drawCircle(badgeCx, badgeCy, badgeRadius, badgeBgPaint);
                        
                        canvas.drawText(timeStr, badgeCx - textBounds.width() / 2f, badgeCy + textBounds.height() / 3f, textPaint);
                    }
                }
            }
            '''
            s = s.replace(marker, marker + "\n" + ring_code)
            _write(DIALOG_CELL, s)
            print("[chats] Patched DialogCell.java for Unanswered Ring")
        else:
            print("[chats] DialogCell patch skipped or already applied")

    # 3. Добавляем переключатель в настройки чатов
    if os.path.exists(CHATS_SETTINGS):
        s = _read(CHATS_SETTINGS)
        if "zg_unanswered_ring" not in s:
            # Ищем место, где добавляются другие строки настроек (например, перед "showAvatar" или в конец списка)
            # Простой способ: найти updateRows и добавить новую строку
            if "updateRows()" in s:
                # Добавляем переменную
                s = s.replace("private int showAvatarRow;", "private int showAvatarRow;\n    private int unansweredRingRow;")
                # Добавляем создание строки
                s = s.replace("showAvatarRow = addRow(\"showAvatar\");", 
                              "showAvatarRow = addRow(\"showAvatar\");\n        unansweredRingRow = addRow(\"unansweredRing\");")
                # Добавляем обработчик клика (ищем switch или if по position)
                # Проще найти место обработки showAvatarRow и добавить после
                if "position == showAvatarRow" in s:
                    s = s.replace("if (position == showAvatarRow) {", 
                                  "if (position == unansweredRingRow) {\n            boolean on = !ZgUnansweredRingHelper.isEnabled();\n            ZgUnansweredRingHelper.setEnabled(on);\n            if (view instanceof TextCheckCell) ((TextCheckCell) view).setChecked(on);\n        } else if (position == showAvatarRow) {")
                # Добавляем отрисовку
                if 'cell.setTextAndCheck("Показывать аватарки"' in s:
                    s = s.replace('cell.setTextAndCheck("Показывать аватарки"', 
                                  'cell.setTextAndCheck("Кольцо неответа", ZgUnansweredRingHelper.isEnabled(), true);\n                }\n                if (position == showAvatarRow) cell.setTextAndCheck("Показывать аватарки"')
                _write(CHATS_SETTINGS, s)
                print("[chats] Added Unanswered Ring toggle to Chats Settings")
            else:
                print("[chats] Could not locate updateRows in Chats Settings")
        else:
            print("[chats] Toggle already exists in Chats Settings")
    else:
        print("[chats] Chats Settings file not found")
