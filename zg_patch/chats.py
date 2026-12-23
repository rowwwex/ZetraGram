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

def _read(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()

def _write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)

def _build_draw(id_name, avatar_name):
    L = []
    L.append("        try {")
    L.append("            long zgRingTime = org.telegram.zg.ZgUnansweredRingHelper.getLastUnansweredTime(" + id_name + ", org.telegram.messenger.UserConfig.selectedAccount);")
    L.append("            if (zgRingTime > 0 && " + avatar_name + " != null && " + avatar_name + ".getWidth() > 0) {")
    L.append("                float zgCx = " + avatar_name + ".getLeft() + " + avatar_name + ".getWidth() / 2f;")
    L.append("                float zgCy = " + avatar_name + ".getTop() + " + avatar_name + ".getHeight() / 2f;")
    L.append("                float zgR = " + avatar_name + ".getWidth() / 2f + org.telegram.messenger.AndroidUtilities.dp(2);")
    L.append("                android.graphics.Paint zgRing = new android.graphics.Paint(1);")
    L.append("                zgRing.setStyle(android.graphics.Paint.Style.STROKE);")
    L.append("                zgRing.setStrokeWidth(org.telegram.messenger.AndroidUtilities.dp(3));")
    L.append("                zgRing.setColor(0xFFE53935);")
    L.append("                canvas.drawCircle(zgCx, zgCy, zgR, zgRing);")
    L.append("                String zgTxt = org.telegram.zg.ZgUnansweredRingHelper.formatTimeDiff(zgRingTime);")
    L.append("                android.graphics.Paint zgBg = new android.graphics.Paint(1);")
    L.append("                zgBg.setColor(0xFFE53935);")
    L.append("                canvas.drawCircle(zgCx + zgR * 0.75f, zgCy + zgR * 0.75f, org.telegram.messenger.AndroidUtilities.dp(10), zgBg);")
    L.append("                android.graphics.Paint zgTp = new android.graphics.Paint(1);")
    L.append("                zgTp.setColor(0xFFFFFFFF);")
    L.append("                zgTp.setTextSize(org.telegram.messenger.AndroidUtilities.dp(11));")
    L.append("                zgTp.setTextAlign(android.graphics.Paint.Align.CENTER);")
    L.append("                canvas.drawText(zgTxt, zgCx + zgR * 0.75f, zgCy + zgR * 0.75f + org.telegram.messenger.AndroidUtilities.dp(4), zgTp);")
    L.append("            }")
    L.append("        } catch (Throwable ignored) {")
    L.append("        }")
    return "\n".join(L)

def apply():
    _write(HELPER, HELPER_SRC)

    if os.path.exists(DIALOG_CELL):
        s = _read(DIALOG_CELL)
        id_name = None
        for cand in ["currentDialogId", "dialogId"]:
            if re.search(r"\b" + cand + r"\b", s):
                id_name = cand
                break
        avatar_name = None
        for m in re.finditer(r"(BackupImageView|AvatarImage)\s+(\w+)\s*;", s):
            avatar_name = m.group(2)
            break
        marker = "protected void onDraw(Canvas canvas) {"
        if id_name and avatar_name and marker in s and "zgRingTime" not in s:
            s = s.replace(marker, marker + "\n" + _build_draw(id_name, avatar_name), 1)
            _write(DIALOG_CELL, s)
            print("[chats] ring injected with id=" + id_name + " avatar=" + avatar_name)
        else:
            print("[chats] ring skipped: id=", id_name, "avatar=", avatar_name)

    if os.path.exists(SETTINGS):
        s = _read(SETTINGS)
        f1 = "private int bottomShadowRow;" in s
        f2 = "bottomShadowRow = addRow();" in s
        f3 = "} else if (position == otherRow) {" in s
        f4 = 'else if (position == otherRow) cell.setTextAndIcon("Ещё", R.drawable.msg_fave, false);' in s
        if "ringRow" not in s and f1 and f2 and f3 and f4:
            s = s.replace("private int bottomShadowRow;", "private int bottomShadowRow;\n    private int ringRow;", 1)
            s = s.replace("bottomShadowRow = addRow();", "ringRow = addRow(\"zgRing\");\n        bottomShadowRow = addRow();", 1)
            s = s.replace("} else if (position == otherRow) {",
                          "} else if (position == ringRow) {\n            boolean on = !org.telegram.zg.ZgUnansweredRingHelper.isEnabled();\n            org.telegram.zg.ZgUnansweredRingHelper.setEnabled(on);\n            if (view instanceof org.telegram.ui.Cells.TextCheckCell) ((org.telegram.ui.Cells.TextCheckCell) view).setChecked(on);\n        } else if (position == otherRow) {", 1)
            s = s.replace('else if (position == otherRow) cell.setTextAndIcon("Ещё", R.drawable.msg_fave, false);',
                          'else if (position == ringRow) cell.setTextAndCheck("Кольцо неответа", org.telegram.zg.ZgUnansweredRingHelper.isEnabled(), true);\n                else if (position == otherRow) cell.setTextAndIcon("Ещё", R.drawable.msg_fave, false);', 1)
            _write(SETTINGS, s)
            print("[chats] ring toggle added")
        else:
            print("[chats] settings patch skipped:", f1, f2, f3, f4)
