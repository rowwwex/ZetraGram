import os
import re

SRC = "TMessagesProj/src/main/java"
HELPER = os.path.join(SRC, "org/telegram/zg/ZgUnansweredRingHelper.java")
DIALOG_CELL = os.path.join(SRC, "org/telegram/ui/Cells/DialogCell.java")
SETTINGS = os.path.join(SRC, "app/exteraless/settings/OpenExteraSettingsActivity.java")

HELPER_JAVA = r'''package org.telegram.zg;

import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.DialogObject;
import org.telegram.messenger.MessageObject;
import org.telegram.messenger.MessagesController;
import org.telegram.tgnet.TLRPC;

public class ZgUnansweredRingHelper {
    public static android.content.SharedPreferences prefs() {
        return ApplicationLoader.applicationContext.getSharedPreferences("zgconfig", 0);
    }

    /** 0 = off, 1..72 hours without reply */
    public static int getHours() {
        return prefs().getInt("zg_unanswered_ring_hours", 0);
    }

    public static void setHours(int h) {
        if (h < 0) h = 0;
        if (h > 72) h = 72;
        prefs().edit().putInt("zg_unanswered_ring_hours", h).apply();
    }

    public static boolean isEnabled() {
        return getHours() > 0;
    }

    public static void setEnabled(boolean on) {
        if (!on) setHours(0);
        else if (getHours() <= 0) setHours(12);
    }

    public static long getLastUnansweredTime(long dialogId, int account) {
        int hours = getHours();
        if (hours <= 0 || dialogId == 0) return 0;
        if (DialogObject.isChatDialog(dialogId)) return 0;
        MessagesController mc = MessagesController.getInstance(account);
        TLRPC.Dialog dialog = mc.getDialog(dialogId);
        if (dialog == null) return 0;
        if (dialog.unread_count > 0) return 0;
        MessageObject msg = null;
        try {
            Object raw = mc.dialogMessage.get(dialogId);
            if (raw instanceof MessageObject) {
                msg = (MessageObject) raw;
            } else if (raw instanceof java.util.ArrayList) {
                java.util.ArrayList list = (java.util.ArrayList) raw;
                if (!list.isEmpty() && list.get(0) instanceof MessageObject) {
                    msg = (MessageObject) list.get(0);
                }
            }
        } catch (Throwable ignored) {}
        if (msg == null || msg.messageOwner == null) return 0;
        if (!msg.isOut()) return 0;
        if (msg.isSending() || msg.isSendError()) return 0;
        long date = msg.messageOwner.date;
        if (date <= 0) return 0;
        long age = System.currentTimeMillis() / 1000L - date;
        if (age < (long) hours * 3600L) return 0;
        return date;
    }

    public static String formatTimeDiff(long date) {
        if (date == 0) return "";
        long diff = System.currentTimeMillis() / 1000 - date;
        if (diff < 60) return diff + "с";
        if (diff < 3600) return (diff / 60) + "м";
        if (diff < 86400) return (diff / 3600) + "ч";
        return (diff / 86400) + "д";
    }

    public static String hoursLabel() {
        int h = getHours();
        if (h <= 0) return "Выкл";
        return h + " ч";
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


def _build_draw(id_name, avatar_name):
    return f"""
            long zgRingTime = org.telegram.zg.ZgUnansweredRingHelper.getLastUnansweredTime({id_name}, org.telegram.messenger.UserConfig.selectedAccount);
            if (zgRingTime > 0 && {avatar_name} != null && {avatar_name}.getWidth() > 0) {{
                float zgCx = {avatar_name}.getX() + {avatar_name}.getMeasuredWidth() / 2f;
                float zgCy = {avatar_name}.getY() + {avatar_name}.getMeasuredHeight() / 2f;
                float zgR = Math.min({avatar_name}.getMeasuredWidth(), {avatar_name}.getMeasuredHeight()) / 2f + org.telegram.messenger.AndroidUtilities.dp(2);
                android.graphics.Paint zgRing = new android.graphics.Paint(1);
                zgRing.setStyle(android.graphics.Paint.Style.STROKE);
                zgRing.setStrokeWidth(org.telegram.messenger.AndroidUtilities.dp(3));
                zgRing.setColor(0xFFE53935);
                canvas.drawCircle(zgCx, zgCy, zgR, zgRing);
                String zgTxt = org.telegram.zg.ZgUnansweredRingHelper.formatTimeDiff(zgRingTime);
                if (zgTxt != null && zgTxt.length() > 0) {{
                    android.graphics.Paint zgTp = new android.graphics.Paint(1);
                    zgTp.setColor(0xFFE53935);
                    zgTp.setTextSize(org.telegram.messenger.AndroidUtilities.dp(10));
                    zgTp.setTextAlign(android.graphics.Paint.Align.CENTER);
                    canvas.drawText(zgTxt, zgCx, zgCy + zgR + org.telegram.messenger.AndroidUtilities.dp(12), zgTp);
                }}
            }}
"""


def apply():
    os.makedirs(os.path.dirname(HELPER), exist_ok=True)
    _write(HELPER, HELPER_JAVA)
    print("[chats] ZgUnansweredRingHelper written (hours 0-72)")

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
        if id_name and avatar_name and marker in s:
            if "zgRingTime" not in s:
                s = s.replace(marker, marker + "\n" + _build_draw(id_name, avatar_name), 1)
                _write(DIALOG_CELL, s)
                print("[chats] ring injected id=" + id_name + " avatar=" + avatar_name)
            else:
                print("[chats] ring already in DialogCell")
        else:
            print("[chats] ring skipped: id=", id_name, "avatar=", avatar_name)

    if os.path.exists(SETTINGS):
        s = _read(SETTINGS)
        for old in [
            """} else if (position == ringRow) {
            org.telegram.zg.ZgUnansweredRingHelper.setEnabled(!org.telegram.zg.ZgUnansweredRingHelper.isEnabled());
            if (listAdapter != null) org.telegram.messenger.AndroidUtilities.runOnUIThread(() -> listAdapter.notifyDataSetChanged());
        }""",
            """} else if (position == ringRow) {
            org.telegram.zg.ZgUnansweredRingHelper.setEnabled(!org.telegram.zg.ZgUnansweredRingHelper.isEnabled());
            if (listAdapter != null) {
                AndroidUtilities.runOnUIThread(() -> {
                    try { listAdapter.notifyDataSetChanged(); } catch (Throwable ignored) {}
                });
            }
        }""",
        ]:
            if old in s:
                s = s.replace(old, "} else if (position == ringRow) {\n            showRingHoursSlider();\n        }", 1)

        s = s.replace(
            'cell.setTextAndValue("Кольцо неответа", org.telegram.zg.ZgUnansweredRingHelper.isEnabled() ? "Вкл" : "Выкл", true);',
            'cell.setTextAndValue("Кольцо неответа", org.telegram.zg.ZgUnansweredRingHelper.hoursLabel(), true);',
        )
        s = s.replace(
            'cell.setTextAndValue("Кольцо неответа", org.telegram.zg.ZgUnansweredRingHelper.isEnabled() ? "Вкл" : "Выкл", false);',
            'cell.setTextAndValue("Кольцо неответа", org.telegram.zg.ZgUnansweredRingHelper.hoursLabel(), true);',
        )

        if "showRingHoursSlider" not in s and "class OpenExteraSettingsActivity" in s:
            method = r'''
    private void showRingHoursSlider() {
        if (getParentActivity() == null) return;
        android.widget.LinearLayout wrap = new android.widget.LinearLayout(getParentActivity());
        wrap.setOrientation(android.widget.LinearLayout.VERTICAL);
        int pad = AndroidUtilities.dp(20);
        wrap.setPadding(pad, pad, pad, 0);
        android.widget.TextView label = new android.widget.TextView(getParentActivity());
        int cur = org.telegram.zg.ZgUnansweredRingHelper.getHours();
        label.setText(cur <= 0 ? "Выкл" : ("Через " + cur + " ч без ответа"));
        label.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
        label.setTextSize(16);
        wrap.addView(label);
        android.widget.SeekBar sb = new android.widget.SeekBar(getParentActivity());
        sb.setMax(72);
        sb.setProgress(cur);
        sb.setOnSeekBarChangeListener(new android.widget.SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(android.widget.SeekBar seekBar, int progress, boolean fromUser) {
                label.setText(progress <= 0 ? "Выкл" : ("Через " + progress + " ч без ответа"));
            }
            @Override public void onStartTrackingTouch(android.widget.SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(android.widget.SeekBar seekBar) {}
        });
        wrap.addView(sb, new android.widget.LinearLayout.LayoutParams(-1, -2));
        new org.telegram.ui.ActionBar.AlertDialog.Builder(getParentActivity())
            .setTitle("Кольцо неответа")
            .setView(wrap)
            .setPositiveButton("Готово", (d, w) -> {
                org.telegram.zg.ZgUnansweredRingHelper.setHours(sb.getProgress());
                if (listAdapter != null) AndroidUtilities.runOnUIThread(() -> {
                    try { listAdapter.notifyDataSetChanged(); } catch (Throwable ignored) {}
                });
            })
            .setNegativeButton("Отмена", null)
            .show();
    }

'''
            if "private void openLink(String url)" in s:
                s = s.replace("    private void openLink(String url) {", method + "    private void openLink(String url) {", 1)
            elif "    private void open(" in s:
                s = s.replace("    private void open(", method + "    private void open(", 1)
            else:
                idx = s.rfind("\n}")
                if idx > 0:
                    s = s[:idx] + "\n" + method + s[idx:]

        _write(SETTINGS, s)
        print("[chats] settings ring slider patched")
