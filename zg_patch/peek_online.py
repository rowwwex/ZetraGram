# -*- coding: utf-8 -*-
"""
ZetraGram v4 — peek_online patch
Функция «Подглядеть онлайн» (Peek Online) для Telegram Android 13.3.1
(exteraless / ZetraGram). Нативный стиль, без Material Design 3.
"""

import os
import re
import sys

# Базовая директория исходников Telegram
TG_SRC = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "TMessagesProj", "src", "main", "java"
)

PEEK_HELPER_PKG = "org.telegram.messenger"
PEEK_HELPER_PATH = os.path.join(TG_SRC, PEEK_HELPER_PKG.replace(".", os.sep), "PeekOnlineHelper.java")

PROFILE_ACTIVITY_PATH = os.path.join(
    TG_SRC, "org", "telegram", "ui", "ProfileActivity.java"
)
CHAT_ACTIVITY_PATH = os.path.join(
    TG_SRC, "org", "telegram", "ui", "ChatActivity.java"
)


# ---------------------------------------------------------------------------
# Вспомогательные утилиты
# ---------------------------------------------------------------------------

def _safe_write(path: str, content: str) -> bool:
    """Безопасная запись файла: создаёт директории, не роняет сборку."""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"[peek_online] ! write failed {path}: {e}")
        return False


def _safe_patch(path: str, marker: str, snippet: str, before: bool = False) -> bool:
    """Вставляет snippet рядом с marker (для объявлений классов — строго после открывающей '{')."""
    if not os.path.exists(path):
        print(f"[peek_online] ! file not found: {path}")
        return False
    try:
        with open(path, "r", encoding="utf-8") as f:
            src = f.read()
        if snippet.strip() in src:
            return True
        idx = src.find(marker)
        if idx == -1:
            print(f"[peek_online] ! marker not found in {path}")
            return False
        if marker.startswith("public class "):
            brace_idx = src.find("{", idx)
            if brace_idx == -1:
                return False
            insert_pos = brace_idx + 1
            new_src = src[:insert_pos] + "\n" + snippet + "\n" + src[insert_pos:]
        elif before:
            new_src = src[:idx] + snippet + "\n" + src[idx:]
        else:
            end_idx = idx + len(marker)
            new_src = src[:end_idx] + "\n" + snippet + "\n" + src[end_idx:]
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_src)
        return True
    except Exception as e:
        print(f"[peek_online] ! patch failed {path}: {e}")
        return False


# ---------------------------------------------------------------------------
# Java-исходник PeekOnlineHelper
# ---------------------------------------------------------------------------

