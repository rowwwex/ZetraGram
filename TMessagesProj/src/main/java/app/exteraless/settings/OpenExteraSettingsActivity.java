package app.exteraless.settings;

import android.content.Context;
import android.view.View;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.messenger.R;
import org.telegram.ui.Cells.TextCell;
import tw.nekomimi.nekogram.ui.cells.HeaderCell;
import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;

public class OpenExteraSettingsActivity extends BaseNekoSettingsActivity {
    private int clientHeaderRow, forkInfoRow;
    private int updateHeaderRow, changelogRow;
    private int categoriesHeaderRow;
    private int generalRow, appearRow, profileCustRow, zgAccountRow, glassRow, fontsRow, adminRow;
    private int chatsRow, pluginsRow, otherRow;
    private int ringRow, musicRow;
    private int bottomShadowRow;

    @Override
    protected void updateRows() {
        super.updateRows();
        clientHeaderRow = addRow("zgClientHeader");
        forkInfoRow = addRow("zgForkInfo");
        updateHeaderRow = addRow("zgUpdateHeader");
        changelogRow = addRow("zgChangelog");
        categoriesHeaderRow = addRow("zgCategories");
        generalRow = addRow("zgGeneral");
        appearRow = addRow("zgAppearance");
        profileCustRow = addRow("zgProfileCust");
        zgAccountRow = addRow("zgAccount");
        glassRow = addRow("zgGlass");
        fontsRow = addRow("zgFonts");
        adminRow = addRow("zgAdmin");
        chatsRow = addRow("zgChats");
        pluginsRow = addRow("zgPlugins");
        otherRow = addRow("zgOther");
        ringRow = addRow("zgRing");
        musicRow = addRow("zgMusic");
        bottomShadowRow = addRow();
    }

    @Override
    protected String getActionBarTitle() { return "ZetraGram"; }
    @Override
    protected String getKey() { return "ZetraGram_root"; }
    @Override
    protected BaseListAdapter createAdapter(Context context) { return new ListAdapter(context); }

    @Override
    protected void onItemClick(View view, int position, float x, float y) {
        if (position == forkInfoRow) {
            presentFragment(new ZgArchInfoActivity());
        } else if (position == changelogRow) {
            ZgBadgeStore.showWhatsNewDialog(getParentActivity());
        } else if (position == generalRow) {
            presentFragment(new OpenExteraGeneralActivity());
        } else if (position == appearRow) {
            presentFragment(new OpenExteraAppearanceActivity());
        } else if (position == profileCustRow) {
            presentFragment(new ZgProfileCustomizeActivity());
        } else if (position == zgAccountRow) {
            presentFragment(new ZgAccountActivity());
        } else if (position == glassRow) {
            presentFragment(new ZgGlassActivity());
        } else if (position == fontsRow) {
            presentFragment(new org.telegram.ui.Components.exteraless.SpaceGramThemesActivity());
        } else if (position == adminRow) {
            presentFragment(new ZgControlActivity());
        } else if (position == chatsRow) {
            presentFragment(new OpenExteraChatsActivity());
        } else if (position == pluginsRow) {
            presentFragment(new app.exteraless.plugins.ui.PluginsActivity());
        } else if (position == ringRow) {
            org.telegram.zg.ZgUnansweredRingHelper.setEnabled(!org.telegram.zg.ZgUnansweredRingHelper.isEnabled());
            if (listAdapter != null) {
                org.telegram.messenger.AndroidUtilities.runOnUIThread(() -> listAdapter.notifyDataSetChanged());
            }
        } else if (position == musicRow) {
            presentFragment(new org.telegram.ui.MusicActivity());
        } else if (position == otherRow) {
            presentFragment(new OpenExteraOtherActivity());
        }
    }

    private class ListAdapter extends BaseListAdapter {
        public ListAdapter(Context context) { super(context); }

