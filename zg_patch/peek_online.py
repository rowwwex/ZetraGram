# -*- coding: utf-8 -*-
"""
ZetraGram v4 — peek_online patch
Функция «Подглядеть онлайн» (Peek Online) для Telegram Android 13.3.1
"""

import os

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


def _safe_write(path: str, content: str) -> bool:
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"[peek_online] ! write failed {path}: {e}")
        return False


def _safe_patch(path: str, marker: str, snippet: str, before: bool = False) -> bool:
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


PEEK_HELPER_JAVA = r"""// ZetraGram v4 — Peek Online helper
package org.telegram.messenger;

import android.os.Handler;
import android.os.Looper;

import org.telegram.tgnet.ConnectionsManager;
import org.telegram.tgnet.RequestDelegate;
import org.telegram.tgnet.TLObject;
import org.telegram.tgnet.TLRPC;
import org.telegram.tgnet.Vector;
import org.telegram.tgnet.tl.TL_account;
import org.telegram.ui.Components.BulletinFactory;

import java.util.ArrayList;
import java.util.concurrent.ConcurrentHashMap;

public class PeekOnlineHelper {

    private static final long PEEK_DELAY_MS = 700L;

    private static final ConcurrentHashMap<Long, TLRPC.UserStatus> peekedCache = new ConcurrentHashMap<>();
    private static final ConcurrentHashMap<Long, Boolean> inProgress = new ConcurrentHashMap<>();

    public static ConcurrentHashMap<Long, TLRPC.UserStatus> getCache() {
        return peekedCache;
    }

    public static boolean isInProgress(long userId) {
        return inProgress.containsKey(userId);
    }

    public static String getCachedStatusText(long userId) {
        TLRPC.UserStatus status = peekedCache.get(userId);
        if (status == null) return null;
        try {
            TLRPC.User fakeUser = new TLRPC.TL_user();
            fakeUser.id = userId;
            fakeUser.status = status;
            return LocaleController.formatUserStatus(UserConfig.selectedAccount, fakeUser);
        } catch (Throwable t) {
            FileLog.e(t);
            return null;
        }
    }

    public static boolean isOwnLastSeenHidden() {
        try {
            ContactsController cc = ContactsController.getInstance(UserConfig.selectedAccount);
            ArrayList<TLRPC.PrivacyRule> rules = cc.getPrivacyRules(ContactsController.PRIVACY_RULES_TYPE_LASTSEEN);
            if (rules == null || rules.isEmpty()) return false;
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

    public static boolean isPartnerStatusRecently(long userId) {
        try {
            TLRPC.User user = MessagesController.getInstance(UserConfig.selectedAccount).getUser(userId);
            if (user == null || user.status == null) return false;
            return user.status instanceof TLRPC.TL_userStatusRecently;
        } catch (Throwable t) {
            FileLog.e(t);
            return false;
        }
    }

    public static boolean canPeek(long userId) {
        return userId > 0
                && isOwnLastSeenHidden()
                && isPartnerStatusRecently(userId)
                && !isInProgress(userId);
    }

    public static void peekOnline(final long userId, final Runnable onDone) {
        if (userId <= 0 || inProgress.containsKey(userId)) return;
        inProgress.put(userId, Boolean.TRUE);
        final int account = UserConfig.selectedAccount;

        try {
            final ContactsController cc = ContactsController.getInstance(account);
            final ArrayList<TLRPC.PrivacyRule> savedRules =
                    cc.getPrivacyRules(ContactsController.PRIVACY_RULES_TYPE_LASTSEEN);

            TL_account.setPrivacy setPrivacyReq = new TL_account.setPrivacy();
            setPrivacyReq.key = new TLRPC.TL_inputPrivacyKeyStatusTimestamp();
            TLRPC.TL_inputPrivacyValueAllowUsers allowUsers = new TLRPC.TL_inputPrivacyValueAllowUsers();
            TLRPC.TL_inputUser inputUser = new TLRPC.TL_inputUser();
            inputUser.user_id = userId;
            inputUser.access_hash = 0;
            allowUsers.users.add(inputUser);
            setPrivacyReq.rules.add(allowUsers);

            ConnectionsManager.getInstance(account).sendRequest(setPrivacyReq, new RequestDelegate() {
                @Override
                public void run(TLObject response, TLRPC.TL_error error) {
                    if (error != null) {
                        FileLog.w("[ZG_PeekOnline] setPrivacy allow failed, code=" + error.code);
                        finishPeek(account, userId, savedRules, null);
                        return;
                    }
                    new Handler(Looper.getMainLooper()).postDelayed(new Runnable() {
                        @Override
                        public void run() {
                            fetchStatus(account, userId, savedRules, onDone);
                        }
                    }, PEEK_DELAY_MS);
                }
            });
        } catch (Throwable t) {
            FileLog.e(t);
            finishPeek(account, userId, null, null);
        }
    }

    private static void fetchStatus(final int account,
                                    final long userId,
                                    final ArrayList<TLRPC.PrivacyRule> savedRules,
                                    final Runnable onDone) {
        try {
            TLRPC.TL_users_getUsers getUsersReq = new TLRPC.TL_users_getUsers();
            TLRPC.TL_inputUser inputUser = new TLRPC.TL_inputUser();
            inputUser.user_id = userId;
            inputUser.access_hash = 0;
            getUsersReq.id.add(inputUser);

            ConnectionsManager.getInstance(account).sendRequest(getUsersReq, new RequestDelegate() {
                @Override
                public void run(TLObject response, TLRPC.TL_error error) {
                    TLRPC.UserStatus captured = null;
                    if (error == null && response instanceof Vector) {
                        Vector vec = (Vector) response;
                        if (!vec.objects.isEmpty() && vec.objects.get(0) instanceof TLRPC.User) {
                            TLRPC.User u = (TLRPC.User) vec.objects.get(0);
                            if (u.status != null) {
                                captured = u.status;
                                peekedCache.put(userId, captured);
                                TLRPC.User local = MessagesController.getInstance(account).getUser(userId);
                                if (local != null) {
                                    local.status = captured;
                                    MessagesController.getInstance(account).putUser(local, false);
                                }
                            }
                        }
                    }
                    finishPeek(account, userId, savedRules, captured);
                    if (onDone != null) {
                        AndroidUtilities.runOnUIThread(onDone);
                    }
                }
            });
        } catch (Throwable t) {
            FileLog.e(t);
            finishPeek(account, userId, savedRules, null);
        }
    }

    private static void finishPeek(final int account,
                                   final long userId,
                                   final ArrayList<TLRPC.PrivacyRule> savedRules,
                                   final TLRPC.UserStatus captured) {
        try {
            if (savedRules != null) {
                TL_account.setPrivacy restoreReq = new TL_account.setPrivacy();
                restoreReq.key = new TLRPC.TL_inputPrivacyKeyStatusTimestamp();
                for (TLRPC.PrivacyRule rule : savedRules) {
                    if (rule instanceof TLRPC.TL_privacyValueAllowAll) {
                        restoreReq.rules.add(new TLRPC.TL_inputPrivacyValueAllowAll());
                    } else if (rule instanceof TLRPC.TL_privacyValueAllowContacts) {
                        restoreReq.rules.add(new TLRPC.TL_inputPrivacyValueAllowContacts());
                    } else if (rule instanceof TLRPC.TL_privacyValueDisallowAll) {
                        restoreReq.rules.add(new TLRPC.TL_inputPrivacyValueDisallowAll());
                    } else if (rule instanceof TLRPC.TL_privacyValueDisallowContacts) {
                        restoreReq.rules.add(new TLRPC.TL_inputPrivacyValueDisallowContacts());
                    }
                }
                if (restoreReq.rules.isEmpty()) {
                    restoreReq.rules.add(new TLRPC.TL_inputPrivacyValueDisallowAll());
                }
                ConnectionsManager.getInstance(account).sendRequest(restoreReq, null);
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
                        text = "Онлайн подсмотрен: в сети";
                    } else if (captured instanceof TLRPC.TL_userStatusOffline) {
                        TLRPC.User fakeUser = new TLRPC.TL_user();
                        fakeUser.id = userId;
                        fakeUser.status = captured;
                        String ago = LocaleController.formatUserStatus(account, fakeUser);
                        text = "Онлайн подсмотрен: " + (ago != null ? ago : "не в сети");
                    } else {
                        text = "Онлайн подсмотрен: статус не получен";
                    }
                    BulletinFactory.global().createSimpleBulletin(R.raw.contact_check, text).show();
                } catch (Throwable t) {
                    FileLog.e(t);
                }
            }
        });
    }
}
"""