PEEK_HELPER_JAVA = r"""// ZetraGram v4 — Peek Online helper (exteraless / ZetraGram)
// Нативный стиль, без Material Design 3.
package org.telegram.messenger;

import android.os.Handler;
import android.os.Looper;

import org.telegram.tgnet.ConnectionsManager;
import org.telegram.tgnet.TLObject;
import org.telegram.tgnet.TLRPC;
import org.telegram.messenger.ContactsController;
import org.telegram.messenger.LocaleController;
import org.telegram.ui.Components.BulletinFactory;

import java.util.ArrayList;
import java.util.concurrent.ConcurrentHashMap;

public class PeekOnlineHelper {

    private static final String TAG = "ZG_PeekOnline";
    private static final long PEEK_DELAY_MS = 700L;

    // Локальный кэш «подсмотренных» статусов.
    private static final ConcurrentHashMap<Long, TLRPC.UserStatus> peekedCache = new ConcurrentHashMap<>();

    // Состояние процесса «подглядывания» для каждого userId.
    private static final ConcurrentHashMap<Long, Boolean> inProgress = new ConcurrentHashMap<>();

    public static ConcurrentHashMap<Long, TLRPC.UserStatus> getCache() {
        return peekedCache;
    }

    public static boolean isInProgress(long userId) {
        return inProgress.containsKey(userId);
    }

    /**
     * Возвращает отформатированный «подсмотренный» статус, если он есть в кэше.
     * Иначе — null.
     */
    public static String getCachedStatusText(long userId) {
        TLRPC.UserStatus status = peekedCache.get(userId);
        if (status == null) return null;
        try {
            return LocaleController.formatUserStatus(userId, status);
        } catch (Throwable t) {
            FileLog.e(t);
            return null;
        }
    }

    /**
     * Проверяет, что у текущего пользователя скрыт статус последнего посещения
     * (правило PRIVACY_RULES_TYPE_LASTSEEN != «Все»).
     */
    public static boolean isOwnLastSeenHidden() {
        try {
            ContactsController cc = ContactsController.getInstance();
            ArrayList<TLRPC.PrivacyRule> rules = cc.getPrivacyRules(ContactsController.PRIVACY_RULES_TYPE_LASTSEEN);
            if (rules == null || rules.isEmpty()) return false;
            // Если среди правил нет «разрешить всем» — статус скрыт.
            for (TLRPC.PrivacyRule rule : rules) {
                if (rule instanceof TLRPC.TL_privacyValueAllowAll) {
                    return false;
                }
            }
            return true;
        } catch (Throwable t) {
            FileLog.e(t);
            return false;
        }
    }

    /**
     * Проверяет, что у собеседника статус отображается как «был(а) недавно».
     */
    public static boolean isPartnerStatusRecently(long userId) {
        try {
            TLRPC.User user = MessagesController.getInstance().getUser(userId);
            if (user == null || user.status == null) return false;
            return user.status instanceof TLRPC.TL_userStatusRecently;
        } catch (Throwable t) {
            FileLog.e(t);
            return false;
        }
    }

    /**
     * Условие показа пункта «Подглядеть онлайн» в меню.
     */
    public static boolean canPeek(long userId) {
        return userId > 0
                && isOwnLastSeenHidden()
                && isPartnerStatusRecently(userId)
                && !isInProgress(userId);
    }

    /**
     * Основная логика «подглядывания»:
     * 1) сохраняем текущие правила приватности;
     * 2) временно разрешаем собеседнику видеть наш онлайн;
     * 3) через ~700 мс запрашиваем его статус через users.getUsers;
     * 4) кладём статус в локальный кэш;
     * 5) восстанавливаем исходные правила;
     * 6) показываем Bulletin с результатом.
     */
    public static void peekOnline(final long userId, final Runnable onDone) {
        if (userId <= 0 || inProgress.containsKey(userId)) return;
        inProgress.put(userId, Boolean.TRUE);

        try {
            final ContactsController cc = ContactsController.getInstance();
            final ArrayList<TLRPC.PrivacyRule> savedRules =
                    cc.getPrivacyRules(ContactsController.PRIVACY_RULES_TYPE_LASTSEEN);

            // --- Шаг 1: временно разрешаем собеседнику видеть наш статус ---
            TLRPC.TL_account_setPrivacy setPrivacyReq = new TLRPC.TL_account_setPrivacy();
            setPrivacyReq.key = new TLRPC.TL_inputPrivacyKeyStatusTimestamp();
            TLRPC.TL_inputPrivacyValueAllowUsers allowUsers = new TLRPC.TL_inputPrivacyValueAllowUsers();
            TLRPC.TL_inputUser inputUser = new TLRPC.TL_inputUser();
            inputUser.user_id = userId;
            // user_access_hash оставим 0 — сервер примет по user_id для уже известного контакта.
            inputUser.access_hash = 0;
            allowUsers.users.add(inputUser);
            setPrivacyReq.rules.add(allowUsers);

            ConnectionsManager.getInstance(UserConfig.selectedAccount).sendRequest(setPrivacyReq, new ConnectionsManager.RequestDelegate() {
                @Override
                public void run(TLObject response, TLRPC.TL_error error) {
                    if (error != null) {
                        FileLog.w("[ZG_PeekOnline] setPrivacy allow failed, code=" + error.code);
                        finishPeek(userId, savedRules, null);
                        return;
                    }
                    // --- Шаг 2: ждём ~700 мс и запрашиваем статус ---
                    new Handler(Looper.getMainLooper()).postDelayed(new Runnable() {
                        @Override
                        public void run() {
                            fetchStatus(userId, savedRules, onDone);
                        }
                    }, PEEK_DELAY_MS);
                }
            }, ConnectionsManager.RequestFlagInvokeAfter, 0, ConnectionsManager.DEFAULT_DATACENTER_ID, true);
        } catch (Throwable t) {
            FileLog.e(t);
            finishPeek(userId, null, null);
        }
    }

    private static void fetchStatus(final long userId,
                                    final ArrayList<TLRPC.PrivacyRule> savedRules,
                                    final Runnable onDone) {
        try {
            TLRPC.TL_users_getUsers getUsersReq = new TLRPC.TL_users_getUsers();
            TLRPC.TL_inputUser inputUser = new TLRPC.TL_inputUser();
            inputUser.user_id = userId;
            inputUser.access_hash = 0;
            getUsersReq.id.add(inputUser);

            ConnectionsManager.getInstance(UserConfig.selectedAccount).sendRequest(getUsersReq, new ConnectionsManager.RequestDelegate() {
                @Override
                public void run(TLObject response, TLRPC.TL_error error) {
                    TLRPC.UserStatus captured = null;
                    if (error == null && response instanceof TLRPC.TL_users_users) {
                        TLRPC.TL_users_users usersResp = (TLRPC.TL_users_users) response;
                        if (!usersResp.users.isEmpty()) {
                            TLRPC.User u = (TLRPC.User) usersResp.users.get(0);
                            if (u != null && u.status != null) {
                                captured = u.status;
                                peekedCache.put(userId, captured);
                                // Обновим локального юзера, чтобы UI перерисовался.
                                TLRPC.User local = MessagesController.getInstance().getUser(userId);
                                if (local != null) {
                                    local.status = captured;
                                    MessagesController.getInstance().updateUser(local);
                                }
                            }
                        }
                    }
                    // --- Шаг 3: восстанавливаем исходные правила ---
                    finishPeek(userId, savedRules, captured);
                    if (onDone != null) {
                        AndroidUtilities.runOnUIThread(onDone);
                    }
                }
            }, ConnectionsManager.RequestFlagInvokeAfter, 0, ConnectionsManager.DEFAULT_DATACENTER_ID, true);
        } catch (Throwable t) {
            FileLog.e(t);
            finishPeek(userId, savedRules, null);
        }
    }

    private static void finishPeek(final long userId,
                                   final ArrayList<TLRPC.PrivacyRule> savedRules,
                                   final TLRPC.UserStatus captured) {
        try {
            if (savedRules != null) {
                TLRPC.TL_account_setPrivacy restoreReq = new TLRPC.TL_account_setPrivacy();
                restoreReq.key = new TLRPC.TL_inputPrivacyKeyStatusTimestamp();
                restoreReq.rules = savedRules;
                ConnectionsManager.getInstance(UserConfig.selectedAccount).sendRequest(restoreReq, null,
                        ConnectionsManager.RequestFlagInvokeAfter, 0, ConnectionsManager.DEFAULT_DATACENTER_ID, true);
            }
        } catch (Throwable t) {
            FileLog.e(t);
        } finally {
            inProgress.remove(userId);
        }

        AndroidUtilities.runOnUIThread(new Runnable() {
            @Override
            public void run() {
                try {
                    String text;
                    if (captured instanceof TLRPC.TL_userStatusOnline) {
                        text = LocaleController.getString("ZG_PeekOnlineResult", R.string.ZG_PeekOnlineResult);
                        if (text == null || text.isEmpty()) text = "Онлайн подсмотрен: в сети";
                    } else if (captured instanceof TLRPC.TL_userStatusOffline) {
                        TLRPC.TL_userStatusOffline off = (TLRPC.TL_userStatusOffline) captured;
                        String ago = LocaleController.formatUserStatus(userId, captured);
                        text = "Онлайн подсмотрен: " + (ago != null ? ago : "не в сети");
                    } else {
                        text = "Онлайн подсмотрен: статус не получен";
                    }
                    BulletinFactory.Delegate delegate = BulletinFactory.getTgUIUtilsDelegate();
                    if (delegate != null) {
                        delegate.showBulletin(BulletinFactory.simpleTextBulletin(
                                delegate.getParentActivity(), text));
                    }
                } catch (Throwable t) {
                    FileLog.e(t);
                }
            }
        });
    }
}
"""


