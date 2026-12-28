package app.exteraless.settings;

import android.content.Context;
import android.view.View;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.messenger.R;
import org.telegram.messenger.browser.Browser;
import org.telegram.ui.Cells.TextCell;
import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;
import tw.nekomimi.nekogram.ui.cells.HeaderCell;

public class ForkInfoActivity extends BaseNekoSettingsActivity {
    private int projectHeaderRow, projectChannelRow, projectGithubRow, projectDividerRow;
    private int baseHeaderRow, baseClientRow, channelRow, baseDividerRow;
    private int thanksHeaderRow, finegramRow, telegramRow, githubRow, thanksDividerRow;

    @Override protected void updateRows() {
        super.updateRows();
        projectHeaderRow = addRow("projectHeader");
        projectChannelRow = addRow("projectChannel");
        projectGithubRow = addRow("projectGithub");
        projectDividerRow = addRow();
        baseHeaderRow = addRow("baseHeader");
        baseClientRow = addRow("baseClient");
        channelRow = addRow("channel");
        baseDividerRow = addRow();
        thanksHeaderRow = addRow("thanksHeader");
        finegramRow = addRow("finegram");
        telegramRow = addRow("telegram");
        githubRow = addRow("github");
        thanksDividerRow = addRow();
    }

    @Override protected String getActionBarTitle() { return "Архитектура и сведения"; }
    @Override protected String getKey() { return "ZetraGram_architecture"; }
    @Override protected BaseListAdapter createAdapter(Context context) { return new ListAdapter(context); }

    @Override protected void onItemClick(View view, int position, float x, float y) {
        String url = null;
        if (position == projectChannelRow) url = "https://t.me/ZetraGram";
        else if (position == projectGithubRow) url = "https://github.com/rowwwex/ZetraGram";
        else if (position == baseClientRow) url = "https://github.com/exteraless/exteraless";
        else if (position == channelRow) url = "https://t.me/exteraless";
        else if (position == telegramRow) url = "https://t.me/th3nek1t_projects";
        else if (position == githubRow) url = "https://github.com/Th3Nekit/Finegram";
        if (url != null) Browser.openUrl(getParentActivity(), url);
    }

    private class ListAdapter extends BaseListAdapter {
        ListAdapter(Context context) { super(context); }
        @Override public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {
            if (holder.getItemViewType() == TYPE_HEADER) {
                HeaderCell cell = (HeaderCell) holder.itemView;
                if (position == projectHeaderRow) cell.setText("ZetraGram");
                else if (position == baseHeaderRow) cell.setText("Основа клиента");
                else if (position == thanksHeaderRow) cell.setText("Благодарности");
            } else if (holder.getItemViewType() == TYPE_TEXT) {
                TextCell cell = (TextCell) holder.itemView;
                if (position == projectChannelRow) cell.setTextAndValueAndIcon("Канал ZetraGram", "@ZetraGram", R.drawable.msg_channel, true);
                else if (position == projectGithubRow) cell.setTextAndValueAndIcon("Исходный код", "GitHub", R.drawable.msg_language, false);
                else if (position == baseClientRow) cell.setTextAndValueAndIcon("exteraless", "GitHub", R.drawable.msg_language, true);
                else if (position == channelRow) cell.setTextAndValueAndIcon("Канал исходника", "@exteraless", R.drawable.msg_channel, false);
                else if (position == finegramRow) cell.setTextAndValueAndIcon("Finegram", "Автор: Th3Nekit", R.drawable.msg_info, true);
                else if (position == telegramRow) cell.setTextAndValueAndIcon("Telegram", "@th3nek1t_projects", R.drawable.msg_channel, true);
                else if (position == githubRow) cell.setTextAndValueAndIcon("GitHub", "Th3Nekit / Finegram", R.drawable.msg_language, false);
                cell.setImageLeft(21);
                cell.setOffsetFromImage(71);
            }
        }
        @Override public boolean isEnabled(RecyclerView.ViewHolder holder) {
            return holder.getItemViewType() == TYPE_TEXT && holder.getAdapterPosition() != finegramRow;
        }
        @Override public int getItemViewType(int position) {
            if (position == projectHeaderRow || position == baseHeaderRow || position == thanksHeaderRow) return TYPE_HEADER;
            if (position == projectDividerRow || position == baseDividerRow || position == thanksDividerRow) return TYPE_SHADOW;
            return TYPE_TEXT;
        }
    }
}