PROFILE_MENU_SNIPPET = """
            if (PeekOnlineHelper.canPeek(userId)) {
                menu.add(0, peekOnlineMenuId, 0, "Подглядеть онлайн")
                    .setShowAsAction(MenuItem.SHOW_AS_ACTION_NEVER);
            }
"""

PROFILE_MENU_DISPATCH = """
            if (itemId == peekOnlineMenuId) {
                final long peekUid = userId;
                PeekOnlineHelper.peekOnline(peekUid, new Runnable() {
                    @Override public void run() {
                        updateSubtitle();
                    }
                });
                return true;
            }
"""

PROFILE_SUBTITLE_SNIPPET = """
            String peeked = PeekOnlineHelper.getCachedStatusText(userId);
            if (peeked != null) {
                subtitleTextView.setText(peeked);
                return;
            }
"""

PROFILE_FIELD_SNIPPET = """
    private static final int peekOnlineMenuId = 0x7A000001;
"""

CHAT_MENU_SNIPPET = """
            long chatUserId = getDialogId();
            if (PeekOnlineHelper.canPeek(chatUserId)) {
                menu.add(0, peekOnlineMenuIdChat, 0, "Подглядеть онлайн")
                    .setShowAsAction(MenuItem.SHOW_AS_ACTION_NEVER);
            }
"""

