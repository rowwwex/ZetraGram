# zg_patch/chats.py
# Патч DialogCell.java и экрана настроек чатов ZetraGram
# Стиль: чистый нативный exteraless, без MD3

import os
import re

PATCH_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_ROOT = os.path.abspath(os.path.join(PATCH_DIR, "..", "TMessagesProj", "src", "main", "java"))

DIALOG_CELL_PATH = os.path.join(SRC_ROOT, "org", "telegram", "ui", "Cells", "DialogCell.java")
CHAT_SETTINGS_PATH = os.path.join(SRC_ROOT, "org", "telegram", "ui", "ZetraSettings", "ChatsSettingsActivity.java")
ZETRA_CONFIG_PATH = os.path.join(SRC_ROOT, "org", "telegram", "ZetraConfig.java")


# ---------------------------------------------------------------------------
# Утилиты
# ---------------------------------------------------------------------------

def _read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _write(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def _patch_once(src, marker, insert, after=True):
    """Вставляет `insert` после (или до) первого вхождения `marker`."""
    idx = src.find(marker)
    if idx == -1:
        raise RuntimeError(f"Marker not found: {marker[:60]}...")
    if after:
        idx += len(marker)
    return src[:idx] + "\n" + insert + "\n" + src[idx:]


def _replace_once(src, old, new):
    if old not in src:
        raise RuntimeError(f"Fragment not found for replacement:\n{old[:80]}...")
    return src.replace(old, new, 1)


# ---------------------------------------------------------------------------
# 1. Патч DialogCell.java
# ---------------------------------------------------------------------------

# --- 1.1. Новые поля и Paint-объекты
FIELDS_BLOCK = """
    // ---- ZetraGram v4: unread highlight / ring / timer ----
    private boolean zetraUnread;
    private long zetraUnreadSince; // timestamp самого старого непрочитанного входящего
    private final android.graphics.Paint zetraTintPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
    private final android.graphics.Paint zetraRingPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
    private final android.graphics.Paint zetraTimerBgPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
    private final android.graphics.Paint zetraTimerTextPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
    private final android.graphics.RectF zetraTintRect = new android.graphics.RectF();
    private final android.graphics.RectF zetraTimerRect = new android.graphics.RectF();
    private final android.graphics.Rect zetraTextBounds = new android.graphics.Rect();
    private String zetraTimerLabel;
    private static final float ZETRA_RING_STROKE_DP = 1.8f;
    private static final float ZETRA_TINT_ALPHA_DEF = 0.10f; // 10% по умолчанию
"""

# --- 1.2. Инициализация Paint-ов в конструкторе (после super(context))
INIT_BLOCK = """
        // ---- ZetraGram v4: init paints ----
        zetraRingPaint.setStyle(android.graphics.Paint.Style.STROKE);
        zetraRingPaint.setStrokeWidth(ZETRA_RING_STROKE_DP * org.telegram.messenger.AndroidUtilities.density);
        zetraTimerTextPaint.setTextSize(11f * org.telegram.messenger.AndroidUtilities.density);
        zetraTimerTextPaint.setTypeface(android.graphics.Typeface.create(android.graphics.Typeface.DEFAULT, android.graphics.Typeface.BOLD));
        zetraTimerTextPaint.setTextAlign(android.graphics.Paint.Align.CENTER);
"""

# --- 1.3. Обновление состояния в setDialog (перед return / в конце метода)
BIND_BLOCK = """
        // ---- ZetraGram v4: unread state ----
        final boolean zetraWasUnread = zetraUnread;
        zetraUnread = dialog != null && dialog.getUnreadCount() > 0;
        if (zetraUnread) {
            // timestamp самого старого непрочитанного входящего — берём из диалога
            // (в Telegram это обычно getLastMessageDate() для входящих; используем безопасный fallback)
            long ts = dialog.getDialogMessage() != null ? dialog.getDialogMessage().date : 0;
            if (ts > 0 && (zetraUnreadSince == 0 || ts < zetraUnreadSince)) {
                zetraUnreadSince = ts;
            }
            zetraTimerLabel = zetraFormatDuration((int) ((System.currentTimeMillis() / 1000L) - zetraUnreadSince));
        } else {
            zetraUnreadSince = 0;
            zetraTimerLabel = null;
        }

        // мягкий тинт акцентным цветом темы (5..15%, по умолчанию 10%)
        int accent = org.telegram.ui.ActionBar.Theme.getColor(org.telegram.ui.ActionBar.Theme.getKey().equals("dark")
                ? org.telegram.ui.ActionBar.Theme.key_chat_messagePanelSendIcon : "windowBackgroundWhiteBlueText");
        float alpha = org.telegram.messenger.SharedConfig.zetraUnreadTintAlpha > 0f
                ? org.telegram.messenger.SharedConfig.zetraUnreadTintAlpha : ZETRA_TINT_ALPHA_DEF;
        zetraTintPaint.setColor(accent);
        zetraTintPaint.setAlpha((int) (255f * alpha));
        zetraRingPaint.setColor(accent);
        zetraTimerBgPaint.setColor(accent);
        zetraTimerBgPaint.setAlpha(230);
        zetraTimerTextPaint.setColor(org.telegram.ui.ActionBar.Theme.getColor("windowBackgroundWhite"));

        if (zetraWasUnread != zetraUnread) {
            invalidate();
        }
"""

# --- 1.4. Хелпер форматирования длительности (в конец класса)
HELPER_BLOCK = """
    // ---- ZetraGram v4: timer formatter ----
    private static String zetraFormatDuration(int seconds) {
        if (seconds < 60) return seconds + "с";
        if (seconds < 3600) return (seconds / 60) + "м";
        if (seconds < 86400) return (seconds / 3600) + "ч";
        return (seconds / 86400) + "д";
    }
"""

# --- 1.5. Рисование в onDraw — в самом начале метода (до super/onDraw содержимого)
DRAW_BLOCK = """
        // ---- ZetraGram v4: draw unread tint / ring / timer ----
        if (zetraUnread) {
            final boolean tintOn = org.telegram.messenger.SharedConfig.zetraUnreadHighlight;
            final boolean ringOn = org.telegram.messenger.SharedConfig.zetraUnreadRing;
            final boolean timerOn = org.telegram.messenger.SharedConfig.zetraUnreadTimer;

            if (tintOn) {
                zetraTintRect.set(0f, 0f, getMeasuredWidth(), getMeasuredHeight());
                canvas.drawRoundRect(zetraTintRect,
                        org.telegram.messenger.AndroidUtilities.dp(12),
                        org.telegram.messenger.AndroidUtilities.dp(12),
                        zetraTintPaint);
            }

            if (ringOn || timerOn) {
                // координаты аватарки — берём из поля avatarsImageView (стандартное для DialogCell)
                float ax = avatarsImageView.getX() + avatarsImageView.getMeasuredWidth() * 0.5f;
                float ay = avatarsImageView.getY() + avatarsImageView.getMeasuredHeight() * 0.5f;
                float r  = avatarsImageView.getMeasuredWidth() * 0.5f - ZETRA_RING_STROKE_DP * 0.5f;

                if (ringOn) {
                    canvas.drawCircle(ax, ay, r, zetraRingPaint);
                }

                if (timerOn && zetraTimerLabel != null) {
                    zetraTimerTextPaint.getTextBounds(zetraTimerLabel, 0, zetraTimerLabel.length(), zetraTextBounds);
                    float tw = zetraTextBounds.width() + org.telegram.messenger.AndroidUtilities.dp(10);
                    float th = zetraTextBounds.height() + org.telegram.messenger.AndroidUtilities.dp(5);
                    float cx = ax;
                    float cy = ay + r - org.telegram.messenger.AndroidUtilities.dp(2); // перекрываем нижнюю границу
                    zetraTimerRect.set(cx - tw * 0.5f, cy - th * 0.5f, cx + tw * 0.5f, cy + th * 0.5f);
                    canvas.drawRoundRect(zetraTimerRect,
                            org.telegram.messenger.AndroidUtilities.dp(8),
                            org.telegram.messenger.AndroidUtilities.dp(8),
                            zetraTimerBgPaint);
                    canvas.drawText(zetraTimerLabel, cx, cy + zetraTextBounds.height() * 0.35f, zetraTimerTextPaint);
                }
            }
        }
"""


def patch_dialog_cell():
    src = _read(DIALOG_CELL_PATH)

    # 1) поля — после объявления других полей класса (ищем первый метод)
    first_method = re.search(r"\n\s+(public|private|protected)\s+\w+.*\(", src)
    if not first_method:
        raise RuntimeError("Cannot locate first method in DialogCell.java")
    src = src[:first_method.start()] + FIELDS_BLOCK + src[first_method.start():]

    # 2) инициализация Paint — после super(context) в конструкторе
    ctor_super = re.search(r"super\s*\(\s*context\s*\)\s*;", src)
    if not ctor_super:
        raise RuntimeError("Cannot locate super(context) in DialogCell.java")
    src = src[:ctor_super.end()] + INIT_BLOCK + src[ctor_super.end():]

    # 3) bind — в конце setDialog(...) перед закрывающей скобкой метода.
    #    Ищем "public void setDialog" и идём до парной закрывающей скобки.
    m = re.search(r"public\s+void\s+setDialog\s*\(", src)
    if not m:
        raise RuntimeError("Cannot locate setDialog in DialogCell.java")
    start = m.start()
    depth = 0
    i = src.index("(", start)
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
    # вставляем перед последней "}" метода
    src = src[:i] + BIND_BLOCK + src[i:]

    # 4) onDraw — в самом начале метода onDraw(Canvas)
    m = re.search(r"protected\s+void\s+onDraw\s*\(\s*android\.graphics\.Canvas\s+\w+\s*\)", src)
    if not m:
        m = re.search(r"protected\s+void\s+onDraw\s*\(\s*Canvas\s+\w+\s*\)", src)
    if not m:
        raise RuntimeError("Cannot locate onDraw in DialogCell.java")
    brace = src.index("{", m.end())
    src = src[:brace + 1] + DRAW_BLOCK + src[brace + 1:]

    # 5) хелпер — перед последней "}" класса
    last_brace = src.rindex("}")
    src = src[:last_brace] + HELPER_BLOCK + src[last_brace:]

    _write(DIALOG_CELL_PATH, src)


# ---------------------------------------------------------------------------
# 2. Патч SharedConfig — добавляем флаги настроек
# ---------------------------------------------------------------------------

CONFIG_FLAGS = """
    // ---- ZetraGram v4: chats UI flags ----
    public static boolean zetraUnreadHighlight = true;
    public static boolean zetraUnreadRing      = true;
    public static boolean zetraUnreadTimer     = true;
    public static float   zetraUnreadTintAlpha = 0.10f;
"""


def patch_shared_config():
    src = _read(ZETRA_CONFIG_PATH)
    marker = re.search(r"public\s+static\s+class\s+SharedConfig", src)
    if not marker:
        raise RuntimeError("SharedConfig class not found")
    brace = src.index("{", marker.end())
    if "zetraUnreadHighlight" in src:
        return  # уже пропатчено
    src = src[:brace + 1] + CONFIG_FLAGS + src[brace + 1:]
    _write(ZETRA_CONFIG_PATH, src)


# ---------------------------------------------------------------------------
# 3. Патч экрана настроек чатов — три нативных переключателя
# ---------------------------------------------------------------------------

SETTINGS_SWITCHES = """
        // ---- ZetraGram v4: unread UI switches (native exteraless style) ----
        {
            org.telegram.ui.Cells.TextCheckCell highlightCell = new org.telegram.ui.Cells.TextCheckCell(getParentActivity());
            highlightCell.setTextAndCheck(
                    org.telegram.messenger.LocaleController.getString("ZetraUnreadHighlight",
                            org.telegram.messenger.R.string.ZetraUnreadHighlight),
                    org.telegram.messenger.SharedConfig.zetraUnreadHighlight, false);
            highlightCell.setOnClickListener(v -> {
                org.telegram.messenger.SharedConfig.zetraUnreadHighlight = !org.telegram.messenger.SharedConfig.zetraUnreadHighlight;
                highlightCell.setChecked(org.telegram.messenger.SharedConfig.zetraUnreadHighlight);
                org.telegram.messenger.SharedConfig.saveConfig();
            });
            listView.addView(highlightCell);
        }
        {
            org.telegram.ui.Cells.TextCheckCell ringCell = new org.telegram.ui.Cells.TextCheckCell(getParentActivity());
            ringCell.setTextAndCheck(
                    org.telegram.messenger.LocaleController.getString("ZetraUnreadRing",
                            org.telegram.messenger.R.string.ZetraUnreadRing),
                    org.telegram.messenger.SharedConfig.zetraUnreadRing, false);
            ringCell.setOnClickListener(v -> {
                org.telegram.messenger.SharedConfig.zetraUnreadRing = !org.telegram.messenger.SharedConfig.zetraUnreadRing;
                ringCell.setChecked(org.telegram.messenger.SharedConfig.zetraUnreadRing);
                org.telegram.messenger.SharedConfig.saveConfig();
            });
            listView.addView(ringCell);
        }
        {
            org.telegram.ui.Cells.TextCheckCell timerCell = new org.telegram.ui.Cells.TextCheckCell(getParentActivity());
            timerCell.setTextAndCheck(
                    org.telegram.messenger.LocaleController.getString("ZetraUnreadTimer",
                            org.telegram.messenger.R.string.ZetraUnreadTimer),
                    org.telegram.messenger.SharedConfig.zetraUnreadTimer, false);
            timerCell.setOnClickListener(v -> {
                org.telegram.messenger.SharedConfig.zetraUnreadTimer = !org.telegram.messenger.SharedConfig.zetraUnreadTimer;
                timerCell.setChecked(org.telegram.messenger.SharedConfig.zetraUnreadTimer);
                org.telegram.messenger.SharedConfig.saveConfig();
            });
            listView.addView(timerCell);
        }
"""


def patch_chat_settings():
    src = _read(CHAT_SETTINGS_PATH)
    # Ищем метод onCreateView / createView и вставляем переключатели
    # перед финальным return listView (или return fragmentView).
    marker = re.search(r"return\s+(listView|fragmentView)\s*;", src)
    if not marker:
        raise RuntimeError("Cannot locate return in ChatsSettingsActivity")
    src = src[:marker.start()] + SETTINGS_SWITCHES + src[marker.start():]
    _write(CHAT_SETTINGS_PATH, src)


# ---------------------------------------------------------------------------
# 4. Публичный API
# ---------------------------------------------------------------------------

def apply():
    patch_shared_config()
    patch_dialog_cell()
    patch_chat_settings()
