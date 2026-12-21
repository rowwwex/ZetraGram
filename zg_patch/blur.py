import os
import re

def _read(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()

def _write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)

GLASS_HELPER = '''package org.telegram.zg;
import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.view.View;
import android.view.ViewGroup;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ApplicationLoader;

public class ZgGlass {
    public static SharedPreferences prefs() {
        return ApplicationLoader.applicationContext.getSharedPreferences("zgconfig", Context.MODE_PRIVATE);
    }
    public static boolean enabled() { return prefs().getBoolean("zg_liquid_glass", false); }
    public static int opacity() { return prefs().getInt("zg_panel_opacity", 70); }
    public static int edge() { return prefs().getInt("zg_liquid_edge", 10); }

    public static void draw(ViewGroup root, Canvas canvas) {
        if (!enabled() || root == null) return;
        int alpha = (int) (opacity() * 255 / 100f);
        Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        p.setColor((alpha << 24) | 0x00121212);
        float r = AndroidUtilities.dp(edge());
        View ab = findBar(root, true);
        if (ab != null && ab.getHeight() > 0) {
            canvas.drawRoundRect(new RectF(ab.getLeft(), ab.getTop(), ab.getRight(), ab.getBottom()), r, r, p);
        }
        View bb = findBar(root, false);
        if (bb != null && bb.getHeight() > 0) {
            canvas.drawRoundRect(new RectF(bb.getLeft(), bb.getTop(), bb.getRight(), bb.getBottom()), r, r, p);
        }
    }
    private static View findBar(View v, boolean action) {
        if (action) {
            if (v instanceof org.telegram.ui.ActionBar.ActionBar) return v;
        } else {
            String n = v.getClass().getSimpleName();
            if (n.contains("BottomBar") || n.contains("TabBar") || n.contains("NavigationBar")) return v;
        }
        if (v instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) {
                View r = findBar(g.getChildAt(i), action);
                if (r != null) return r;
            }
        }
        return null;
    }
}
'''

GLASS_ACTIVITY = '''package app.exteraless.settings;
import android.content.Context;
import android.content.SharedPreferences;
import android.view.View;
import android.widget.SeekBar;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.Cells.HeaderCell;
import org.telegram.ui.Cells.TextCheckCell;
import org.telegram.ui.Cells.TextSettingsCell;
import org.telegram.ui.Components.LayoutHelper;
import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;

public class ZgGlassActivity extends BaseNekoSettingsActivity {
    private int header, toggleRow, opacityRow, edgeRow, d1;

    private SharedPreferences p() { return org.telegram.zg.ZgGlass.prefs(); }

    @Override protected void updateRows() {
        super.updateRows();
        header = addRow("header");
        toggleRow = addRow("toggle");
        opacityRow = addRow("opacity");
        edgeRow = addRow("edge");
        d1 = addRow();
    }
    @Override protected String getActionBarTitle() { return "Жидкое стекло"; }
    @Override protected String getKey() { return "ZetraGram_glass"; }
    @Override protected BaseListAdapter createAdapter(Context context) { return new ListAdapter(context); }

    private void slider(String title, String key, int def, int max) {
        if (getParentActivity() == null) return;
        SeekBar sb = new SeekBar(getParentActivity());
        sb.setMax(max);
        sb.setProgress(p().getInt(key, def));
        int pad = AndroidUtilities.dp(20);
        android.widget.LinearLayout wrap = new android.widget.LinearLayout(getParentActivity());
        wrap.setOrientation(android.widget.LinearLayout.VERTICAL);
        wrap.setPadding(pad, pad / 2, pad, pad);
        wrap.addView(sb, new android.widget.LinearLayout.LayoutParams(-1, -2));
        new AlertDialog.Builder(getParentActivity()).setTitle(title).setView(wrap)
            .setPositiveButton("Готово", (d, w) -> {
                p().edit().putInt(key, sb.getProgress()).apply();
                if (listView != null && listView.getAdapter() != null) listView.getAdapter().notifyDataSetChanged();
            }).setNegativeButton("Отмена", null).show();
    }

    @Override protected void onItemClick(View view, int position, float x, float y) {
        if (position == toggleRow) {
            boolean on = !p().getBoolean("zg_liquid_glass", false);
            p().edit().putBoolean("zg_liquid_glass", on).apply();
            if (view instanceof TextCheckCell) ((TextCheckCell) view).setChecked(on);
        } else if (position == opacityRow) {
            slider("Плотность подложек", "zg_panel_opacity", 70, 100);
        } else if (position == edgeRow) {
            slider("Скругление краёв", "zg_liquid_edge", 10, 30);
        }
    }

    private class ListAdapter extends BaseListAdapter {
        public ListAdapter(Context context) { super(context); }
        @Override public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {
            int vt = holder.getItemViewType();
            if (vt == TYPE_HEADER) {
                ((HeaderCell) holder.itemView).setText("Панели и эффекты");
            } else if (vt == TYPE_CHECK) {
                ((TextCheckCell) holder.itemView).setTextAndCheck("Жидкое стекло", p().getBoolean("zg_liquid_glass", false), true);
            } else if (vt == TYPE_TEXT) {
                TextSettingsCell c = (TextSettingsCell) holder.itemView;
                if (position == opacityRow) c.setTextAndValue("Плотность подложек", String.valueOf(p().getInt("zg_panel_opacity", 70)), true);
                else if (position == edgeRow) c.setTextAndValue("Скругление краёв", String.valueOf(p().getInt("zg_liquid_edge", 10)), false);
            }
        }
        @Override public boolean isEnabled(RecyclerView.ViewHolder holder) { int vt = holder.getItemViewType(); return vt == TYPE_TEXT || vt == TYPE_CHECK; }
        @Override public int getItemViewType(int position) {
            if (position == header) return TYPE_HEADER;
            if (position == toggleRow) return TYPE_CHECK;
            if (position == d1) return TYPE_SHADOW;
            return TYPE_TEXT;
        }
    }
}
'''

def apply():
    _write("TMessagesProj/src/main/java/org/telegram/zg/ZgGlass.java", GLASS_HELPER)
    _write("TMessagesProj/src/main/java/app/exteraless/settings/ZgGlassActivity.java", GLASS_ACTIVITY)

    snfl = "TMessagesProj/src/main/java/org/telegram/ui/Components/SizeNotifierFrameLayout.java"
    if os.path.exists(snfl):
        s = _read(snfl)
        marker = "protected void dispatchDraw(Canvas canvas) {"
        hook = "org.telegram.zg.ZgGlass.draw(this, canvas);"
        if marker in s and hook not in s:
            s = s.replace(marker, marker + "\n        " + hook, 1)
            _write(snfl, s)