CHAT_MENU_DISPATCH = """
            if (itemId == peekOnlineMenuIdChat) {
                final long peekUid = getDialogId();
                PeekOnlineHelper.peekOnline(peekUid, new Runnable() {
                    @Override public void run() {
                        updateSubtitle();
                    }
                });
                return true;
            }
"""

CHAT_FIELD_SNIPPET = """
    private static final int peekOnlineMenuIdChat = 0x7A000002;
"""


def _patch_profile_activity() -> bool:
    if not os.path.exists(PROFILE_ACTIVITY_PATH):
        print("[peek_online] ! ProfileActivity.java not found, skipping")
        return False

    ok = True
    ok &= _safe_patch(PROFILE_ACTIVITY_PATH, "public class ProfileActivity", PROFILE_FIELD_SNIPPET, before=False)
    ok &= _safe_patch(PROFILE_ACTIVITY_PATH, "menu.add(0, share_contact", PROFILE_MENU_SNIPPET, before=True)
    ok &= _safe_patch(PROFILE_ACTIVITY_PATH, "if (itemId == share_contact)", PROFILE_MENU_DISPATCH, before=True)
    ok &= _safe_patch(PROFILE_ACTIVITY_PATH, "subtitleTextView.setText", PROFILE_SUBTITLE_SNIPPET, before=True)
    return ok


def _patch_chat_activity() -> bool:
    if not os.path.exists(CHAT_ACTIVITY_PATH):
        print("[peek_online] ! ChatActivity.java not found, skipping")
        return False

    ok = True
    ok &= _safe_patch(CHAT_ACTIVITY_PATH, "public class ChatActivity", CHAT_FIELD_SNIPPET, before=False)
    ok &= _safe_patch(CHAT_ACTIVITY_PATH, "menu.add(0, clear_history", CHAT_MENU_SNIPPET, before=True)
    ok &= _safe_patch(CHAT_ACTIVITY_PATH, "if (itemId == clear_history)", CHAT_MENU_DISPATCH, before=True)
    return ok


def apply() -> None:
    print("[peek_online] Applying Peek Online patch...")

    if _safe_write(PEEK_HELPER_PATH, PEEK_HELPER_JAVA):
        print("[peek_online]   + PeekOnlineHelper.java written")
    else:
        print("[peek_online]   ! PeekOnlineHelper.java write failed")

    if _patch_profile_activity():
        print("[peek_online]   + ProfileActivity.java patched")
    else:
        print("[peek_online]   ! ProfileActivity.java patch skipped/partial")

    if _patch_chat_activity():
        print("[peek_online]   + ChatActivity.java patched")
    else:
        print("[peek_online]   ! ChatActivity.java patch skipped/partial")

    print("[peek_online] Peek Online patch applied.")
