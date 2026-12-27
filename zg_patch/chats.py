# zg_patch/chats.py
# Патч DialogCell.java и SharedConfig.java для индикации непрочитанных чатов ZetraGram

import os
import re

PATCH_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_ROOT = os.path.abspath(os.path.join(PATCH_DIR, "..", "TMessagesProj", "src", "main", "java"))

DIALOG_CELL_PATH = os.path.join(SRC_ROOT, "org", "telegram", "ui", "Cells", "DialogCell.java")
SHARED_CONFIG_PATH = os.path.join(SRC_ROOT, "org", "telegram", "messenger", "SharedConfig.java")


def _read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _write(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


# ---------------------------------------------------------------------------
# 1. Патч DialogCell.java
# ---------------------------------------------------------------------------

FIELDS_BLOCK = """
    // ---- ZetraGram v4: unread highlight / ring / timer ----
    private boolean zetraUnread;
    private long zetraUnreadSince;
    private final android.graphics.Paint zetraTintPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
    private final android.graphics.Paint zetraRingPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
    private final android.graphics.Paint zetraTimerBgPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
    private final android.graphics.Paint zetraTimerTextPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
    private final android.graphics.RectF zetraTintRect = new android.graphics.RectF();
    private final android.graphics.RectF zetraTimerRect = new android.graphics.RectF();
    private final android.graphics.Rect zetraTextBounds = new android.graphics.Rect();
    private String zetraTimerLabel;
    private static final float ZETRA_RING_STROKE_DP = 1.8f;
    private static final float ZETRA_TINT_ALPHA_DEF = 0.10f;
"""

INIT_BLOCK = """
        // ---- ZetraGram v4: init paints ----
        zetraRingPaint.setStyle(android.graphics.Paint.Style.STROKE);
        zetraRingPaint.setStrokeWidth(ZETRA_RING_STROKE_DP * org.telegram.messenger.AndroidUtilities.density);
        zetraTimerTextPaint.setTextSize(10f * org.telegram.messenger.AndroidUtilities.density);
        zetraTimerTextPaint.setTypeface(android.graphics.Typeface.create(android.graphics.Typeface.DEFAULT, android.graphics.Typeface.BOLD));
        zetraTimerTextPaint.setTextAlign(android.graphics.Paint.Align.CENTER);
"""

BIND_BLOCK = """
        // ---- ZetraGram v4: unread state ----
        final boolean zetraWasUnread = zetraUnread;
        zetraUnread = unreadCount > 0;
        if (zetraUnread) {
            long ts = message != null && message.messageOwner != null ? message.messageOwner.date : 0;
            if (ts > 0 && (zetraUnreadSince == 0 || ts < zetraUnreadSince)) {
                zetraUnreadSince = ts;
            }
            if (zetraUnreadSince > 0) {
                int diff = (int) ((System.currentTimeMillis() / 1000L) - zetraUnreadSince);
                zetraTimerLabel = diff > 0 ? zetraFormatDuration(diff) : null;
            } else {
                zetraTimerLabel = null;
            }
        } else {
            zetraUnreadSince = 0;
            zetraTimerLabel = null;
        }

        int accent = org.telegram.ui.ActionBar.Theme.getColor(org.telegram.ui.ActionBar.Theme.key_chats_unreadCounter);
        float alpha = org.telegram.messenger.SharedConfig.zetraUnreadTintAlpha > 0f
                ? org.telegram.messenger.SharedConfig.zetraUnreadTintAlpha : ZETRA_TINT_ALPHA_DEF;
        zetraTintPaint.setColor(accent);
        zetraTintPaint.setAlpha((int) (255f * alpha));
        zetraRingPaint.setColor(accent);
        zetraTimerBgPaint.setColor(accent);
        zetraTimerBgPaint.setAlpha(235);
        zetraTimerTextPaint.setColor(org.telegram.ui.ActionBar.Theme.getColor(org.telegram.ui.ActionBar.Theme.key_chats_unreadCounterText));

        if (zetraWasUnread != zetraUnread) {
            invalidate();
        }
"""

HELPER_BLOCK = """
    // ---- ZetraGram v4: timer formatter ----
    private static String zetraFormatDuration(int seconds) {
        if (seconds < 60) return seconds + "с";
        if (seconds < 3600) return (seconds / 60) + "м";
        if (seconds < 86400) return (seconds / 3600) + "ч";
        return (seconds / 86400) + "д";
    }
"""

DRAW_BLOCK = """
        // ---- ZetraGram v4: draw unread tint / ring / timer ----
        if (zetraUnread) {
            final boolean tintOn = org.telegram.messenger.SharedConfig.zetraUnreadHighlight;
            final boolean ringOn = org.telegram.messenger.SharedConfig.zetraUnreadRing;
            final boolean timerOn = org.telegram.messenger.SharedConfig.zetraUnreadTimer;

            if (tintOn) {
                zetraTintRect.set(0f, 0f, getMeasuredWidth(), getMeasuredHeight());
                canvas.drawRoundRect(zetraTintRect,
                        org.telegram.messenger.AndroidUtilities.dp(10),
                        org.telegram.messenger.AndroidUtilities.dp(10),
                        zetraTintPaint);
            }

            if ((ringOn || timerOn) && avatarImage != null) {
                float ax = avatarImage.getCenterX();
                float ay = avatarImage.getCenterY();
                float r = avatarImage.getImageWidth() * 0.5f + org.telegram.messenger.AndroidUtilities.dp(1.5f);

                if (ringOn) {
                    canvas.drawCircle(ax, ay, r, zetraRingPaint);
                }

                if (timerOn && zetraTimerLabel != null) {
                    zetraTimerTextPaint.getTextBounds(zetraTimerLabel, 0, zetraTimerLabel.length(), zetraTextBounds);
                    float tw = zetraTextBounds.width() + org.telegram.messenger.AndroidUtilities.dp(9);
                    float th = zetraTextBounds.height() + org.telegram.messenger.AndroidUtilities.dp(4);
                    float cx = ax;
                    float cy = ay + r - org.telegram.messenger.AndroidUtilities.dp(1);
                    zetraTimerRect.set(cx - tw * 0.5f, cy - th * 0.5f, cx + tw * 0.5f, cy + th * 0.5f);
                    canvas.drawRoundRect(zetraTimerRect,
                            org.telegram.messenger.AndroidUtilities.dp(7),
                            org.telegram.messenger.AndroidUtilities.dp(7),
                            zetraTimerBgPaint);
                    canvas.drawText(zetraTimerLabel, cx, cy + zetraTextBounds.height() * 0.35f, zetraTimerTextPaint);
                }
            }
        }
"""


def patch_dialog_cell():
    if not os.path.exists(DIALOG_CELL_PATH):
        print(f"[chats] DialogCell.java not found at {DIALOG_CELL_PATH}, skipping...")
        return

    src = _read(DIALOG_CELL_PATH)
    if "zetraUnreadHighlight" in src:
        print("[chats] DialogCell.java already patched")
        return

    class_header = re.search(r"public\s+class\s+DialogCell\b[^{]*\{", src)
    if not class_header:
        print("[chats] Cannot locate class DialogCell, skipping...")
        return
    src = src[:class_header.end()] + FIELDS_BLOCK + src[class_header.end():]

    ctor_super = re.search(r"super\s*\(\s*context\s*\)\s*;", src)
    if ctor_super:
        src = src[:ctor_super.end()] + INIT_BLOCK + src[ctor_super.end():]

    m = re.search(r"public\s+void\s+update\s*\(\s*int\s+\w+\s*\)", src)
    if m:
        start = m.start()
        depth = 0
        i = src.index("{", start)
        opened = False
        while i < len(src):
            c = src[i]
            if c == "{":
                depth += 1
                opened = True
            elif c == "}":
                depth -= 1
                if opened and depth == 0:
                    break
            i += 1
        src = src[:i] + BIND_BLOCK + src[i:]

    m_draw = re.search(r"protected\s+void\s+onDraw\s*\(\s*(?:android\.graphics\.)?Canvas\s+\w+\s*\)", src)
    if m_draw:
        brace = src.index("{", m_draw.end())
        depth = 0
        opened = False
        i = brace
        while i < len(src):
            c = src[i]
            if c == "{":
                depth += 1
                opened = True
            elif c == "}":
                depth -= 1
                if opened and depth == 0:
                    break
            i += 1
        src = src[:i] + DRAW_BLOCK + src[i:]

    last_brace = src.rindex("}")
    src = src[:last_brace] + HELPER_BLOCK + src[last_brace:]

    _write(DIALOG_CELL_PATH, src)
    print("[chats] DialogCell.java patched successfully")


# ---------------------------------------------------------------------------
# 2. Патч SharedConfig.java
# ---------------------------------------------------------------------------

CONFIG_FLAGS = """
    // ---- ZetraGram v4: chats UI flags ----
    public static boolean zetraUnreadHighlight = true;
    public static boolean zetraUnreadRing      = true;
    public static boolean zetraUnreadTimer     = true;
    public static float   zetraUnreadTintAlpha = 0.10f;
"""


def patch_shared_config():
    if not os.path.exists(SHARED_CONFIG_PATH):
        print(f"[chats] SharedConfig.java not found at {SHARED_CONFIG_PATH}, skipping...")
        return

    src = _read(SHARED_CONFIG_PATH)
    if "zetraUnreadHighlight" in src:
        print("[chats] SharedConfig.java already patched")
        return

    marker = re.search(r"public\s+class\s+SharedConfig", src)
    if not marker:
        print("[chats] SharedConfig class header not found, skipping...")
        return

    brace = src.index("{", marker.end())
    src = src[:brace + 1] + CONFIG_FLAGS + src[brace + 1:]
    _write(SHARED_CONFIG_PATH, src)
    print("[chats] SharedConfig.java patched successfully")


# ---------------------------------------------------------------------------
# 3. Публичный API
# ---------------------------------------------------------------------------

def apply():
    patch_shared_config()
    patch_dialog_cell()
