package app.zetragram.settings;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RadialGradient;
import android.graphics.Shader;
import android.graphics.Typeface;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.recyclerview.widget.RecyclerView;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.R;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Cells.TextCheckCell;
import org.telegram.ui.Cells.TextInfoPrivacyCell;
import org.telegram.ui.Components.RecyclerListView;

import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;
import tw.nekomimi.nekogram.ui.cells.HeaderCell;
import app.exteraless.appearance.AppearanceConfig;
import app.exteraless.appearance.ZetraGramGradientDrawable;

/** Отдельная панель визуальной системы ZetraGram. Старое оформление Exteraless не затрагивается. */
public class ZetraGramAppearanceActivity extends BaseNekoSettingsActivity {

    private static final int TYPE_PREVIEW = 100;
    private static final int TYPE_OPTION = 101;

    private int headerRow;
    private int enabledRow;
    private int previewRow;
    private int paletteRow;
    private int themeRow;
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

    private String themeValue() {
        return new String[]{"Органическая", "Матовая", "Минималистичная"}[AppearanceConfig.zetraTheme()];
    }

    private String densityValue() {
        int value = AppearanceConfig.zetraDensity.Int();
        return value == 0 ? "Компактная" : value == 2 ? "Свободная" : "Сбалансированная";
    }

    private String structureValue() {
        return AppearanceConfig.zetraStructure() == 1 ? "Карточная" : "Гибридная";
    }

    private String shapeValue() {
        int value = AppearanceConfig.zetraShape.Int();
        return value == 0 ? "Минималистичная" : value == 2 ? "Мягкая" : "Смешанная";
    }

    @Override
    protected void updateRows() {
        super.updateRows();
        headerRow = addRow("header");
        enabledRow = addRow("enabled");
        previewRow = addRow("preview");
        paletteRow = addRow("palette");
        themeRow = addRow("theme");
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
        if (position == enabledRow) {
            AppearanceConfig.zetraEnabled.setConfigBool(!AppearanceConfig.zetraEnabled());
            ZetraGramGradientDrawable.invalidateCurrent();
            org.telegram.messenger.NotificationCenter.getGlobalInstance()
                    .postNotificationName(org.telegram.messenger.NotificationCenter.didSetNewTheme, false, true, true);
            refreshSections();
            refreshPreview();
            if (listAdapter != null) listAdapter.notifyDataSetChanged();
        } else if (position == paletteRow) {
            showPalettePicker();
        } else if (position == themeRow) {
            choose("Тема ZetraGram", new String[]{"Органическая", "Матовая", "Минималистичная"}, which -> {
                AppearanceConfig.zetraTheme.setConfigInt(which);
                ZetraGramGradientDrawable.invalidateCurrent();
                org.telegram.messenger.NotificationCenter.getGlobalInstance()
                        .postNotificationName(org.telegram.messenger.NotificationCenter.didSetNewTheme, false, true, true);
                refreshSections();
                refreshPreview();
            });
        } else if (position == densityRow) {
            choose("Плотность интерфейса", new String[]{"Компактная", "Сбалансированная", "Свободная"}, which -> {
                AppearanceConfig.zetraDensity.setConfigInt(which);
                refreshSections();
            });
        } else if (position == structureRow) {
            choose("Структура элементов", new String[]{"Гибридная", "Карточная"}, which -> {
                AppearanceConfig.zetraStructure.setConfigInt(which);
                refreshSections();
            });
        } else if (position == shapeRow) {
            choose("Форма элементов", new String[]{"Минималистичная", "Смешанная", "Мягкая"}, which -> {
                AppearanceConfig.zetraShape.setConfigInt(which);
                refreshSections();
            });
        } else if (position == gradientRow) {
            AppearanceConfig.zetraGradientEnabled.setConfigBool(!AppearanceConfig.zetraGradientEnabled());
            ZetraGramGradientDrawable.invalidateCurrent();
            if (listAdapter != null) listAdapter.notifyItemChanged(gradientRow);
            refreshPreview();
        }
    }

    private AlertDialog paletteDialog;

