import os

HELPER_PATH = "TMessagesProj/src/main/java/org/telegram/messenger/PeekOnlineHelper.java"
PROFILE_ACTIVITY_PATH = "TMessagesProj/src/main/java/org/telegram/ui/ProfileActivity.java"
CHAT_ACTIVITY_PATH = "TMessagesProj/src/main/java/org/telegram/ui/ChatActivity.java"

HELPER_CODE = '''package org.telegram.messenger;

import android.app.Activity;
import android.widget.Toast;

import org.telegram.tgnet.ConnectionsManager;
import org.telegram.tgnet.RequestDelegate;
import org.telegram.tgnet.TLObject;
import org.telegram.tgnet.TLRPC;
import org.telegram.tgnet.Vector;
import org.telegram.tgnet.tl.TL_account;
import org.telegram.ui.Components.BulletinFactory;
import org.telegram.ui.ActionBar.BaseFragment;

import java.util.ArrayList;
import java.util.HashMap;

public class PeekOnlineHelper {

    public static final int PEEK_MENU_ID = 987654;

    private static final HashMap<Long, String> peekedStatusCache = new HashMap<>();
    private static final HashMap<Long, Long> peekedTimeCache = new HashMap<>();
    private static final long CACHE_TTL_MS = 60_000L;

    public static String getCachedPeekStatus(long userId) {
        Long ts = peekedTimeCache.get(userId);
        if (ts == null || System.currentTimeMillis() - ts > CACHE_TTL_MS) {
            peekedStatusCache.remove(userId);
            peekedTimeCache.remove(userId);
            return null;
        }
        return peekedStatusCache.get(userId);
    }

    public static boolean canPeekUser(TLRPC.User user, int currentAccount) {
        if (user == null || user.bot || user.self || user.support || user.deleted) {
            return false;
        }
        if (UserObject.isService(user.id) || UserObject.isAnonymous(user)) {
            return false;
        }
        return user.status instanceof TLRPC.TL_userStatusRecently
                || user.status instanceof TLRPC.TL_userStatusLastWeek
                || user.status instanceof TLRPC.TL_userStatusLastMonth
                || user.status instanceof TLRPC.TL_userStatusEmpty
                || user.status == null;
    }

    public static void peekUserOnline(final BaseFragment fragment, final int currentAccount, final long userId) {
        if (fragment == null || fragment.getParentActivity() == null) {
            return;
        }
        final MessagesController mc = MessagesController.getInstance(currentAccount);
        final ConnectionsManager cm = ConnectionsManager.getInstance(currentAccount);
        final TLRPC.User targetUser = mc.getUser(userId);
        if (targetUser == null) {
            return;
        }

        showToast(fragment, "Проверяю статус...");

        TL_account.getPrivacy getReq = new TL_account.getPrivacy();
        getReq.key = new TLRPC.TL_inputPrivacyKeyStatusTimestamp();

        cm.sendRequest(getReq, new RequestDelegate() {
            @Override
            public void run(TLObject response, TLRPC.TL_error error) {
                if (error != null || !(response instanceof TL_account.privacyRules)) {
                    AndroidUtilities.runOnUIThread(new Runnable() {
                        @Override
                        public void run() {
                            showToast(fragment, "Не удалось получить настройки приватности");
                        }
                    });
                    return;
                }

                final TL_account.privacyRules currentRules = (TL_account.privacyRules) response;
                final ArrayList<TLRPC.InputPrivacyRule> originalInputRules = convertToInputRules(currentRules.rules, mc);

                ArrayList<TLRPC.InputPrivacyRule> tempRules = new ArrayList<>(originalInputRules);
                TLRPC.TL_inputPrivacyValueAllowUsers allowUserRule = new TLRPC.TL_inputPrivacyValueAllowUsers();
                TLRPC.InputUser inputTarget = mc.getInputUser(targetUser);
                if (inputTarget == null) {
                    return;
                }
                allowUserRule.users.add(inputTarget);
                tempRules.add(0, allowUserRule);

                TL_account.setPrivacy setTempReq = new TL_account.setPrivacy();
                setTempReq.key = new TLRPC.TL_inputPrivacyKeyStatusTimestamp();
                setTempReq.rules = tempRules;

                cm.sendRequest(setTempReq, new RequestDelegate() {
                    @Override
                    public void run(TLObject setResp, TLRPC.TL_error setErr) {
                        if (setErr != null) {
                            AndroidUtilities.runOnUIThread(new Runnable() {
                                @Override
                                public void run() {
                                    showToast(fragment, "Ошибка при временном открытии статуса");
                                }
                            });
                            return;
                        }

                        TLRPC.TL_users_getUsers usersReq = new TLRPC.TL_users_getUsers();
                        usersReq.id.add(mc.getInputUser(targetUser));

                        cm.sendRequest(usersReq, new RequestDelegate() {
                            @Override
                            public void run(final TLObject usersResp, final TLRPC.TL_error usersErr) {
                                restorePrivacy(cm, originalInputRules);

                                AndroidUtilities.runOnUIThread(new Runnable() {
                                    @Override
                                    public void run() {
                                        if (usersErr != null || !(usersResp instanceof Vector)) {
                                            showToast(fragment, "Не удалось получить статус пользователя");
                                            return;
                                        }
                                        Vector vector = (Vector) usersResp;
                                        if (vector.objects.isEmpty() || !(vector.objects.get(0) instanceof TLRPC.User)) {
                                            showToast(fragment, "Пользователь не найден");
                                            return;
                                        }
                                        TLRPC.User updatedUser = (TLRPC.User) vector.objects.get(0);
                                        ArrayList<TLRPC.User> list = new ArrayList<>();
                                        list.add(updatedUser);
                                        mc.putUsers(list, false);

                                        String formatted = formatStatus(currentAccount, updatedUser);
                                        peekedStatusCache.put(userId, formatted);
                                        peekedTimeCache.put(userId, System.currentTimeMillis());

                                        NotificationCenter.getInstance(currentAccount)
                                                .postNotificationName(NotificationCenter.updateInterfaces, MessagesController.UPDATE_MASK_STATUS);

                                        showToast(fragment, UserObject.getFirstName(updatedUser) + ": " + formatted);
                                    }
                                });
                            }
                        });
                    }
                });
            }
        });
    }

    private static void restorePrivacy(ConnectionsManager cm, ArrayList<TLRPC.InputPrivacyRule> originalRules) {
        TL_account.setPrivacy restoreReq = new TL_account.setPrivacy();
        restoreReq.key = new TLRPC.TL_inputPrivacyKeyStatusTimestamp();
        restoreReq.rules = originalRules;
        cm.sendRequest(restoreReq, new RequestDelegate() {
            @Override
            public void run(TLObject response, TLRPC.TL_error error) {
            }
        });
    }

    private static ArrayList<TLRPC.InputPrivacyRule> convertToInputRules(ArrayList<TLRPC.PrivacyRule> rules, MessagesController mc) {
        ArrayList<TLRPC.InputPrivacyRule> result = new ArrayList<>();
        if (rules == null) {
            result.add(new TLRPC.TL_inputPrivacyValueDisallowAll());
            return result;
        }
        for (TLRPC.PrivacyRule rule : rules) {
            if (rule instanceof TLRPC.TL_privacyValueAllowAll) {
                result.add(new TLRPC.TL_inputPrivacyValueAllowAll());
            } else if (rule instanceof TLRPC.TL_privacyValueDisallowAll) {
                result.add(new TLRPC.TL_inputPrivacyValueDisallowAll());
            } else if (rule instanceof TLRPC.TL_privacyValueAllowContacts) {
                result.add(new TLRPC.TL_inputPrivacyValueAllowContacts());
            } else if (rule instanceof TLRPC.TL_privacyValueDisallowContacts) {
                result.add(new TLRPC.TL_inputPrivacyValueDisallowContacts());
            } else if (rule instanceof TLRPC.TL_privacyValueAllowUsers) {
                TLRPC.TL_inputPrivacyValueAllowUsers r = new TLRPC.TL_inputPrivacyValueAllowUsers();
                for (Long uid : ((TLRPC.TL_privacyValueAllowUsers) rule).users) {
                    TLRPC.InputUser iu = mc.getInputUser(uid);
                    if (iu != null) {
                        r.users.add(iu);
                    }
                }
                if (!r.users.isEmpty()) {
                    result.add(r);
                }
            } else if (rule instanceof TLRPC.TL_privacyValueDisallowUsers) {
                TLRPC.TL_inputPrivacyValueDisallowUsers r = new TLRPC.TL_inputPrivacyValueDisallowUsers();
                for (Long uid : ((TLRPC.TL_privacyValueDisallowUsers) rule).users) {
                    TLRPC.InputUser iu = mc.getInputUser(uid);
                    if (iu != null) {
                        r.users.add(iu);
                    }
                }
                if (!r.users.isEmpty()) {
                    result.add(r);
                }
            } else if (rule instanceof TLRPC.TL_privacyValueAllowChatParticipants) {
                TLRPC.TL_inputPrivacyValueAllowChatParticipants r = new TLRPC.TL_inputPrivacyValueAllowChatParticipants();
                r.chats.addAll(((TLRPC.TL_privacyValueAllowChatParticipants) rule).chats);
                result.add(r);
            } else if (rule instanceof TLRPC.TL_privacyValueDisallowChatParticipants) {
                TLRPC.TL_inputPrivacyValueDisallowChatParticipants r = new TLRPC.TL_inputPrivacyValueDisallowChatParticipants();
                r.chats.addAll(((TLRPC.TL_privacyValueDisallowChatParticipants) rule).chats);
                result.add(r);
            }
        }
        if (result.isEmpty()) {
            result.add(new TLRPC.TL_inputPrivacyValueDisallowAll());
        }
        return result;
    }

    public static String formatStatus(int currentAccount, TLRPC.User user) {
        if (user == null || user.status == null) {
            return "статус скрыт";
        }
        if (user.status instanceof TLRPC.TL_userStatusOnline) {
            return "в сети";
        }
        if (user.status instanceof TLRPC.TL_userStatusOffline) {
            return LocaleController.formatUserStatus(currentAccount, user);
        }
        if (user.status instanceof TLRPC.TL_userStatusRecently) {
            return "был(а) недавно (скрыто пользователем)";
        }
        if (user.status instanceof TLRPC.TL_userStatusLastWeek) {
            return "был(а) на этой неделе (скрыто пользователем)";
        }
        if (user.status instanceof TLRPC.TL_userStatusLastMonth) {
            return "был(а) в этом месяце (скрыто пользователем)";
        }
        return LocaleController.formatUserStatus(currentAccount, user);
    }

    private static void showToast(BaseFragment fragment, String text) {
        try {
            if (fragment != null && fragment.getFragmentView() != null) {
                BulletinFactory.of(fragment).createSimpleBulletin(R.raw.info, text).show();
                return;
            }
        } catch (Throwable ignored) {
        }
        try {
            Activity act = fragment != null ? fragment.getParentActivity() : null;
            if (act != null) {
                Toast.makeText(act, text, Toast.LENGTH_SHORT).show();
            }
        } catch (Throwable ignored) {
        }
    }
}
'''

