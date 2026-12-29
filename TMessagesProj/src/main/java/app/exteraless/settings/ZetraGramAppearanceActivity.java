package app.exteraless.settings;

import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.view.View;
import androidx.recyclerview.widget.RecyclerView;

import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.R;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Cells.TextCheckCell;
import org.telegram.ui.Cells.TextInfoPrivacyCell;
import org.telegram.ui.Cells.TextSettingsCell;

import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;
import tw.nekomimi.nekogram.ui.cells.HeaderCell;
import app.exteraless.appearance.AppearanceConfig;
import app.exteraless.appearance.ZetraGramGradientDrawable;

/**
 * Собственные настройки оформления ZetraGram. Отдельный экран: настройки
 * оформления исходного клиента Exteraless остаются нетронутыми.
 */
public class ZetraGramAppearanceActivity extends BaseNekoSettingsActivity {

    private int headerRow;
    private int paletteRow;
    private int densityRow;
    private int structureRow;
    private int shapeRow;
    private int gradientRow;
    private int footerRow;

    @Override
    public boolean onFragmentCreate() {
        AppearanceConfig.init();
        return super.onFragmentCreate();
    }

    private String paletteValue() {
        String[] labels = {"Системная", "Зелёная", "Бирюзовая", "Фиолетовая", "Синяя"};
        return labels[AppearanceConfig.zetraPalette()];
    }
    private String densityValue() {
        int density = AppearanceConfig.zetraDensity.Int();
        return density == 0 ? "Компактная" : density == 2 ? "Свободная" : "Сбалансированная";
    }
    private String structureValue() {
        return AppearanceConfig.dividerStyle() == AppearanceConfig.DIVIDER_SEGMENTS ? "Карточная" : "Гибридная";
    }
    private String shapeValue() {
        int shape = AppearanceConfig.zetraShape.Int();
        return shape == 0 ? "Минималистичная" : shape == 2 ? "Мягкая" : "Смешанная";
    }

    @Override
    protected void updateRows() {
        super.updateRows();
        headerRow = addRow("header");
        paletteRow = addRow("palette");
        densityRow = addRow("density");
        structureRow = addRow("structure");
        shapeRow = addRow("shape");
        gradientRow = addRow("gradient");
        footerRow = addRow();
    }

    @Override
    public View createView(Context context) {
        View view = super.createView(context);
        view.setBackground(new ZetraGramGradientDrawable());
        return view;
    }

    @Override
    protected String getActionBarTitle() {
        return "Оформление ZetraGram";
    }

    @Override
    protected String getKey() {
        return "ZetraGram_appearance";
    }

    @Override
    protected BaseListAdapter createAdapter(Context context) {
        return new ListAdapter(context);
    }

    @Override
    protected void onItemClick(View view, int position, float x, float y) {
        if (position == paletteRow) {
            choose("Палитра", new String[]{"Системная", "Зелёная", "Бирюзовая", "Фиолетовая", "Синяя"}, which -> {
                AppearanceConfig.zetraPalette.setConfigInt(which);
                ZetraGramGradientDrawable.invalidateCurrent();
            });
        } else if (position == densityRow) {
            choose("Плотность", new String[]{"Компактная", "Сбалансированная", "Свободная"}, which -> {
                AppearanceConfig.zetraDensity.setConfigInt(which);
                refreshSections();
            });
        } else if (position == structureRow) {
            choose("Структура", new String[]{"Гибридная", "Карточная"}, which -> {
                AppearanceConfig.dividerStyle.setConfigInt(which == 1
                        ? AppearanceConfig.DIVIDER_SEGMENTS : AppearanceConfig.DIVIDER_LINE);
                AppearanceConfig.separateHeaders.setConfigBool(true);
                AppearanceConfig.invalidateDividerStyle();
                refreshSections();
            });
        } else if (position == shapeRow) {
            choose("Форма интерфейса", new String[]{"Минималистичная", "Смешанная", "Мягкая"}, which -> {
                AppearanceConfig.zetraShape.setConfigInt(which);
                AppearanceConfig.squareFab.setConfigBool(which != 2);
                AppearanceConfig.avatarCorners.setConfigInt(which == 0 ? 20 : AppearanceConfig.AVATAR_CORNERS_MAX);
                AppearanceConfig.sectionRadius.setConfigInt(which == 0 ? 12 : which == 1 ? 20 : 26);
                refreshSections();
            });
        } else if (position == gradientRow) {
            AppearanceConfig.zetraGradientEnabled.setConfigBool(!AppearanceConfig.zetraGradientEnabled());
            ZetraGramGradientDrawable.invalidateCurrent();
            if (listAdapter != null) listAdapter.notifyItemChanged(gradientRow);
        }
    }

    private interface ChoiceCallback { void onSelected(int which); }

    private void choose(String title, String[] labels, ChoiceCallback callback) {
        new AlertDialog.Builder(getParentActivity())
                .setTitle(title)
                .setItems(labels, (dialog, which) -> {
                    callback.onSelected(which);
                    if (listAdapter != null) listAdapter.notifyDataSetChanged();
                })
                .show();
    }

    private void refreshSections() {
        if (listView != null) {
            listView.setSections(org.telegram.messenger.AndroidUtilities.dp(AppearanceConfig.zetraDensitySpacing()),
                    org.telegram.messenger.AndroidUtilities.dp(AppearanceConfig.sectionRadius()), true);
            listView.invalidate();
        }
        if (listAdapter != null) listAdapter.notifyDataSetChanged();
    }

    private class ListAdapter extends BaseListAdapter {
        ListAdapter(Context context) {
            super(context);
        }

        @Override
        public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {
            if (holder.getItemViewType() == TYPE_HEADER) {
                ((HeaderCell) holder.itemView).setText("Настрой внешний вид ZetraGram");
            } else if (holder.getItemViewType() == TYPE_SETTINGS) {
                TextSettingsCell cell = (TextSettingsCell) holder.itemView;
                if (position == paletteRow) {
                    cell.setTextAndValue("Палитра", paletteValue(), true);
                } else if (position == densityRow) {
                    cell.setTextAndValue("Плотность", densityValue(), true);
                } else if (position == structureRow) {
                    cell.setTextAndValue("Структура", structureValue(), true);
                } else if (position == shapeRow) {
                    cell.setTextAndValue("Форма интерфейса", shapeValue(), false);
                }
            } else if (holder.getItemViewType() == TYPE_CHECK) {
                TextCheckCell cell = (TextCheckCell) holder.itemView;
                cell.setTextAndCheck("Адаптивный органический градиент", AppearanceConfig.zetraGradientEnabled(), false);
            } else if (holder.getItemViewType() == TYPE_INFO_PRIVACY) {
                TextInfoPrivacyCell cell = (TextInfoPrivacyCell) holder.itemView;
                cell.setText("Мягкие органические пятна появляются в верхней части основных экранов ZetraGram и подстраиваются под выбранную палитру. Градиент можно отключить в любой момент.");
                cell.setBackground(Theme.getThemedDrawable(mContext, R.drawable.greydivider_bottom,
                        Theme.key_windowBackgroundGrayShadow));
            }
        }

        @Override
        public boolean isEnabled(RecyclerView.ViewHolder holder) {
            int type = holder.getItemViewType();
            return type == TYPE_SETTINGS || type == TYPE_CHECK;
        }

        @Override
        public int getItemViewType(int position) {
            if (position == headerRow) return TYPE_HEADER;
            if (position == gradientRow) return TYPE_CHECK;
            if (position == footerRow) return TYPE_INFO_PRIVACY;
            return TYPE_SETTINGS;
        }
    }
}