    private void showPalettePicker() {
        final String[] names = {"Системная", "Лесная", "Бирюзовая", "Сливовая", "Океан"};
        final int[][] colors = {
                {0xff2b8b53, 0xff83b58a, 0xffc4d6a5},
                {0xff28744d, 0xff70a77a, 0xffb5c99a},
                {0xff238b97, 0xff69b9b1, 0xffb2d8c8},
                {0xff6f53a3, 0xffa58ac7, 0xffd5bddb},
                {0xff3669b1, 0xff75a4d5, 0xffb9d1e8}
        };
        LinearLayout grid = new LinearLayout(getParentActivity());
        grid.setOrientation(LinearLayout.VERTICAL);
        grid.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(12), AndroidUtilities.dp(16), AndroidUtilities.dp(12));
        for (int row = 0; row < 3; row++) {
            LinearLayout line = new LinearLayout(getParentActivity());
            line.setGravity(Gravity.CENTER);
            for (int col = 0; col < 2; col++) {
                final int index = row * 2 + col;
                if (index >= names.length) break;
                TextView item = new TextView(getParentActivity());
                item.setText(names[index] + (AppearanceConfig.zetraPalette() == index ? "  ✓" : ""));
                item.setTextColor(Color.WHITE);
                item.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14);
                item.setGravity(Gravity.CENTER);
                android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT, colors[index]);
                bg.setCornerRadius(AndroidUtilities.dp(14));
                item.setBackground(bg);
                LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, AndroidUtilities.dp(58), 1);
                lp.setMargins(AndroidUtilities.dp(5), AndroidUtilities.dp(5), AndroidUtilities.dp(5), AndroidUtilities.dp(5));
                line.addView(item, lp);
                item.setOnClickListener(v -> {
                    AppearanceConfig.zetraPalette.setConfigInt(index);
                    ZetraGramGradientDrawable.invalidateCurrent();
                    org.telegram.messenger.NotificationCenter.getGlobalInstance()
                            .postNotificationName(org.telegram.messenger.NotificationCenter.didSetNewTheme, false, true, true);
                    refreshPreview();
                    if (listAdapter != null) listAdapter.notifyDataSetChanged();
                    paletteDialog.dismiss();
                });
            }
            grid.addView(line, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, AndroidUtilities.dp(68)));
        }
        paletteDialog = new AlertDialog.Builder(getParentActivity()).setTitle("Палитра ZetraGram")
                .setView(grid).setNegativeButton("Закрыть", null).create();
        paletteDialog.show();
    }

    private interface ChoiceCallback {
        void onSelected(int which);
    }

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
            int radius = AppearanceConfig.zetraShape.Int() == 0 ? AndroidUtilities.dp(12)
                    : AppearanceConfig.zetraShape.Int() == 2 ? AndroidUtilities.dp(26) : AndroidUtilities.dp(20);
            listView.setSections(AndroidUtilities.dp(AppearanceConfig.zetraDensitySpacing()), radius, true);
            listView.invalidateItemDecorations();
            listView.invalidate();
        }
        if (listAdapter != null) listAdapter.notifyDataSetChanged();
    }

    private void refreshPreview() {
        if (listView != null) {
            RecyclerView.ViewHolder holder = listView.findViewHolderForAdapterPosition(previewRow);
            if (holder != null) holder.itemView.invalidate();
        }
    }

    private class ListAdapter extends BaseListAdapter {
        ListAdapter(Context context) {
            super(context);
        }

        @Override
        public RecyclerView.ViewHolder onCreateViewHolder(ViewGroup parent, int viewType) {
            if (viewType == TYPE_PREVIEW) {
                PreviewCell cell = new PreviewCell(mContext);
                cell.setLayoutParams(new RecyclerView.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, AndroidUtilities.dp(218)));
                cell.setTag(RecyclerListView.TAG_NOT_SECTION);
                return new RecyclerListView.Holder(cell);
            } else if (viewType == TYPE_OPTION) {
                OptionCell cell = new OptionCell(mContext);
                cell.setLayoutParams(new RecyclerView.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, AndroidUtilities.dp(72)));
                return new RecyclerListView.Holder(cell);
            }
            return super.onCreateViewHolder(parent, viewType);
        }

        @Override
        public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {
            int type = holder.getItemViewType();
            if (type == TYPE_PREVIEW) {
                holder.itemView.invalidate();
            } else if (type == TYPE_OPTION) {
                OptionCell cell = (OptionCell) holder.itemView;
                if (position == paletteRow) {
                    cell.setData("Палитра", "Сочетание акцентных оттенков", paletteValue());
                } else if (position == themeRow) {
                    cell.setData("Тема", "Общий характер оформления", themeValue());
                } else if (position == densityRow) {
                    cell.setData("Плотность", "Расстояния и ритм интерфейса", densityValue());
                } else if (position == structureRow) {
                    cell.setData("Структура", "Разделители и группировка блоков", structureValue());
                } else if (position == shapeRow) {
                    cell.setData("Форма элементов", "Радиусы карточек, кнопок и аватаров", shapeValue());
                }
            } else if (type == TYPE_HEADER) {
                ((HeaderCell) holder.itemView).setText("СИСТЕМА ОФОРМЛЕНИЯ");
            } else if (type == TYPE_CHECK) {
                TextCheckCell check = (TextCheckCell) holder.itemView;
                if (position == enabledRow) {
                    check.setTextAndCheck("Оформление ZetraGram", AppearanceConfig.zetraEnabled(), false);
                } else {
                    check.setTextAndCheck("Органический градиент", AppearanceConfig.zetraGradientEnabled(), false);
                }
            } else if (type == TYPE_INFO_PRIVACY) {
                TextInfoPrivacyCell cell = (TextInfoPrivacyCell) holder.itemView;
                cell.setText("Мягкие размытые цветовые пятна — фирменный акцент ZetraGram. Они не должны перекрывать содержимое, обои чатов или собственные фоны экранов.");
                cell.setBackground(Theme.getThemedDrawable(mContext, R.drawable.greydivider_bottom,
                        Theme.key_windowBackgroundGrayShadow));
            }
        }

        @Override
        public boolean isEnabled(RecyclerView.ViewHolder holder) {
            int type = holder.getItemViewType();
            return type == TYPE_OPTION || type == TYPE_CHECK;
        }

        @Override
        public int getItemViewType(int position) {
            if (position == headerRow) return TYPE_HEADER;
            if (position == previewRow) return TYPE_PREVIEW;
            if (position == paletteRow || position == themeRow || position == densityRow || position == structureRow || position == shapeRow) {
                return TYPE_OPTION;
            }
            if (position == enabledRow || position == gradientRow) return TYPE_CHECK;
            if (position == footerRow) return TYPE_INFO_PRIVACY;
            return TYPE_SHADOW;
        }
    }

    /** Компактная живая карточка-превью вместо набора голых технических переключателей. */
    private static class PreviewCell extends View {
        private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Path clip = new Path();

        PreviewCell(Context context) {
            super(context);
            setLayerType(View.LAYER_TYPE_SOFTWARE, null);
        }

        private int accent() {
            switch (AppearanceConfig.zetraPalette()) {
                case 1: return Color.rgb(40, 116, 77);
                case 2: return Color.rgb(35, 139, 151);
                case 3: return Color.rgb(111, 83, 163);
                case 4: return Color.rgb(54, 105, 177);
                default: return Theme.isCurrentThemeDark()
                        ? Color.rgb(65, 145, 98) : Color.rgb(43, 139, 83);
            }
        }

        private void rounded(Canvas canvas, float left, float top, float right, float bottom, float radius, int color) {
            paint.setShader(null);
            paint.setColor(color);
            canvas.drawRoundRect(left, top, right, bottom, radius, radius, paint);
        }

        @Override
        protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            float d = getResources().getDisplayMetrics().density;
            float w = getWidth();
            float h = getHeight();
            float l = 16 * d;
            float r = w - 16 * d;
            float top = 7 * d;
            float bottom = h - 7 * d;
            boolean dark = Theme.isCurrentThemeDark();
            int accent = accent();
            int panel = Theme.getColor(Theme.key_windowBackgroundWhite);
            int primary = Theme.getColor(Theme.key_windowBackgroundWhiteBlackText);
            int secondary = Theme.getColor(Theme.key_windowBackgroundWhiteGrayText2);
            int card = AppearanceConfig.zetraTheme() == 1
                    ? (dark ? Color.rgb(29, 34, 31) : Color.rgb(244, 247, 243))
                    : AppearanceConfig.zetraTheme() == 2
                    ? (dark ? Color.rgb(32, 32, 32) : Color.rgb(255, 255, 255))
                    : (dark ? Color.rgb(36, 39, 38) : Color.rgb(250, 251, 249));

            rounded(canvas, l, top, r, bottom, 22 * d, panel);
            canvas.save();
            clip.reset();
            clip.addRoundRect(l, top, r, bottom, 22 * d, 22 * d, Path.Direction.CW);
            canvas.clipPath(clip);

            if (AppearanceConfig.zetraGradientEnabled()) {
                paint.setShader(new RadialGradient(l + (r-l)*0.20f, top + 20*d, 145*d,
                        new int[]{(accent & 0x00ffffff) | 0x35000000, Color.TRANSPARENT},
                        null, Shader.TileMode.CLAMP));
                canvas.drawRect(l, top, r, top + 115*d, paint);
                paint.setShader(new RadialGradient(r - 8*d, top + 72*d, 110*d,
                        new int[]{(accent & 0x00ffffff) | 0x22000000, Color.TRANSPARENT},
                        null, Shader.TileMode.CLAMP));
                canvas.drawRect(l, top, r, top + 145*d, paint);
                paint.setShader(null);
            }

            paint.setColor(primary);
            paint.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
            paint.setTextSize(17*d);
            canvas.drawText("ZetraGram", l + 18*d, top + 31*d, paint);
            paint.setColor(secondary);
            paint.setTypeface(Typeface.create("sans-serif", Typeface.NORMAL));
            paint.setTextSize(11*d);
            canvas.drawText("ЕДИНАЯ ВИЗУАЛЬНАЯ СИСТЕМА", l + 18*d, top + 49*d, paint);

            float cardTop = top + 67*d;
            rounded(canvas, l + 12*d, cardTop, r - 12*d, bottom - 12*d, 15*d, card);
            paint.setColor(accent);
            canvas.drawCircle(l + 34*d, cardTop + 29*d, 13*d, paint);
            paint.setColor(Color.WHITE);
            paint.setTextSize(10*d);
            paint.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
            canvas.drawText("Z", l + 30.5f*d, cardTop + 32.5f*d, paint);

            rounded(canvas, l + 56*d, cardTop + 16*d, l + 154*d, cardTop + 21*d, 3*d,
                    dark ? 0xffd5d9d6 : 0xff49534c);
            rounded(canvas, l + 56*d, cardTop + 27*d, l + 210*d, cardTop + 31*d, 2*d,
                    dark ? 0xff626a65 : 0xffc7cec9);

            float secondTop = cardTop + 57*d;
            paint.setColor(accent);
            paint.setAlpha(220);
            canvas.drawCircle(l + 34*d, secondTop + 1*d, 13*d, paint);
            paint.setAlpha(255);
            rounded(canvas, l + 56*d, secondTop - 8*d, l + 175*d, secondTop - 3*d, 3*d,
                    dark ? 0xffd5d9d6 : 0xff49534c);
            rounded(canvas, l + 56*d, secondTop + 3*d, l + 245*d, secondTop + 7*d, 2*d,
                    dark ? 0xff626a65 : 0xffc7cec9);

            canvas.restore();
        }
    }

    private static class OptionCell extends FrameLayout {
        private final TextView title;
        private final TextView description;
        private final TextView value;
        private final TextView arrow;

        OptionCell(Context context) {
            super(context);
            setBackgroundColor(Color.TRANSPARENT);
            title = new TextView(context);
            title.setTextSize(TypedValue.COMPLEX_UNIT_SP, 15);
            title.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
            title.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
            LayoutParams titleLp = new LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT, Gravity.TOP | Gravity.LEFT);
            titleLp.leftMargin = AndroidUtilities.dp(20);
            titleLp.topMargin = AndroidUtilities.dp(13);
            addView(title, titleLp);

            description = new TextView(context);
            description.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12);
            description.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText2));
            LayoutParams descLp = new LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT, Gravity.TOP | Gravity.LEFT);
            descLp.leftMargin = AndroidUtilities.dp(20);
            descLp.topMargin = AndroidUtilities.dp(38);
            addView(description, descLp);

            value = new TextView(context);
            value.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12);
            value.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteValueText));
            value.setGravity(Gravity.RIGHT | Gravity.CENTER_VERTICAL);
            LayoutParams valueLp = new LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.MATCH_PARENT, Gravity.RIGHT | Gravity.CENTER_VERTICAL);
            valueLp.rightMargin = AndroidUtilities.dp(34);
            addView(value, valueLp);

            arrow = new TextView(context);
            arrow.setText("›");
            arrow.setTextSize(TypedValue.COMPLEX_UNIT_SP, 24);
            arrow.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText2));
            arrow.setGravity(Gravity.CENTER);
            LayoutParams arrowLp = new LayoutParams(AndroidUtilities.dp(24), LayoutParams.MATCH_PARENT, Gravity.RIGHT | Gravity.CENTER_VERTICAL);
            arrowLp.rightMargin = AndroidUtilities.dp(8);
            addView(arrow, arrowLp);
        }

        void setData(String titleText, String descriptionText, String valueText) {
            title.setText(titleText);
            description.setText(descriptionText);
            value.setText(valueText);
        }
    }
}
