import os
import re

SRC = "TMessagesProj/src/main/java"
PEEK_HELPER = os.path.join(SRC, "org/telegram/messenger/PeekOnlineHelper.java")
PROFILE_ACTIVITY = os.path.join(SRC, "org/telegram/ui/ProfileActivity.java")

HELPER_SRC = '''package org.telegram.messenger;

import org.telegram.tgnet.TLRPC;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.Components.BulletinFactory;

import java.util.HashSet;
import java.util.Set;

public class PeekOnlineHelper {
    public static final int PEEK_MENU_ID = 31337;
    private static final Set<Long> peekedUsers = new HashSet<>();

    public static boolean hasPeeked(long userId) {
        return userId != 0 && peekedUsers.contains(userId);
    }

    public static void markPeeked(long userId) {
        if (userId != 0) peekedUsers.add(userId);
    }

    public static boolean canPeekUser(TLRPC.User user) {
        return user != null && !user.bot && !user.self;
    }

    public static String recentlyString() {
                return "был(а) недавно";
    }

    public static void onPeekClicked(BaseFragment fragment, long userId) {
        markPeeked(userId);
        if (fragment != null) {
            BulletinFactory.of(fragment).createSuccessBulletin("Точное время показано. Перезайди в профиль").show();
        }
    }
}
'''

def _read(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()

def _write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)

def apply():
    # Keep a user-supplied helper intact. The fallback is generated only when
    # the source file is absent (for clean CI checkouts).
    if not os.path.exists(PEEK_HELPER):
        _write(PEEK_HELPER, HELPER_SRC)
    else:
        print("[peek_online] preserving existing PeekOnlineHelper.java")

    if not os.path.exists(PROFILE_ACTIVITY):
        print("[peek_online] ProfileActivity.java not found")
        return
    s = _read(PROFILE_ACTIVITY)
    changed = False

    # 1) Скрываем точное время, пока не нажата кнопка
    old = "LocaleController.formatUserStatus(currentAccount, user)"
    new = "(org.telegram.messenger.PeekOnlineHelper.hasPeeked(userId) ? LocaleController.formatUserStatus(currentAccount, user) : org.telegram.messenger.PeekOnlineHelper.recentlyString())"
    if old in s and "PeekOnlineHelper.hasPeeked" not in s:
        s = s.replace(old, new)
        changed = True
        print("[peek_online] status hiding injected")

    # 2) Добавляем пункт меню
    m = re.search(r"menu\.addItem\(R\.id\.menu_\w+|menu\.add\(0, R\.id\.menu_\w+", s)
    if m and "PEEK_MENU_ID," not in s:
        ins = 'menu.add(0, org.telegram.messenger.PeekOnlineHelper.PEEK_MENU_ID, 0, "Подглядеть онлайн");\n        '
        s = s[:m.start()] + ins + s[m.start():]
        changed = True
        print("[peek_online] menu item injected")

    # 3) Обрабатываем нажатие
    ret = None
    if re.search(r"public boolean onMenuItemSelected\(int", s):
        ret = "return true;"
    elif re.search(r"public void onMenuItemSelected\(int", s):
        ret = "return;"
    c = re.search(r"case R\.id\.menu_\w+:", s)
    if c and ret and "PEEK_MENU_ID:" not in s:
        ins = ("case org.telegram.messenger.PeekOnlineHelper.PEEK_MENU_ID:\n"
               "            org.telegram.messenger.PeekOnlineHelper.onPeekClicked(this, userId);\n"
               "            " + ret + "\n            ")
        s = s[:c.start()] + ins + s[c.start():]
        changed = True
        print("[peek_online] click handler injected")

    if changed:
        _write(PROFILE_ACTIVITY, s)
    else:
        print("[peek_online] no changes applied (markers not found or already patched)")
