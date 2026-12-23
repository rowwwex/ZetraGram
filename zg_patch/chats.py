import os
import re

SRC = "TMessagesProj/src/main/java"
HELPER = os.path.join(SRC, "org/telegram/zg/ZgUnansweredRingHelper.java")
DIALOG_CELL = os.path.join(SRC, "org/telegram/ui/Cells/DialogCell.java")
SETTINGS = os.path.join(SRC, "app/exteraless/settings/OpenExteraSettingsActivity.java")

HELPER_SRC = "\n".join([
    "package org.telegram.zg;",
    "",
    "public class ZgUnansweredRingHelper {",
    "    public static android.content.SharedPreferences prefs() {",
    "        return org.telegram.messenger.ApplicationLoader.applicationContext.getSharedPreferences(\"zgconfig\", 0);",
    "    }",
    "",
    "    public static boolean isEnabled() {",
    "        return prefs().getBoolean(\"zg_unanswered_ring\", false);",
    "    }",
    "",
    "    public static void setEnabled(boolean on) {",
    "        prefs().edit().putBoolean(\"zg_unanswered_ring\", on).apply();",
    "    }",
    "",
    "    public static long getLastUnansweredTime(long dialogId, int account) {",
    "        if (!isEnabled() || dialogId == 0) return 0;",
    "        if (org.telegram.messenger.DialogObject.isChatDialogId(dialogId)) return 0;",
    "        org.telegram.tgnet.TLRPC.Dialog dialog = org.telegram.messenger.MessagesController.getInstance(account).getDialog(dialogId);",
    "        if (dialog == null) return 0;",
    "        if (dialog.unread_count > 0 && dialog.last_message_date > 0) return dialog.last_message_date;",
    "        return 0;",
    "    }",
    "",
    "    public static String formatTimeDiff(long date) {",
    "        if (date == 0) return \"\";",
    "        long diff = System.currentTimeMillis() / 1000 - date;",
    "        if (diff < 60) return diff + \"с\";",
    "        if (diff < 3600) return (diff / 60) + \"м\";",
    "        if (diff < 86400) return (diff / 3600) + \"ч\";",
    "        return (diff / 86400) + \"д\";",
    "    }",
    "}",
    "",
])

DRAW_SRC = "\n".join([
    "        try {",
    "            long zgRingTime = org.telegram.zg.ZgUnansweredRingHelper.getLastUnansweredTime(dialogId, org.telegram.messenger.UserConfig.selectedAccount);",
    "            if (zgRingTime > 0 && avatarImage != null && avatarImage.getWidth() > 0) {",
    "                float zgCx = avatarImage.getLeft() + avatarImage.getWidth() / 2f;",
    "                float zgCy = avatarImage.getTop() + avatarImage.getHeight() / 2f;",
    "                float zgR = avatarImage.getWidth() / 2f + org.telegram.messenger.AndroidUtilities.dp(2);",
    "                android.graphics.Paint zgRing = new android.graphics.Paint(1);",
    "                zgRing.setStyle(android.graphics.Paint.Style.STROKE);",
    "                zgRing.setStrokeWidth(org.telegram.messenger.AndroidUtilities.dp(3));",
    "                zgRing.setColor(0xFFE53935);",
    "                canvas.drawCircle(zgCx, zgCy, zgR, zgRing);",
    "                String zgTxt = org.telegram.zg.ZgUnansweredRingHelper.formatTimeDiff(zgRingTime);",
    "                android.graphics.Paint zgBg = new android.graphics.Paint(1);",
    "                zgBg.setColor(0xFFE53935);",
    "                canvas.drawCircle(zgCx + zgR * 0.75f, zgCy + zgR * 0.75f, org.telegram.messenger.AndroidUtilities.dp(10), zgBg);",
    "                android.graphics.Paint zgTp = new android.graphics.Paint(1);",
    "                zgTp.setColor(0xFFFFFFFF);",
    "                zgTp.setTextSize(org.telegram.messenger.AndroidUtilities.dp(11));",
    "                zgTp.setTextAlign(android.graphics.Paint.Align.CENTER);",
    "                canvas.drawText(zgTxt, zgCx + zgR * 0.75f, zgCy + zgR * 0.75f + org.telegram.messenger.AndroidUtilities.dp(4), zgTp);",
    "            }",
    "        } catch (Throwable ignored) {",
    "        }",
])

def _read(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()

def _write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)

def apply():
    _write(HELPER, HELPER_SRC)

    if os.path.exists(DIALOG_CELL):
        s = _read(DIALOG_CELL)
        marker = "protected void onDraw(Canvas canvas) {"
        if marker in s and "zgRingTime" not in s:
            s = s.replace(marker, marker + "\n" + DRAW_SRC, 1)
            _write(DIALOG_CELL, s)
            print("[chats] DialogCell ring injected")
        else:
            print("[chats] DialogCell marker not found or already patched")

    if os.path.exists(SETTINGS):
        s = _read(SETTINGS)
        if "ringRow" not in s:
            s = s.replace("private int bottomShadowRow;", "private int bottomShadowRow;\n    private int ringRow;", 1)
            s = s.replace("bottomShadowRow = addRow();", "ringRow = addRow(\"zgRing\");\n        bottomShadowRow = addRow();", 1)
            s = s.replace("} else if (position == otherRow) {",
                          "} else if (position == ringRow) {\n            boolean on = !org.telegram.zg.ZgUnansweredRingHelper.isEnabled();\n            org.telegram.zg.ZgUnansweredRingHelper.setEnabled(on);\n            if (view instanceof org.telegram.ui.Cells.TextCheckCell) ((org.telegram.ui.Cells.TextCheckCell) view).setChecked(on);\n        } else if (position == otherRow) {", 1)
            s = s.replace("else if (position == otherRow) cell.setTextAndIcon(\"Ещё\", R.drawable.msg_fave, false);",
                          "else if (position == ringRow) cell.setTextAndCheck(\"Кольцо неответа\", org.telegram.zg.ZgUnansweredRingHelper.isEnabled(), true);\n                else if (position == otherRow) cell.setTextAndIcon(\"Ещё\", R.drawable.msg_fave, false);", 1)
            _write(SETTINGS, s)
            print("[chats] ring toggle added to settings")
        else:
            print("[chats] ring toggle already exists")
