import os
import re
import urllib.request

def patch_file(path, fn):
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            txt = f.read()
        new_txt = fn(txt)
        if new_txt != txt:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_txt)

def apply():
    fonts_dir = "TMessagesProj/src/main/assets/fonts"
    os.makedirs(fonts_dir, exist_ok=True)
    gfonts_base = "https://googleapis.com"
    for fname, query in [
        ("sg_euclid.ttf",    "Montserrat:wght@500&subset=cyrillic"),
        ("sg_inter.ttf",     "Inter:wght@500&subset=cyrillic"),
        ("sg_thin.ttf",      "Raleway:wght@300&subset=cyrillic"),
        ("sg_serif.ttf",     "Lora:wght@500&subset=cyrillic"),
        ("sg_jetbrains.ttf", "JetBrains+Mono:wght@500&subset=cyrillic"),
        ("sg_script.ttf",    "Caveat:wght@500&subset=cyrillic"),
    ]:
        try:
            req = urllib.request.Request(gfonts_base + query, headers={"User-Agent": "Android 4.0"})
            css = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")
            m = re.search(r'(https://[^)\s]+\.ttf)', css)
            if m:
                urllib.request.urlretrieve(m.group(1), os.path.join(fonts_dir, fname))
        except Exception:
            pass

    def patch_typeface(s):
        helper_code = '''
    private static int cachedFontMode = -1;
    private static Typeface customReg;
    private static Typeface customBold;

    public static void applyFontToViewTree(android.view.View v) {
        if (v == null) return;
        int mode = ApplicationLoader.applicationContext != null
            ? ApplicationLoader.applicationContext.getSharedPreferences("spacegram_prefs", 0).getInt("font_style", 0) : 0;
        if (v instanceof android.widget.TextView) {
            android.widget.TextView tv = (android.widget.TextView) v;
            Typeface old = tv.getTypeface();
            boolean isBold = old != null && old.isBold();
            if (mode == 0) {
                tv.setTypeface(isBold ? bold() : Typeface.DEFAULT);
            } else {
                Typeface tf = getCustomFont(isBold);
                if (tf != null) tv.setTypeface(tf);
            }
        } else if (v instanceof android.view.ViewGroup) {
            android.view.ViewGroup vg = (android.view.ViewGroup) v;
            for (int i = 0; i < vg.getChildCount(); i++) {
                applyFontToViewTree(vg.getChildAt(i));
            }
        }
    }

    public static void resetCustomFont() {
        cachedFontMode = -1;
        customReg = null;
        customBold = null;
        typefaceCache.clear();
        try {
            Typeface reg = getCustomFont(false);
            Typeface bld = getCustomFont(true);
            for (java.lang.reflect.Field f : org.telegram.ui.ActionBar.Theme.class.getDeclaredFields()) {
                if (!java.lang.reflect.Modifier.isStatic(f.getModifiers())) continue;
                if (f.getType() == android.text.TextPaint.class) {
                    f.setAccessible(true);
                    android.text.TextPaint tp = (android.text.TextPaint) f.get(null);
                    if (tp != null) {
                        boolean isB = f.getName().toLowerCase(java.util.Locale.US).contains("bold")
                                   || (tp.getTypeface() != null && tp.getTypeface().isBold());
                        tp.setTypeface(isB ? (bld != null ? bld : bold()) : (reg != null ? reg : Typeface.DEFAULT));
                    }
                } else if (f.getType() == android.text.TextPaint[].class) {
                    f.setAccessible(true);
                    android.text.TextPaint[] arr = (android.text.TextPaint[]) f.get(null);
                    if (arr != null) {
                        boolean isB = f.getName().toLowerCase(java.util.Locale.US).contains("bold");
                        for (android.text.TextPaint tp : arr) {
                            if (tp != null) {
                                boolean bItem = isB || (tp.getTypeface() != null && tp.getTypeface().isBold());
                                tp.setTypeface(bItem ? (bld != null ? bld : bold()) : (reg != null ? reg : Typeface.DEFAULT));
                            }
                        }
                    }
                }
            }
        } catch (Throwable ignored) {}
    }

    public static Typeface getCustomFontByMode(int mode, boolean bold) {
        if (ApplicationLoader.applicationContext == null || mode == 0) return null;
        try {
            Typeface base = null;
            if (mode == 99) {
                java.io.File cf = new java.io.File(ApplicationLoader.applicationContext.getFilesDir(), "zg_custom_font.ttf");
                if (cf.exists() && cf.length() > 0) base = Typeface.createFromFile(cf);
            } else {
                String file = mode == 1 ? "sg_euclid.ttf" : (mode == 2 ? "sg_inter.ttf" : (mode == 3 ? "sg_thin.ttf" : (mode == 4 ? "sg_serif.ttf" : (mode == 5 ? "sg_jetbrains.ttf" : "sg_script.ttf"))));
                base = Typeface.createFromAsset(ApplicationLoader.applicationContext.getAssets(), "fonts/" + file);
            }
            if (base == null) return null;
            return bold ? Typeface.create(base, Typeface.BOLD) : base;
        } catch (Throwable t) {
            return null;
        }
    }

    private static Typeface getCustomFont(boolean bold) {
        if (ApplicationLoader.applicationContext == null) return null;
        int mode = ApplicationLoader.applicationContext.getSharedPreferences("spacegram_prefs", 0).getInt("font_style", 0);
        if (mode == 0) return null;
        if (mode != cachedFontMode) {
            cachedFontMode = mode;
            customReg = getCustomFontByMode(mode, false);
            customBold = getCustomFontByMode(mode, true);
        }
        return bold ? customBold : customReg;
    }
'''
        s = s.replace("public static Typeface getTypeface(String assetPath) {", helper_code + "\n    public static Typeface getTypeface(String assetPath) {")
        inject = '''
        int sgMode = ApplicationLoader.applicationContext != null
            ? ApplicationLoader.applicationContext.getSharedPreferences("spacegram_prefs", 0).getInt("font_style", 0) : 0;
        if (sgMode != 0) {
            boolean wantBold = assetPath != null && (assetPath.contains("Bold") || assetPath.contains("Medium"));
            Typeface tf = getCustomFont(wantBold);
            if (tf != null) return tf;
        }
'''
        return s.replace("public static Typeface getTypeface(String assetPath) {", "public static Typeface getTypeface(String assetPath) {\n" + inject, 1)

    patch_file("TMessagesProj/src/main/java/org/telegram/messenger/AndroidUtilities.java", patch_typeface)
    patch_file("TMessagesProj/src/main/java/org/telegram/ui/ActionBar/SimpleTextView.java",
               lambda s: s.replace("textPaint.setTypeface(typeface);",
                                   "Typeface sgTf = AndroidUtilities.getTypeface(typeface != null && typeface.isBold() ? \"fonts/rmedium.ttf\" : \"\"); textPaint.setTypeface(sgTf != null ? sgTf : typeface);"))
    patch_file("TMessagesProj/src/main/java/org/telegram/ui/Components/AnimatedTextView.java",
               lambda s: s.replace("textPaint.setTypeface(typeface);",
                                   "Typeface sgTf = AndroidUtilities.getTypeface(typeface != null && typeface.isBold() ? \"fonts/rmedium.ttf\" : \"\"); textPaint.setTypeface(sgTf != null ? sgTf : typeface);")
                          .replace("textPaint.setAntiAlias(true);",
                                   "textPaint.setAntiAlias(true); Typeface sgInitTf = AndroidUtilities.getTypeface(\"\"); if (sgInitTf != null) textPaint.setTypeface(sgInitTf);"))
    patch_file("TMessagesProj/src/main/java/org/telegram/ui/Components/LinkSpanDrawable.java",
               lambda s: s.replace("super(context);",
                                   "super(context); android.graphics.Typeface sgTf = org.telegram.messenger.AndroidUtilities.getTypeface(\"\"); if (sgTf != null) setTypeface(sgTf);"))
    patch_file("TMessagesProj/src/main/java/org/telegram/ui/ActionBar/BaseFragment.java",
               lambda s: s.replace("public void onResume() {",
                                   "public void onResume() {\n        org.telegram.messenger.AndroidUtilities.applyFontToViewTree(fragmentView);"))
    for root, _, files in os.walk("TMessagesProj/src/main/java"):
        for fn in files:
            if fn.endswith((".java", ".kt")) and ("appearance" in root.lower() or "Appearance" in fn or "Navigation" in fn or "MainTabs" in fn or "ChatMessageCell" in fn):
                p = os.path.join(root, fn)
                patch_file(p, lambda s: re.sub(r'"([^"\n]*)[Ee]xteraless([^"\n]*)"', r'"\1ZetraGram\2"', s)
                                         .replace("Typeface.DEFAULT_BOLD", "AndroidUtilities.bold()")
                                         .replace("Typeface.DEFAULT", "AndroidUtilities.getTypeface(\"\")"))

    fonts_java = '''package org.telegram.ui.Components.exteraless;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.text.TextUtils;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.R;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Components.BulletinFactory;
import org.telegram.ui.Components.LayoutHelper;
import org.telegram.ui.Components.RecyclerListView;
import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public class SpaceGramThemesActivity extends BaseNekoSettingsActivity {

    private static final int REQ_PICK_FONT = 7491;

    private static class FontItem {
        final int mode;
        final String title;
        final String subtitle;
        FontItem(int mode, String title, String subtitle) {
            this.mode = mode;
            this.title = title;
            this.subtitle = subtitle;
        }
    }

    private final FontItem[] items = new FontItem[] {
        new FontItem(0,  "Системный",       "Съешь же ещё этих мягких булок..."),
        new FontItem(1,  "Euclid Circular", "Съешь же ещё этих мягких булок..."),
        new FontItem(2,  "Inter",           "Съешь же ещё этих мягких булок..."),
        new FontItem(3,  "Тонкий",          "Съешь же ещё этих мягких булок..."),
        new FontItem(4,  "С засечками",     "Съешь же ещё этих мягких булок..."),
        new FontItem(5,  "Моноширинный",    "Съешь же ещё этих мягких булок..."),
        new FontItem(6,  "Рукописный",      "Съешь же ещё этих мягких булок..."),
        new FontItem(99, "Выбрать .ttf, .otf или .zip", "Свой файл шрифта из памяти"),
    };

    @Override protected String getActionBarTitle() { return "Шрифты"; }
    @Override protected void updateRows() { rowCount = items.length; }
    @Override protected BaseListAdapter createAdapter(Context context) { return new ListAdapter(context); }
    @Override protected void onItemClick(View view, int position, float x, float y) {}

    private int getCurrentFontMode() {
        Context ctx = ApplicationLoader.applicationContext;
        return ctx != null ? ctx.getSharedPreferences("spacegram_prefs", 0).getInt("font_style", 0) : 0;
    }

    private void applyFontMode(int mode) {
        Context ctx = ApplicationLoader.applicationContext != null ? ApplicationLoader.applicationContext : getParentActivity();
        if (ctx == null) return;
        ctx.getSharedPreferences("spacegram_prefs", 0).edit().putInt("font_style", mode).commit();
        AndroidUtilities.resetCustomFont();
        if (parentLayout != null) {
            parentLayout.rebuildAllFragmentViews(true, true);
            AndroidUtilities.applyFontToViewTree(parentLayout.getView());
        }
        if (listView != null && listView.getAdapter() != null) {
            listView.getAdapter().notifyDataSetChanged();
        }
    }

    private void openFontPicker() {
        Activity act = getParentActivity();
        if (act == null) return;
        try {
            Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
            intent.addCategory(Intent.CATEGORY_OPENABLE);
            intent.setType("*/*");
            act.startActivityForResult(intent, REQ_PICK_FONT);
        } catch (Throwable ignored) {}
    }
