import os
import re
import hashlib

def patch_file(path, fn):
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            txt = f.read()
        new_txt = fn(txt)
        if new_txt != txt:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_txt)

def apply():
    _patch_github_updater_repo()
    raw_ids = os.environ.get("ADMIN_IDS", "")
    id_hashes = []
    for x in raw_ids.split(","):
        x = x.strip()
        if x:
            id_hashes.append(hashlib.sha256(x.encode("utf-8")).hexdigest())
    hashes_java = ", ".join(f'"{h}"' for h in id_hashes)

    fork_java = f'''package app.exteraless.settings;

import android.content.Context;
import android.view.View;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.messenger.R;
import org.telegram.messenger.UserConfig;
import org.telegram.messenger.browser.Browser;
import org.telegram.ui.Cells.TextCell;
import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;
import tw.nekomimi.nekogram.ui.cells.HeaderCell;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;

public class ForkInfoActivity extends BaseNekoSettingsActivity {{
    private static final String[] AUTH_HASHES = new String[] {{ {hashes_java} }};
    private int baseHeaderRow, exteralessRow, whatsNewRow, baseDividerRow;
    private int specialHeaderRow, th3TgRow, th3GhRow, specialDividerRow;
    private int thanksHeaderRow, telegramRow, githubRow, geminiRow, claudeRow, chatgptRow, thanksDividerRow;

    public static boolean isOwnerAccount() {{
        try {{
            long uid = UserConfig.getInstance(UserConfig.selectedAccount).getClientUserId();
            if (uid == 0) return false;
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] dig = md.digest(String.valueOf(uid).getBytes(StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder();
            for (byte b : dig) sb.append(String.format("%02x", b));
            String hex = sb.toString();
            for (String h : AUTH_HASHES) {{
                if (h.equalsIgnoreCase(hex)) return true;
            }}
        }} catch (Throwable ignored) {{}}
        return false;
    }}

    @Override
    protected void updateRows() {{
        super.updateRows();
        baseHeaderRow = addRow("baseHeader");
        exteralessRow = addRow("exteraless");
        whatsNewRow = addRow("whatsNew");
        baseDividerRow = addRow();
        specialHeaderRow = addRow("specialHeader");
        th3TgRow = addRow("th3Tg");
        th3GhRow = addRow("th3Gh");
        specialDividerRow = addRow();
        thanksHeaderRow = addRow("thanksHeader");
        telegramRow = addRow("telegram");
        githubRow = addRow("github");
        geminiRow = addRow("gemini");
        claudeRow = addRow("claude");
        chatgptRow = addRow("chatgpt");
        thanksDividerRow = addRow();
    }}

    @Override
    protected String getActionBarTitle() {{
        return "Архитектура и сведения";
    }}

    @Override
    public void onItemClick(View view, int position, float x, float y) {{
        if (position == exteralessRow) {{
            Browser.openUrl(getParentActivity(), "https://github.com/exteraless/exteraless");
        }} else if (position == whatsNewRow) {{
            app.exteraless.settings.ZgBadgeStore.showWhatsNewDialog(getParentActivity());
        }} else if (position == th3TgRow) {{
            Browser.openUrl(getParentActivity(), "https://t.me/th3nek1t_projects");
        }} else if (position == th3GhRow) {{
            Browser.openUrl(getParentActivity(), "https://github.com/Th3Nekit/Finegram");
        }} else if (position == telegramRow) {{
            Browser.openUrl(getParentActivity(), "https://t.me/ZetraGram");
        }} else if (position == githubRow) {{
            Browser.openUrl(getParentActivity(), "https://github.com/rowwwex/ZetraGram");
        }} else if (position == geminiRow) {{
            Browser.openUrl(getParentActivity(), "https://gemini.google.com");
        }} else if (position == claudeRow) {{
            Browser.openUrl(getParentActivity(), "https://claude.ai");
        }} else if (position == chatgptRow) {{
            Browser.openUrl(getParentActivity(), "https://chatgpt.com");
        }}
    }}

    @Override
    protected BaseListAdapter createAdapter(Context context) {{
        return new ListAdapter(context);
    }}

    private class ListAdapter extends BaseListAdapter {{
        public ListAdapter(Context context) {{ super(context); }}
        @Override public void onBindViewHolder(RecyclerView.ViewHolder holder, int position) {{
            if (holder.getItemViewType() == TYPE_HEADER) {{
                HeaderCell cell = (HeaderCell) holder.itemView;
                if (position == baseHeaderRow) cell.setText("Основа клиента");
                else if (position == specialHeaderRow) cell.setText("Отдельная благодарность");
                else if (position == thanksHeaderRow) cell.setText("Благодарности и ссылки");
            }} else if (holder.getItemViewType() == TYPE_TEXT) {{
                TextCell cell = (TextCell) holder.itemView;
                if (position == exteralessRow) cell.setTextAndValueAndIcon("Основа", "exteraless · перейти на GitHub", R.drawable.msg_language, true);
                else if (position == whatsNewRow) cell.setTextAndIcon("Что нового?", R.drawable.msg_info, false);
                else if (position == th3TgRow) cell.setTextAndValueAndIcon("Th3Nekit", "Telegram · @th3nek1t_projects", R.drawable.msg_msgbubble, true);
                else if (position == th3GhRow) cell.setTextAndValueAndIcon("Finegram", "GitHub · Th3Nekit/Finegram", R.drawable.msg_language, false);
                else if (position == telegramRow) cell.setTextAndValueAndIcon("Telegram", "Канал ZetraGram", R.drawable.msg_saved, true);
                else if (position == githubRow) cell.setTextAndValueAndIcon("GitHub", "Исходный код ZetraGram", R.drawable.msg_language, true);
                else if (position == geminiRow) cell.setTextAndValueAndIcon("Gemini", "Google AI", R.drawable.msg_bot, true);
                else if (position == claudeRow) cell.setTextAndValueAndIcon("Claude", "Anthropic", R.drawable.msg_bot, true);
                else if (position == chatgptRow) cell.setTextAndValueAndIcon("ChatGPT", "OpenAI", R.drawable.msg_bot, false);
                cell.setImageLeft(21);
                cell.setOffsetFromImage(71);
            }}
        }}
        @Override public boolean isEnabled(RecyclerView.ViewHolder holder) {{ return holder.getItemViewType() == TYPE_TEXT; }}
        @Override public int getItemViewType(int position) {{
            if (position == baseHeaderRow || position == specialHeaderRow || position == thanksHeaderRow) return TYPE_HEADER;
            if (position == baseDividerRow || position == specialDividerRow || position == thanksDividerRow) return TYPE_SHADOW;
            return TYPE_TEXT;
        }}
    }}
}}
'''
    os.makedirs("TMessagesProj/src/main/java/app/exteraless/settings", exist_ok=True)
    with open("TMessagesProj/src/main/java/app/exteraless/settings/ForkInfoActivity.java", "w", encoding="utf-8") as f:
        f.write(fork_java)

    short_sha = os.environ.get("GITHUB_SHA", "")[:7]
    if short_sha:
        for gp in ("TMessagesProj/build.gradle", "build.gradle", "TMessagesProj/src/main/java/org/telegram/messenger/BuildVars.java"):
            patch_file(gp, lambda s: re.sub(r'(GIT_HASH\s*[=:]\s*)"[^"]*"', rf'\1"{short_sha}"', s)
                                       .replace('buildConfigField "String", "GIT_HASH", "\\"\\""', f'buildConfigField "String", "GIT_HASH", "\\"{short_sha}\\""'))

    patch_file("TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
               lambda s: re.sub(r'actionBar\.setTitle\([^;]+\);', 'actionBar.setTitle("ZetraGram");', s)
                          .replace('"exteraless"', '"ZetraGram"')
                          .replace('"Exteraless"', '"ZetraGram"'))

    for root, _, files in os.walk("TMessagesProj/src/main/java"):
        for fn in files:
            if fn.endswith((".java", ".kt")) and fn != "ForkInfoActivity.java":
                p = os.path.join(root, fn)
                patch_file(p, lambda s: s.replace('exteraless/exteraless', 'rowwwex/ZetraGram')
                                         .replace('exteraless/ZetraGram', 'rowwwex/ZetraGram')
                                         .replace('@exteraless', '@ZetraGram')
                                         .replace('"exteraless"', '"ZetraGram"')
                                         .replace('"Exteraless"', '"ZetraGram"'))
            if "OpenExteraSettingsActivity" in fn:
                def patch_prefs(s):
                    # Уже своя структура меню (zgAccountRow и т.д.) — не ломаем чужими row-именами
                    if "zgAccountRow" in s and "profileCustRow" in s and "private int appearanceRow;" not in s:
                        return s
                    # 1. Добавляем поля для новой структуры меню и шапки
                    s = s.replace('private int appearanceRow;', 
                                  'private int headerRow;\n    private int updateBannerRow;\n    private int changelogRow;\n    private int moreHeaderRow;\n    private int forkInfoRow;\n    private int forkDividerRow;\n    private int appearanceRow;\n    private int profileCustRow;\n    private int zgAccountRow;\n    private int sgThemesRow;\n    private int adminPanelRow;')
                    
                    # 2. Инициализация строк в updateRows()
                    s = s.replace('appearanceRow = addRow("appearance");', 
                                  'headerRow = addRow("header");\n        updateBannerRow = -1;\n        changelogRow = addRow("changelog");\n        moreHeaderRow = addRow("moreHeader");\n        forkInfoRow = addRow("forkInfo");\n        forkDividerRow = addRow();\n        appearanceRow = addRow("appearance");\n        profileCustRow = addRow("zg_prof_cust");\n        zgAccountRow = addRow("zg_account");\n        sgThemesRow = addRow("sg_themes");\n        adminPanelRow = app.exteraless.settings.ForkInfoActivity.isOwnerAccount() ? addRow("zg_admin") : -1;')
                    
                    # 3. Обработка нажатий (onItemClick)
                    s = s.replace('if (position == generalRow) {',
                                  'if (position == updateBannerRow) {\n            app.exteraless.settings.ZgBadgeStore.showWhatsNewDialog(getParentActivity());\n        } else if (position == changelogRow) {\n            app.exteraless.settings.ZgBadgeStore.showWhatsNewDialog(getParentActivity());\n        } else if (position == forkInfoRow) {\n            presentFragment(new app.exteraless.settings.ForkInfoActivity());\n        } else if (position == profileCustRow) {\n            presentFragment(new app.exteraless.settings.ZgProfileCustomizeActivity());\n        } else if (position == zgAccountRow) {\n            presentFragment(new app.exteraless.settings.ZgAccountActivity());\n        } else if (position == sgThemesRow) {\n            presentFragment(new org.telegram.ui.Components.exteraless.SpaceGramThemesActivity());\n        } else if (position == adminPanelRow) {\n            presentFragment(new app.exteraless.settings.ZgControlActivity());\n        } else if (position == generalRow) {', 1)

                    # 4. Отрисовка ячеек (onBindViewHolder для TextCell)
                    s = re.sub(r'(TextCell\s+cell\s*=\s*\(TextCell\)\s*holder\.itemView;\s*)if\s*\(\s*position\s*==\s*generalRow\s*\)\s*\{',
                               r'\1if (position == updateBannerRow) {\n                        cell.setTextAndIcon("Об обновлении", R.drawable.msg_info, true);\n                    } else if (position == changelogRow) {\n                        cell.setTextAndIcon("Что нового?", R.drawable.msg_info, false);\n                    } else if (position == forkInfoRow) {\n                        cell.setTextAndIcon("О форке", R.drawable.msg_info, false);\n                    } else if (position == profileCustRow) {\n                        cell.setTextAndIcon("Кастомизация профиля", R.drawable.msg_openprofile, true);\n                    } else if (position == zgAccountRow) {\n                        cell.setTextAndIcon("Аккаунт ZetraGram", R.drawable.msg_bot, true);\n                    } else if (position == sgThemesRow) {\n                        cell.setTextAndIcon("Шрифты", R.drawable.msg_theme, true);\n                    } else if (position == adminPanelRow) {\n                        cell.setTextAndIcon("Админ-панель", R.drawable.msg_secret, true);\n                    } else if (position == generalRow) {', s, count=1)

                    # 5. Типы элементов (getItemViewType)
                    s = re.sub(
                        r'public int getItemViewType\(int position\)\s*\{',
                        'public int getItemViewType(int position) {\n            if (position == headerRow || position == moreHeaderRow) return TYPE_HEADER;\n            if (position == forkDividerRow) return TYPE_SHADOW;',
                        s, count=1
                    )

                    # 6. Шапка настроек в стиле AsteraGram
                    s = s.replace(
                        'if (position == designHeaderRow) {\n                        cell.setText(getString(R.string.OpenExteraDesignSection));',
                        'if (position == headerRow) {\n                        cell.setText("ZetraGram\\n" + org.telegram.messenger.BuildVars.BUILD_VERSION_STRING);\n                    } else if (position == moreHeaderRow) {\n                        cell.setText("Подробнее...");\n                    } else if (position == designHeaderRow) {\n                        cell.setText(getString(R.string.OpenExteraDesignSection));'
                    )
                    return s
                patch_file(os.path.join(root, fn), patch_prefs)

            if "Updater" in fn or "Update" in fn:
                patch_file(os.path.join(root, fn),
                           lambda s: re.sub(r'(changelogTextView\.setText\([^;]+\);)',
                                            r'\1\n        app.exteraless.settings.ZgBadgeStore.bindChangelogView(changelogTextView);', s))

    for root, _, files in os.walk("TMessagesProj/src/main/res"):
        for fn in files:
            if fn.endswith(".xml"):
                patch_file(os.path.join(root, fn),
                           lambda s: s.replace("@exteraless", "@ZetraGram")
                                      .replace(">exteraless<", ">ZetraGram<")
                                      .replace(">Exteraless<", ">ZetraGram<"))


def _patch_github_updater_repo():
    gu = "TMessagesProj/src/main/java/app/exteraless/updater/GitHubUpdater.java"
    if not os.path.exists(gu):
        return
    with open(gu, "r", encoding="utf-8") as f:
        g = f.read()
    g2 = g.replace(
        'private static final String REPO = "exteraless/exteraless";',
        'private static final String REPO = "rowwwex/ZetraGram";',
    )
    if g2 != g:
        with open(gu, "w", encoding="utf-8") as f:
            f.write(g2)
        print("[branding] GitHubUpdater.REPO → rowwwex/ZetraGram")