def _safe_patch(path: str, marker: str, snippet: str, before: bool = False) -> bool:
    if not os.path.exists(path):
        print(f"  ! file not found: {path}")
        return False
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    if snippet.strip() in content:
        return True
    if marker not in content:
        print(f"  ! marker not found in {path}: {marker[:40]}")
        return False
    replacement = (snippet + "\n" + marker) if before else (marker + "\n" + snippet)
    content = content.replace(marker, replacement, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return True

def _safe_patch_all(path: str, marker: str, snippet: str, before: bool = False) -> bool:
    if not os.path.exists(path):
        print(f"  ! file not found: {path}")
        return False
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    if snippet.strip() in content:
        return True
    if marker not in content:
        print(f"  ! marker not found in {path}: {marker[:40]}")
        return False
    replacement = (snippet + "\n" + marker) if before else (marker + "\n" + snippet)
    content = content.replace(marker, replacement)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return True

PROFILE_FIELD_SNIPPET = """
    private final static int peek_online_item = org.telegram.messenger.PeekOnlineHelper.PEEK_MENU_ID;
"""

PROFILE_MENU_SNIPPET = """
            if (userId != 0) {
                org.telegram.tgnet.TLRPC.User peekTarget = getMessagesController().getUser(userId);
                if (org.telegram.messenger.PeekOnlineHelper.canPeekUser(peekTarget, currentAccount)) {
                    otherItem.addSubItem(peek_online_item, R.drawable.msg_seen, "Подглядеть онлайн");
                }
            }
"""

PROFILE_MENU_DISPATCH = """
        } else if (id == peek_online_item) {
            if (userId != 0) {
                org.telegram.messenger.PeekOnlineHelper.peekUserOnline(ProfileActivity.this, currentAccount, userId);
            }
"""

CHAT_FIELD_SNIPPET = """
    private final static int peek_online_chat_item = org.telegram.messenger.PeekOnlineHelper.PEEK_MENU_ID;
"""

CHAT_MENU_SNIPPET = """
            if (currentUser != null && org.telegram.messenger.PeekOnlineHelper.canPeekUser(currentUser, currentAccount)) {
                headerItem.lazilyAddSubItem(peek_online_chat_item, R.drawable.msg_seen, "Подглядеть онлайн");
            }
"""

CHAT_MENU_DISPATCH = """
                } else if (id == peek_online_chat_item) {
                    if (currentUser != null) {
                        org.telegram.messenger.PeekOnlineHelper.peekUserOnline(ChatActivity.this, currentAccount, currentUser.id);
                    }
"""

def patch_profile_activity() -> bool:
    ok = True
    ok &= _safe_patch(PROFILE_ACTIVITY_PATH, "private final static int gift_premium = 38;", PROFILE_FIELD_SNIPPET, before=False)
    ok &= _safe_patch_all(PROFILE_ACTIVITY_PATH, "createExtraItems(otherItem);", PROFILE_MENU_SNIPPET, before=False)
    ok &= _safe_patch(PROFILE_ACTIVITY_PATH, "} else if (id == share_contact) {", PROFILE_MENU_DISPATCH, before=True)
    return ok

def patch_chat_activity() -> bool:
    ok = True
    ok &= _safe_patch(CHAT_ACTIVITY_PATH, "private final static int share_contact = 17;", CHAT_FIELD_SNIPPET, before=False)
    ok &= _safe_patch(CHAT_ACTIVITY_PATH, "addContactItem = headerItem.lazilyAddSubItem(share_contact, R.drawable.msg_addcontact, LocaleController.getString(R.string.AddToContacts));", CHAT_MENU_SNIPPET, before=False)
    ok &= _safe_patch(CHAT_ACTIVITY_PATH, "} else if (id == share_contact) {", CHAT_MENU_DISPATCH, before=True)
    return ok

def apply():
    os.makedirs(os.path.dirname(HELPER_PATH), exist_ok=True)
    with open(HELPER_PATH, "w", encoding="utf-8") as f:
        f.write(HELPER_CODE)
    print("  + created PeekOnlineHelper.java")

    if patch_profile_activity():
        print("  + patched ProfileActivity.java")
    else:
        print("  ! ProfileActivity.java patch skipped/partial")

    if patch_chat_activity():
        print("  + patched ChatActivity.java")
    else:
        print("  ! ChatActivity.java patch skipped/partial")
