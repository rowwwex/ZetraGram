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
    fork_java = '''package app.exteraless.settings;

import android.content.Context;
import android.net.Uri;
import android.view.View;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.messenger.R;
import org.telegram.messenger.browser.Browser;
import org.telegram.ui.Cells.TextCell;
import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;
import tw.nekomimi.nekogram.ui.cells.HeaderCell;

public class ForkInfoActivity extends BaseNekoSettingsActivity {
    private int baseHeaderRow, exteralessRow, baseDividerRow;
    private int thanksHeaderRow, geminiRow, claudeRow, chatgptRow, thanksDividerRow;

    @Override
    protected void updateRows() {
        super.updateRows();
        baseHeaderRow = addRow("baseHeader");
        exteralessRow = addRow("exteraless");
        baseDividerRow = addRow();
        thanksHeaderRow = addRow("thanksHeader");
        geminiRow = addRow("gemini");
        claudeRow = addRow("claude");
        chatgptRow = addRow("chatgpt");
        thanksDividerRow = addRow();
    }

    @Override protected String getActionBarTitle() { return "О форке"; }
    @Override protected String getKey() { return "ZetraGram_fork_info"; }
    @Override protected BaseListAdapter createAdapter(Context context) { return new ListAdapter(context); }

    @Override
    protected void onItemClick(View view, int position, float x, float y) {
        String url = null;
        if (position == exteralessRow) url = "https://github." + "com/exteraless/exteraless";
        else if (position == geminiRow) url = "https://gemini.google." + "com/app";
        else if (position == claudeRow) url = "https://claude." + "ai";
        else if (position == chatgptRow) url = "https://chatgpt." + "com";
        if (url != null) {
            try {
                android.content.Intent i = new android.content.Intent(android.content.Intent.ACTION_VIEW, Uri.parse(url));
                getParentActivity().startActivity(i);
            } catch (Throwable t) {
                Browser.openUrl(getParentActivity(), url);
            }
        }
    }

    private class ListAdapter extends BaseListAdapter {
        public ListAdapter(Context context) { super(context); }
        @Override
        public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {
            if (holder.getItemViewType() == TYPE_HEADER) {
                HeaderCell cell = (HeaderCell) holder.itemView;
                if (position == baseHeaderRow) cell.setText("Основа клиента");
                else if (position == thanksHeaderRow) cell.setText("Благодарности");
            } else if (holder.getItemViewType() == TYPE_TEXT) {
                TextCell cell = (TextCell) holder.itemView;
                if (position == exteralessRow) cell.setTextAndValueAndIcon("exteraless", "GitHub", R.drawable.msg_language, false);
                else if (position == geminiRow) cell.setTextAndValueAndIcon("Gemini", "Google AI", R.drawable.msg_bot, true);
                else if (position == claudeRow) cell.setTextAndValueAndIcon("Claude", "Anthropic", R.drawable.msg_bot, true);
                else if (position == chatgptRow) cell.setTextAndValueAndIcon("ChatGPT", "OpenAI", R.drawable.msg_bot, false);
                cell.setImageLeft(21);
                cell.setOffsetFromImage(71);
            }
        }
        @Override public boolean isEnabled(RecyclerView.ViewHolder holder) { return holder.getItemViewType() == TYPE_TEXT; }
        @Override public int getItemViewType(int position) {
            if (position == baseHeaderRow || position == thanksHeaderRow) return TYPE_HEADER;
            if (position == baseDividerRow || position == thanksDividerRow) return TYPE_SHADOW;
            return TYPE_TEXT;
        }
    }
}
'''
    os.makedirs("TMessagesProj/src/main/java/app/exteraless/settings", exist_ok=True)
    with open("TMessagesProj/src/main/java/app/exteraless/settings/ForkInfoActivity.java", "w", encoding="utf-8") as f:
        f.write(fork_java)

    patch_file("TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
               lambda s: re.sub(r'actionBar\.setTitle\([^;]+\);', 'actionBar.setTitle("ZetraGram");', s))

    for root, _, files in os.walk("TMessagesProj/src/main/java"):
        for fn in files:
            if fn.endswith((".java", ".kt")) and fn != "ForkInfoActivity.java":
                p = os.path.join(root, fn)
                patch_file(p, lambda s: s.replace('exteraless/exteraless', 'rowwwex/ZetraGram')
                                         .replace('exteraless/ZetraGram', 'rowwwex/ZetraGram')
                                         .replace('openByUserName("exteraless"', 'openByUserName("ZetraGram"')
                                         .replace('"exteraless"', '"ZetraGram"')
                                         .replace('"Exteraless"', '"ZetraGram"'))
            if "OpenExteraSettingsActivity" in fn:
                def patch_prefs(s):
                    s = s.replace('private int appearanceRow;', 'private int appearanceRow;\n    private int sgThemesRow;')
                    s = s.replace('private int sourceRow;', 'private int sourceRow;\n    private int forkInfoRow;')
                    s = s.replace('appearanceRow = addRow("appearance");', 'appearanceRow = addRow("appearance");\n        sgThemesRow = addRow("sg_themes");')
                    s = s.replace('sourceRow = addRow("source");', 'sourceRow = addRow("source");\n        forkInfoRow = addRow("forkInfo");')
                    s = re.sub(r'\b(designHeaderRow|designerRow|designersRow|designStudioRow|iconsRow|designDividerRow)\s*=\s*addRow\([^)]*\);', r'\1 = -1;', s)
                    s = s.replace('if (position == generalRow) {', 'if (position == sgThemesRow) {\n            presentFragment(new org.telegram.ui.Components.exteraless.SpaceGramThemesActivity());\n        } else if (position == forkInfoRow) {\n            presentFragment(new app.exteraless.settings.ForkInfoActivity());\n        } else if (position == generalRow) {', 1)
                    s = re.sub(r'(TextCell\s+cell\s*=\s*\(TextCell\)\s*holder\.itemView;\s*)if\s*\(\s*position\s*==\s*generalRow\s*\)\s*\{',
                               r'\1if (position == sgThemesRow) {\n                        cell.setTextAndIcon("Шрифты", R.drawable.msg_theme, true);\n                    } else if (position == forkInfoRow) {\n                        cell.setTextAndIcon("О форке", R.drawable.msg_info, false);\n                    } else if (position == generalRow) {', s, count=1)
                    return s
                patch_file(os.path.join(root, fn), patch_prefs)

    for root, _, files in os.walk("TMessagesProj/src/main/res"):
        for fn in files:
            if fn.endswith(".xml"):
                patch_file(os.path.join(root, fn),
                           lambda s: s.replace("@exteraless", "@ZetraGram")
                                      .replace(">exteraless<", ">ZetraGram<")
                                      .replace(">Exteraless<", ">ZetraGram<"))
    for root, _, files in os.walk("TMessagesProj/src/main/java/app/exteraless"):
        for fn in files:
            if fn.endswith((".java", ".kt")) and fn != "ForkInfoActivity.java":
                patch_file(os.path.join(root, fn),
                           lambda s: s.replace("@exteraless", "@ZetraGram")
                                      .replace("exteraless", "ZetraGram")
                                      .replace("Exteraless", "ZetraGram")
                                      .replace("package app.ZetraGram", "package app.exteraless")
                                      .replace("import app.ZetraGram", "import app.exteraless"))