# ---------------------------------------------------------------------------
# Патчи ProfileActivity и ChatActivity
# ---------------------------------------------------------------------------

PROFILE_MENU_SNIPPET = """
            // --- ZetraGram v4: Peek Online menu item ---
            if (PeekOnlineHelper.canPeek(userId)) {
                menu.add(0, peekOnlineMenuId, 0, "Подглядеть онлайн")
                    .setShowAsAction(MenuItem.SHOW_AS_ACTION_NEVER);
            }
            // --- /ZetraGram v4 ---
"""

PROFILE_MENU_DISPATCH = """
            // --- ZetraGram v4: Peek Online dispatch ---
            if (itemId == peekOnlineMenuId) {
                final long peekUid = userId;
                PeekOnlineHelper.peekOnline(peekUid, new Runnable() {
                    @Override public void run() {
                        updateSubtitle();
                    }
                });
                return true;
            }
            // --- /ZetraGram v4 ---
"""

PROFILE_SUBTITLE_SNIPPET = """
            // --- ZetraGram v4: peeked status override ---
            String peeked = PeekOnlineHelper.getCachedStatusText(userId);
            if (peeked != null) {
                subtitleTextView.setText(peeked);
                return;
            }
            // --- /ZetraGram v4 ---
"""

PROFILE_FIELD_SNIPPET = """
    // --- ZetraGram v4: Peek Online ---
    private static final int peekOnlineMenuId = 0x7A000001;
    // --- /ZetraGram v4 ---
"""