        @Override
        public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {
            try {
            int vt = holder.getItemViewType();
            if (vt == TYPE_HEADER) {
                HeaderCell cell = (HeaderCell) holder.itemView;
                if (position == clientHeaderRow) cell.setText("О клиенте");
                else if (position == updateHeaderRow) cell.setText("Об обновлении");
                else if (position == categoriesHeaderRow) cell.setText("Категории");
            } else if (vt == TYPE_TEXT) {
                TextCell cell = (TextCell) holder.itemView;
                if (position == forkInfoRow) cell.setTextAndIcon("Архитектура и сведения", R.drawable.msg_language, true);
                else if (position == changelogRow) cell.setTextAndIcon("Что нового?", R.drawable.msg_notifications, false);
                else if (position == generalRow) cell.setTextAndIcon("Основные", R.drawable.msg_media, true);
                else if (position == appearRow) cell.setTextAndIcon("Внешний вид", R.drawable.msg_theme, true);
                else if (position == profileCustRow) cell.setTextAndIcon("Кастомизация профиля", R.drawable.msg_gallery, true);
                else if (position == zgAccountRow) cell.setTextAndIcon("Аккаунт ZetraGram", R.drawable.msg_bot, true);
                else if (position == glassRow) cell.setTextAndIcon("Жидкое стекло", R.drawable.msg_theme, true);
                else if (position == fontsRow) cell.setTextAndIcon("Шрифты", R.drawable.msg_media, true);
                else if (position == adminRow) cell.setTextAndIcon("Админ-панель", R.drawable.msg_secret, true);
                else if (position == chatsRow) cell.setTextAndIcon("Чаты", R.drawable.msg_discussion, true);
                else if (position == pluginsRow) cell.setTextAndIcon("Плагины", R.drawable.msg_plugins, true);
                else if (position == ringRow) cell.setTextAndValue("Кольцо неответа", org.telegram.zg.ZgUnansweredRingHelper.isEnabled() ? "Вкл" : "Выкл", true);
                else if (position == musicRow) cell.setTextAndIcon("Музыка", R.drawable.msg_media, true);
                else if (position == otherRow) cell.setTextAndIcon("Ещё", R.drawable.msg_fave, false);
                cell.setImageLeft(21);
                cell.setOffsetFromImage(71);
            }
            } catch (Throwable ignored) {
            }
        }

        @Override
        public boolean isEnabled(RecyclerView.ViewHolder holder) {
            return holder.getItemViewType() == TYPE_TEXT;
        }

        @Override
        public int getItemViewType(int position) {
            if (position == clientHeaderRow || position == updateHeaderRow || position == categoriesHeaderRow) return TYPE_HEADER;
            if (position == bottomShadowRow) return TYPE_SHADOW;
            return TYPE_TEXT;
        }
    }
}

class ZgArchInfoActivity extends BaseNekoSettingsActivity {
    private int h1, baseRow, h2, chanRow, h3, authorRow, h4, srcRow;

    @Override
    protected void updateRows() {
        super.updateRows();
        h1 = addRow("h1"); baseRow = addRow("base");
        h2 = addRow("h2"); chanRow = addRow("chan");
        h3 = addRow("h3"); authorRow = addRow("author");
        h4 = addRow("h4"); srcRow = addRow("src");
    }

    @Override protected String getActionBarTitle() { return "Архитектура и сведения"; }
    @Override protected String getKey() { return "ZetraGram_arch"; }
    @Override protected BaseListAdapter createAdapter(Context context) { return new ListAdapter(context); }

    private void open(String url) {
        if (getParentActivity() != null) org.telegram.messenger.browser.Browser.openUrl(getParentActivity(), url);
    }

    @Override
    protected void onItemClick(View view, int position, float x, float y) {
        if (position == baseRow) open("https://github.com/exteraless/exteraless");
        else if (position == chanRow) open("https://t.me/exteraless");
        else if (position == authorRow) open("https://t.me/ZetraGram");
        else if (position == srcRow) open("https://github.com/rowwwex/ZetraGram");
    }

    private class ListAdapter extends BaseListAdapter {
        public ListAdapter(Context context) { super(context); }
        @Override
        public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {
            int vt = holder.getItemViewType();
            if (vt == TYPE_HEADER) {
                HeaderCell cell = (HeaderCell) holder.itemView;
                if (position == h1) cell.setText("Основа клиента");
                else if (position == h2) cell.setText("Канал исходника");
                else if (position == h3) cell.setText("Канал автора");
                else if (position == h4) cell.setText("Исходный код");
            } else if (vt == TYPE_TEXT) {
                TextCell cell = (TextCell) holder.itemView;
                if (position == baseRow) cell.setText("exteraless", true);
                else if (position == chanRow) cell.setText("Канал", true);
                else if (position == authorRow) cell.setTextAndValue("Перейти", "@ZetraGram", true);
                else if (position == srcRow) cell.setText("Перейти на GitHub", true);
            }
        }
        @Override
        public boolean isEnabled(RecyclerView.ViewHolder holder) { return holder.getItemViewType() == TYPE_TEXT; }
        @Override
        public int getItemViewType(int position) {
            if (position == h1 || position == h2 || position == h3 || position == h4) return TYPE_HEADER;
            return TYPE_TEXT;
        }
    }
}
