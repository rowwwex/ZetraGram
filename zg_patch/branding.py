import os
import re

def patch_file(path, fn):
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            txt = f.read()
        new_txt = fn(txt)
        if new_txt != txt:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_txt)

def apply():
    fork_java = f'''package app.exteraless.settings;

import android.content.Context;
import android.view.View;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.messenger.R;
import org.telegram.messenger.browser.Browser;
import org.telegram.ui.Cells.TextCell;
import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;
import tw.nekomimi.nekogram.ui.cells.HeaderCell;

public class ForkInfoActivity extends BaseNekoSettingsActivity {{
    private int baseHeaderRow, baseClientRow, exteralessRow, whatsNewRow, baseDividerRow;
    private int thanksHeaderRow, finegramRow, telegramRow, githubRow, geminiRow, claudeRow, chatgptRow, thanksDividerRow;


    @Override
    protected void updateRows() {{
        super.updateRows();
        baseHeaderRow = addRow("baseHeader");
        baseClientRow = addRow("baseClient");
        exteralessRow = addRow("exteraless");
        whatsNewRow = addRow("whatsNew");
        baseDividerRow = addRow();
        thanksHeaderRow = addRow("thanksHeader");
        finegramRow = addRow("finegram");
        telegramRow = addRow("telegram");
        githubRow = addRow("github");
        geminiRow = addRow("gemini");
        claudeRow = addRow("claude");
        chatgptRow = addRow("chatgpt");
        thanksDividerRow = addRow();
    }}

    @Override protected String getActionBarTitle() {{ return "Архитектура и сведения"; }}
    @Override protected String getKey() {{ return "ZetraGram_architecture"; }}
    @Override protected BaseListAdapter createAdapter(Context context) {{ return new ListAdapter(context); }}

    @Override
    protected void onItemClick(View view, int position, float x, float y) {{
        if (position == whatsNewRow) {{
            app.exteraless.settings.ZgChangelog.showWhatsNewDialog(getParentActivity());
            return;
        }}
        String url = null;
        if (position == baseClientRow) url = "https://github.com/exteraless/exteraless";
        else if (position == exteralessRow) url = "https://github.com/rowwwex/ZetraGram";
        else if (position == telegramRow) url = "https://t.me/th3nek1t_projects";
        else if (position == githubRow) url = "https://github.com/Th3Nekit/Finegram";
        else if (position == geminiRow) url = "https://google.com";
        else if (position == claudeRow) url = "https://claude.ai";
        else if (position == chatgptRow) url = "https://chatgpt.com";
        if (url != null) {{
            try {{
                android.content.Intent i = new android.content.Intent(android.content.Intent.ACTION_VIEW, android.net.Uri.parse(url));
                getParentActivity().startActivity(i);
            }} catch (Throwable t) {{
                Browser.openUrl(getParentActivity(), url);
            }}
        }}
    }}

    private class ListAdapter extends BaseListAdapter {{
        public ListAdapter(Context context) {{ super(context); }}
        @Override
        public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {{
            if (holder.getItemViewType() == TYPE_HEADER) {{
                HeaderCell cell = (HeaderCell) holder.itemView;
                if (position == baseHeaderRow) cell.setText("Основа клиента");
                else if (position == thanksHeaderRow) cell.setText("Благодарности и ссылки");
            }} else if (holder.getItemViewType() == TYPE_TEXT) {{
                TextCell cell = (TextCell) holder.itemView;
                if (position == baseClientRow) cell.setTextAndValueAndIcon("exteraless", "Базовый клиент", R.drawable.msg_language, true);
                else if (position == exteralessRow) cell.setTextAndValueAndIcon("ZetraGram", "Форк и исходный код", R.drawable.msg_language, true);
                else if (position == whatsNewRow) cell.setTextAndIcon("Что нового?", R.drawable.msg_info, false);
                else if (position == finegramRow) cell.setTextAndValueAndIcon("Finegram", "Спасибо разработчику Th3Nekit", R.drawable.msg_language, false);
                else if (position == telegramRow) cell.setTextAndValueAndIcon("Telegram", "@th3nek1t_projects", R.drawable.msg_saved, true);
                else if (position == githubRow) cell.setTextAndValueAndIcon("GitHub", "Th3Nekit / Finegram", R.drawable.msg_language, true);
                else if (position == geminiRow) cell.setTextAndValueAndIcon("Gemini", "Google AI", R.drawable.msg_bot, true);
                else if (position == claudeRow) cell.setTextAndValueAndIcon("Claude", "Anthropic", R.drawable.msg_bot, true);
                else if (position == chatgptRow) cell.setTextAndValueAndIcon("ChatGPT", "OpenAI", R.drawable.msg_bot, false);
                cell.setImageLeft(21);
                cell.setOffsetFromImage(71);
            }}
        }}
        @Override public boolean isEnabled(RecyclerView.ViewHolder holder) {{ return holder.getItemViewType() == TYPE_TEXT && holder.getAdapterPosition() != finegramRow; }}
        @Override public int getItemViewType(int position) {{
            if (position == baseHeaderRow || position == thanksHeaderRow) return TYPE_HEADER;
            if (position == baseDividerRow || position == thanksDividerRow) return TYPE_SHADOW;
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
               lambda s: re.sub(r'actionBar\.setTitle\([^;]+\);', 'actionBar.setTitle("ZetraGram");', s))

    for root, _, files in os.walk("TMessagesProj/src/main/java"):
        for fn in files:
            if fn == "DialogsActivity.java":
                p = os.path.join(root, fn)
                patch_file(p, lambda s: re.sub(r'actionBar\.setTitle\([^;]+\);', 'actionBar.setTitle("ZetraGram");', s))
            if "OpenExteraSettingsActivity" in fn:
                def patch_prefs(s):
                    # The root settings screen is maintained directly in Java.
                    # Do not inject the old Exteraless categories/links/design block.
                    return s
                    # 1. Добавляем поля для новой структуры меню и шапки
                    s = s.replace('private int appearanceRow;', 
                                  'private int headerRow;\n    private int updateBannerRow;\n    private int changelogRow;\n    private int moreHeaderRow;\n    private int forkInfoRow;\n    private int forkDividerRow;\n    private int appearanceRow;\n    private int sgThemesRow;\n')
                    
                    # 2. Инициализация строк в updateRows()
                    s = s.replace('appearanceRow = addRow("appearance");', 
                                  'headerRow = addRow("header");\n        updateBannerRow = -1;\n        changelogRow = addRow("changelog");\n        moreHeaderRow = addRow("moreHeader");\n        forkInfoRow = addRow("forkInfo");\n        forkDividerRow = addRow();\n        appearanceRow = addRow("appearance");\n        sgThemesRow = addRow("sg_themes");')
                    
                    # 3. Обработка нажатий (onItemClick)
                    s = s.replace('if (position == generalRow) {',
                                  'if (position == updateBannerRow) {\n            app.exteraless.settings.ZgChangelog.showWhatsNewDialog(getParentActivity());\n        } else if (position == changelogRow) {\n            app.exteraless.settings.ZgChangelog.showWhatsNewDialog(getParentActivity());\n        } else if (position == forkInfoRow) {\n            presentFragment(new app.exteraless.settings.ForkInfoActivity());\n        } else if (position == sgThemesRow) {\n            presentFragment(new org.telegram.ui.Components.exteraless.SpaceGramThemesActivity());\n        } else if (position == generalRow) {', 1)

                    # 4. Отрисовка ячеек (onBindViewHolder для TextCell)
                    s = re.sub(r'(TextCell\s+cell\s*=\s*\(TextCell\)\s*holder\.itemView;\s*)if\s*\(\s*position\s*==\s*generalRow\s*\)\s*\{',
                               r'\1if (position == updateBannerRow) {\n                        cell.setTextAndIcon("Об обновлении", R.drawable.msg_info, true);\n                    } else if (position == changelogRow) {\n                        cell.setTextAndIcon("Что нового?", R.drawable.msg_info, false);\n                    } else if (position == forkInfoRow) {\n                        cell.setTextAndIcon("Архитектура и сведения", R.drawable.msg_info, false);\n                    } else if (position == sgThemesRow) {\n                        cell.setTextAndIcon("Шрифты", R.drawable.msg_theme, true);\n                    } else if (position == generalRow) {', s, count=1)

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

    # Keep updater sources and upstream attribution/resource strings untouched.