CHAT_MENU_SNIPPET = """
            // --- ZetraGram v4: Peek Online in chat menu ---
            long chatUserId = getDialogId().getPeerId();
            if (PeekOnlineHelper.canPeek(chatUserId)) {
                menu.add(0, peekOnlineMenuIdChat, 0, "Подглядеть онлайн")
                    .setShowAsAction(MenuItem.SHOW_AS_ACTION_NEVER);
            }
            // --- /ZetraGram v4 ---
"""

CHAT_MENU_DISPATCH = """
            // --- ZetraGram v4: Peek Online dispatch in chat ---
            if (itemId == peekOnlineMenuIdChat) {
                final long peekUid = getDialogId().getPeerId();
                PeekOnlineHelper.peekOnline(peekUid, new Runnable() {
                    @Override public void run() {
                        updateSubtitle();
                    }
                });
                return true;
            }
            // --- /ZetraGram v4 ---
"""

CHAT_FIELD_SNIPPET = """
    // --- ZetraGram v4: Peek Online ---
    private static final int peekOnlineMenuIdChat = 0x7A000002;
    // --- /ZetraGram v4 ---
"""


# ---------------------------------------------------------------------------
# Маркеры вставки (адаптируются под exteraless / ZetraGram)
# ---------------------------------------------------------------------------

def _patch_profile_activity() -> bool:
    if not os.path.exists(PROFILE_ACTIVITY_PATH):
        print("[peek_online] ! ProfileActivity.java not found, skipping")
        return False

    ok = True
    # Поле с ID пункта меню — ищем объявление класса.
    ok &= _safe_patch(
        PROFILE_ACTIVITY_PATH,
        "public class ProfileActivity",
        PROFILE_FIELD_SNIPPET,
        before=False,
    )
    # Пункт меню — ищем создание menu в createMenu / onCreateOptionsMenu.
    ok &= _safe_patch(
        PROFILE_ACTIVITY_PATH,
        "menu.add(0, share_contact",
        PROFILE_MENU_SNIPPET,
        before=True,
    )
    # Обработка onOptionsItemSelected
    ok &= _safe_patch(
        PROFILE_ACTIVITY_PATH,
        "if (itemId == share_contact)",
        PROFILE_MENU_DISPATCH,
        before=True,
    )
    # Подмена субтайтла — ищем обновление subtitle.
    ok &= _safe_patch(
        PROFILE_ACTIVITY_PATH,
        "subtitleTextView.setText",
        PROFILE_SUBTITLE_SNIPPET,
        before=True,
    )
    return ok


def _patch_chat_activity() -> bool:
    if not os.path.exists(CHAT_ACTIVITY_PATH):
        print("[peek_online] ! ChatActivity.java not found, skipping")
        return False

    ok = True
    ok &= _safe_patch(
        CHAT_ACTIVITY_PATH,
        "public class ChatActivity",
        CHAT_FIELD_SNIPPET,
        before=False,
    )
    ok &= _safe_patch(
        CHAT_ACTIVITY_PATH,
        "menu.add(0, clear_history",
        CHAT_MENU_SNIPPET,
        before=True,
    )
    ok &= _safe_patch(
        CHAT_ACTIVITY_PATH,
        "if (itemId == clear_history)",
        CHAT_MENU_DISPATCH,
        before=True,
    )
    return ok


# ---------------------------------------------------------------------------
# Точка входа патча
# ---------------------------------------------------------------------------

def apply() -> None:
    print("[peek_online] Applying Peek Online patch...")

    # 1) Записываем Java-класс хелпера.
    if _safe_write(PEEK_HELPER_PATH, PEEK_HELPER_JAVA):
        print("[peek_online]   + PeekOnlineHelper.java written")
    else:
        print("[peek_online]   ! PeekOnlineHelper.java write failed")

    # 2) Патчим ProfileActivity.
    if _patch_profile_activity():
        print("[peek_online]   + ProfileActivity.java patched")
    else:
        print("[peek_online]   ! ProfileActivity.java patch skipped/partial")

    # 3) Патчим ChatActivity.
    if _patch_chat_activity():
        print("[peek_online]   + ChatActivity.java patched")
    else:
        print("[peek_online]   ! ChatActivity.java patch skipped/partial")

    print("[peek_online] Peek Online patch applied.")
