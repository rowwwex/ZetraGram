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

/**
 * Собственные настройки оформления ZetraGram. Отдельный экран: настройки
 * оформления исходного клиента Exteraless остаются нетронутыми.
 */
public class ZetraGramAppearanceActivity extends BaseNekoSettingsActivity {
    private static final String PREFS = "zetragram_appearance";
    private static final String PALETTE = "palette";
    private static final String DENSITY = "density";
    private static final String STRUCTURE = "structure";
    private static final String SHAPE = "shape";
    private static final String GRADIENT = "adaptive_gradient";

    private int headerRow;
    private int paletteRow;
    private int densityRow;
    private int structureRow;
    private int shapeRow;
    private int gradientRow;
    private int footerRow;

    private String defaultValue(String key) {
        if (DENSITY.equals(key)) return "balanced";
        if (STRUCTURE.equals(key)) return "hybrid";
        if (SHAPE.equals(key)) return "mix";
        return "system";
    }

    private SharedPreferences prefs() {
        return ApplicationLoader.applicationContext.getSharedPreferences(PREFS, Activity.MODE_PRIVATE);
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
            choose(PALETTE, "Палитра", new String[]{"Системная", "Зелёная", "Бирюзовая", "Фиолетовая", "Синяя"},
                    new String[]{"system", "green", "cyan", "purple", "blue"});
        } else if (position == densityRow) {
            choose(DENSITY, "Плотность", new String[]{"Компактная", "Сбалансированная", "Свободная"},
                    new String[]{"compact", "balanced", "comfortable"});
        } else if (position == structureRow) {
            choose(STRUCTURE, "Структура", new String[]{"Классическая", "Гибридная", "Карточная"},
                    new String[]{"classic", "hybrid", "cards"});
        } else if (position == shapeRow) {
            choose(SHAPE, "Форма интерфейса", new String[]{"Минималистичная", "Смешанная", "Мягкая"},
                    new String[]{"minimal", "mix", "soft"});
        } else if (position == gradientRow) {
            prefs().edit().putBoolean(GRADIENT, !prefs().getBoolean(GRADIENT, true)).apply();
            if (listAdapter != null) listAdapter.notifyItemChanged(gradientRow);
        }
    }

    private void choose(String key, String title, String[] labels, String[] values) {
        String current = prefs().getString(key, defaultValue(key));
        int selected = 0;
        for (int i = 0; i < values.length; i++) {
            if (values[i].equals(current)) {
                selected = i;
                break;
            }
        }
        new AlertDialog.Builder(getParentActivity())
                .setTitle(title)
                .setItems(labels, (dialog, which) -> {
                    prefs().edit().putString(key, values[which]).apply();
                    if (listAdapter != null) listAdapter.notifyDataSetChanged();
                })
                .show();
    }

    private String value(String key, String[] values, String[] labels) {
        String current = prefs().getString(key, defaultValue(key));
        for (int i = 0; i < values.length; i++) {
            if (values[i].equals(current)) return labels[i];
        }
        return labels[0];
    }

    private class ListAdapter extends BaseListAdapter {
        ListAdapter(Context context) {
            super(context);
        }

        @Override
        public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {
            if (holder.getItemViewType() == TYPE_HEADER) {
                ((HeaderCell) holder.itemView).setText("Настрой внешний вид ZetraGram");
            } else if (holder.getItemViewType() == TYPE_TEXT) {
                TextSettingsCell cell = (TextSettingsCell) holder.itemView;
                if (position == paletteRow) {
                    cell.setTextAndValue("Палитра", value(PALETTE,
                            new String[]{"system", "green", "cyan", "purple", "blue"},
                            new String[]{"Системная", "Зелёная", "Бирюзовая", "Фиолетовая", "Синяя"}), true);
                } else if (position == densityRow) {
                    cell.setTextAndValue("Плотность", value(DENSITY,
                            new String[]{"compact", "balanced", "comfortable"},
                            new String[]{"Компактная", "Сбалансированная", "Свободная"}), true);
                } else if (position == structureRow) {
                    cell.setTextAndValue("Структура", value(STRUCTURE,
                            new String[]{"classic", "hybrid", "cards"},
                            new String[]{"Классическая", "Гибридная", "Карточная"}), true);
                } else if (position == shapeRow) {
                    cell.setTextAndValue("Форма интерфейса", value(SHAPE,
                            new String[]{"minimal", "mix", "soft"},
                            new String[]{"Минималистичная", "Смешанная", "Мягкая"}), false);
                }
            } else if (holder.getItemViewType() == TYPE_CHECK) {
                TextCheckCell cell = (TextCheckCell) holder.itemView;
                cell.setTextAndCheck("Адаптивный органический градиент",
                        prefs().getBoolean(GRADIENT, true), false);
            } else if (holder.getItemViewType() == TYPE_INFO_PRIVACY) {
                TextInfoPrivacyCell cell = (TextInfoPrivacyCell) holder.itemView;
                cell.setText("Мягкие цветовые пятна подстраиваются под выбранную палитру. Настройки сохраняются отдельно от Exteraless.");
                cell.setBackground(Theme.getThemedDrawable(mContext, R.drawable.greydivider_bottom,
                        Theme.key_windowBackgroundGrayShadow));
            }
        }

        @Override
        public boolean isEnabled(RecyclerView.ViewHolder holder) {
            int type = holder.getItemViewType();
            return type == TYPE_TEXT || type == TYPE_CHECK;
        }

        @Override
        public int getItemViewType(int position) {
            if (position == headerRow) return TYPE_HEADER;
            if (position == gradientRow) return TYPE_CHECK;
            if (position == footerRow) return TYPE_INFO_PRIVACY;
            return TYPE_TEXT;
        }
    }
}
