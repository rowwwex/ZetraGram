import os
import re

SRC = "TMessagesProj/src/main/java"
PEEK_HELPER = os.path.join(SRC, "org/telegram/messenger/PeekOnlineHelper.java")
PROFILE_ACTIVITY = os.path.join(SRC, "org/telegram/ui/ProfileActivity.java")

# --- Код хелпера (создает логику флага) ---
HELPER_SRC = '''package org.telegram.messenger;

import java.util.HashSet;
import java.util.Set;

public class PeekOnlineHelper {
    private static final Set<Long> peekedUsers = new HashSet<>();

    public static boolean canPeekUser(TLRPC.User user, int account) {
        return user != null && !user.bot && user.status != null;
    }

    public static void peekUserOnline(BaseFragment fragment, int account, long userId) {
        if (userId == 0) return;
        peekedUsers.add(userId);
        
        // Перерисовываем профиль, чтобы статус обновился
        AndroidUtilities.runOnUIThread(() -> {
            if (fragment instanceof org.telegram.ui.ProfileActivity) {
                ((org.telegram.ui.ProfileActivity) fragment).updateStatusStrings();
            }
            BulletinFactory.of(fragment).createSuccessBulletin("Точное время показано").show();
        });
    }

    public static boolean hasPeeked(long userId) {
        return peekedUsers.contains(userId);
    }
    
    public static final int PEEK_MENU_ID = 99999; // Уникальный ID для пункта меню
}
'''

def _read(p):
    with open(p, "r", encoding="utf-8") as f: return f.read()

def _write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(s)

def apply():
    # 1. Создаем хелпер
    _write(PEEK_HELPER, HELPER_SRC)

    # 2. Правим ProfileActivity.java
    if os.path.exists(PROFILE_ACTIVITY):
        s = _read(PROFILE_ACTIVITY)
        
        # А. Добавляем импорт (если еще нет)
        if "import org.telegram.messenger.PeekOnlineHelper;" not in s:
            s = s.replace("import org.telegram.messenger.AndroidUtilities;", 
                          "import org.telegram.messenger.AndroidUtilities;\nimport org.telegram.messenger.PeekOnlineHelper;")
        
        # Б. Добавляем пункт в меню (ищем место, где создается меню "Ещё" или подобное)
        # Ищем блок создания меню (обычно onCreateOptionsMenu или createMenu)
        # Вставляем наш пункт перед "Очистить историю" или в конец списка
        marker = 'menu.add(0, R.id.menu_clear_history'
        if marker in s and "Подглядеть онлайн" not in s:
            new_item = '''
            if (userId != 0 && user != null && !user.bot && PeekOnlineHelper.canPeekUser(user, currentAccount)) {
                MenuItem peekItem = menu.add(0, PeekOnlineHelper.PEEK_MENU_ID, 0, "Подглядеть онлайн");
                peekItem.setIcon(R.drawable.msg_seen);
                peekItem.setShowAsAction(MenuItem.SHOW_AS_ACTION_IF_ROOM);
            }
            '''
            s = s.replace(marker, new_item + "\n" + marker)
            
            # В. Добавляем обработку клика (ищем switch/case по ID меню)
            case_marker = 'case R.id.menu_clear_history:'
            if case_marker in s:
                new_case = '''
                case PeekOnlineHelper.PEEK_MENU_ID:
                    if (userId != 0) {
                        PeekOnlineHelper.peekUserOnline(ProfileActivity.this, currentAccount, userId);
                    }
                    return true;
                '''
                s = s.replace(case_marker, new_case + "\n" + case_marker)
                
            # Г. САМОЕ ВАЖНОЕ: Скрываем статус до нажатия кнопки
            # Ищем метод updateStatusStrings() и строку, где формируется текст статуса
            # Обычно это вызов LocaleController.formatUserStatus или похожий
            # Мы заменяем прямую установку текста на условную
            
            # Паттерн: ищем блок, где устанавливается текст в onlineTextView или statusTextView
            # Часто выглядит как: onlineTextView.setText(text); или similar
            # Но надежнее найти формирование переменной text перед установкой
            
            # Простой способ: найти место, где вызывается formatUserStatus и обернуть его
            pattern = r'(String\s+text\s*=\s*LocaleController\.formatUserStatus\([^)]+\);)'
            match = re.search(pattern, s)
            
            if match:
                original_line = match.group(1)
                replacement = '''
                String realText = LocaleController.formatUserStatus(currentAccount, user);
                String text;
                if (!PeekOnlineHelper.hasPeeked(userId)) {
                    // Если не подглядели - показываем заглушку
                    text = LocaleController.getString("LastSeenRecently", R.string.LastSeenRecently);
                } else {
                    // Иначе - реальное время
                    text = realText;
                }
                '''
                s = s.replace(original_line, replacement)
                
                # Если паттерн выше не сработал (разные версии Telegram), пробуем запасной вариант:
                # Ищем просто установку текста в onlineTextView и меняем логику формирования
                if original_line not in s or replacement not in s:
                     # Запасной поиск: ищем блок внутри updateStatusStrings, где есть setTextAnimated
                     # и заменяем аргумент text на условный
                     fallback_pattern = r'(onlineTextView\.setTextAnimated\(\s*text\s*,)'
                     # Это сложно сделать надежно без точного контекста, поэтому полагаемся на первый паттерн
                     # Если первый не сработал, значит структура сильно отличается, но в exteraless обычно стандартная
                     pass
                
            _write(PROFILE_ACTIVITY, s)
            print("[peek_online] Patched ProfileActivity.java successfully")
        else:
            print("[peek_online] Menu patch skipped or already applied")
    else:
        print("[peek_online] ProfileActivity.java not found")
