import os

SETTINGS_PATH = "TMessagesProj/src/main/java/app/exteraless/settings/OpenExteraSettingsActivity.java"

def apply():
    if not os.path.exists(SETTINGS_PATH):
        raise FileNotFoundError(SETTINGS_PATH)
    with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
        src = f.read()

    if "private int themesRow;" not in src:
        marker = "    private int appearanceRow;"
        if marker not in src:
            raise RuntimeError("Appearance row declaration not found")
        src = src.replace(marker, marker + "\n    private int themesRow;", 1)

    if 'themesRow = addRow("themes");' not in src:
        marker = '        appearanceRow = addRow("appearance");'
        if marker not in src:
            raise RuntimeError("Appearance row initialization not found")
        src = src.replace(marker, marker + '\n        themesRow = addRow("themes");', 1)

    if "position == themesRow" not in src:
        marker = '        } else if (position == chatsRow) {'
        if marker not in src:
            raise RuntimeError("Chats row click handler not found")
        src = src.replace(marker, '        } else if (position == themesRow) {\n            presentFragment(new org.telegram.ui.ThemeActivity(org.telegram.ui.ThemeActivity.THEME_TYPE_BASIC));\n' + marker, 1)

    if 'cell.setTextAndIcon("Темы", R.drawable.msg_theme, true);' not in src:
        marker = '                    } else if (position == chatsRow) {'
        if marker not in src:
            raise RuntimeError("Chats row binding not found")
        src = src.replace(marker, '                    } else if (position == themesRow) {\n                        cell.setTextAndIcon("Темы", R.drawable.msg_theme, true);\n' + marker, 1)

    with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
        f.write(src)
    print("[themes] Added the real Telegram themes screen to OpenExtera settings")
