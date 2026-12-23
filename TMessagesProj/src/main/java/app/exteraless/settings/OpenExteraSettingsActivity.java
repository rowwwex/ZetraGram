package app.exteraless.settings;

import android.content.Context;
import android.graphics.Typeface;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.recyclerview.widget.RecyclerView;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.BuildVars;
import org.telegram.messenger.R;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Cells.TextCell;
import org.telegram.ui.Components.LayoutHelper;
import org.telegram.ui.Components.RecyclerListView;

import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;
import tw.nekomimi.nekogram.ui.cells.HeaderCell;

public class OpenExteraSettingsActivity extends BaseNekoSettingsActivity {

    private static final int TYPE_BRAND = 100;

    private int brandRow;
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
        brandRow = addRow("zgBrand");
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
        adminRow = ForkInfoActivity.isOwnerAccount() ? addRow("zgAdmin") : -1;
        chatsRow = addRow("zgChats");
        pluginsRow = addRow("zgPlugins");
        otherRow = addRow("zgOther");
        ringRow = addRow("zgRing");
        musicRow = addRow("zgMusic");
        bottomShadowRow = addRow();
    }

    @Override
    protected String getActionBarTitle() {
        return "ZetraGram";
    }

    @Override
    protected String getKey() {
        return "ZetraGram_root";
    }

    @Override
    protected BaseListAdapter createAdapter(Context context) {
        return new ListAdapter(context);
    }

    private void checkUpdates() {
        try {
            app.exteraless.updater.GitHubUpdater.check(true);
        } catch (Throwable t) {
            try {
                ZgBadgeStore.showWhatsNewDialog(getParentActivity());
            } catch (Throwable ignored) {
            }
        }
    }

    @Override
    protected void onItemClick(View view, int position, float x, float y) {
        if (position == brandRow) {
            checkUpdates();
        } else if (position == forkInfoRow) {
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
        } else if (adminRow >= 0 && position == adminRow) {
            presentFragment(new ZgControlActivity());
        } else if (position == chatsRow) {
            presentFragment(new OpenExteraChatsActivity());
        } else if (position == pluginsRow) {
            presentFragment(new app.exteraless.plugins.ui.PluginsActivity());
        } else if (position == ringRow) {
            showRingHoursSlider();
        } else if (position == musicRow) {
            presentFragment(new org.telegram.ui.MusicActivity());
        } else if (position == otherRow) {
            presentFragment(new OpenExteraOtherActivity());
        }
    }


    private void showRingHoursSlider() {
        if (getParentActivity() == null) return;
        android.widget.LinearLayout wrap = new android.widget.LinearLayout(getParentActivity());
        wrap.setOrientation(android.widget.LinearLayout.VERTICAL);
        int pad = AndroidUtilities.dp(20);
        wrap.setPadding(pad, pad, pad, 0);
        android.widget.TextView label = new android.widget.TextView(getParentActivity());
        int cur = org.telegram.zg.ZgUnansweredRingHelper.getHours();
        label.setText(cur <= 0 ? "Выкл" : ("Через " + cur + " ч без ответа"));
        label.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
        label.setTextSize(16);
        wrap.addView(label);
        android.widget.SeekBar sb = new android.widget.SeekBar(getParentActivity());
        sb.setMax(72);
        sb.setProgress(cur);
        sb.setOnSeekBarChangeListener(new android.widget.SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(android.widget.SeekBar seekBar, int progress, boolean fromUser) {
                label.setText(progress <= 0 ? "Выкл" : ("Через " + progress + " ч без ответа"));
            }
            @Override public void onStartTrackingTouch(android.widget.SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(android.widget.SeekBar seekBar) {}
        });
        wrap.addView(sb, new android.widget.LinearLayout.LayoutParams(-1, -2));
        new AlertDialog.Builder(getParentActivity())
            .setTitle("Кольцо неответа")
            .setView(wrap)
            .setPositiveButton("Готово", (d, w) -> {
                org.telegram.zg.ZgUnansweredRingHelper.setHours(sb.getProgress());
                if (listAdapter != null) AndroidUtilities.runOnUIThread(() -> {
                    try { listAdapter.notifyDataSetChanged(); } catch (Throwable ignored) {}
                });
            })
            .setNegativeButton("Отмена", null)
            .show();
    }

    private class ListAdapter extends BaseListAdapter {
        public ListAdapter(Context context) {
            super(context);
        }

        @Override
        public int getItemViewType(int position) {
            if (position == brandRow) return TYPE_BRAND;
            if (position == clientHeaderRow || position == updateHeaderRow || position == categoriesHeaderRow) {
                return TYPE_HEADER;
            }
            if (position == bottomShadowRow) return TYPE_SHADOW;
            return TYPE_TEXT;
        }

        @Override
        public boolean isEnabled(RecyclerView.ViewHolder holder) {
            int t = holder.getItemViewType();
            return t == TYPE_TEXT || t == TYPE_BRAND;
        }

        @Override
        public RecyclerView.ViewHolder onCreateViewHolder(ViewGroup parent, int viewType) {
            if (viewType == TYPE_BRAND) {
                Context ctx = mContext;
                LinearLayout box = new LinearLayout(ctx);
                box.setOrientation(LinearLayout.VERTICAL);
                box.setGravity(Gravity.CENTER_HORIZONTAL);
                box.setLayoutParams(new RecyclerView.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
                box.setPadding(0, AndroidUtilities.dp(16), 0, AndroidUtilities.dp(8));
                box.setTag(RecyclerListView.TAG_NOT_SECTION);

                ImageView icon = new ImageView(ctx);
                icon.setTag("zg_brand_icon");
                int sz = AndroidUtilities.dp(72);
                LinearLayout.LayoutParams ip = new LinearLayout.LayoutParams(sz, sz);
                ip.gravity = Gravity.CENTER_HORIZONTAL;
                icon.setLayoutParams(ip);
                icon.setScaleType(ImageView.ScaleType.CENTER_CROP);
                try {
                    int _ic = icon.getContext().getResources().getIdentifier(
                            "ic_launcher", "mipmap", icon.getContext().getPackageName());
                    if (_ic == 0) {
                        _ic = icon.getContext().getResources().getIdentifier(
                                "ic_launcher", "drawable", icon.getContext().getPackageName());
                    }
                    if (_ic != 0) icon.setImageResource(_ic);
                } catch (Throwable ignored) {
                }
                box.addView(icon);

                TextView title = new TextView(ctx);
                title.setTag("zg_brand_title");
                title.setText("ZetraGram");
                title.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18);
                title.setTypeface(Typeface.DEFAULT_BOLD);
                title.setTextColor(getThemedColor(Theme.key_windowBackgroundWhiteBlackText));
                title.setGravity(Gravity.CENTER);
                LinearLayout.LayoutParams tp = new LinearLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
                tp.topMargin = AndroidUtilities.dp(10);
                title.setLayoutParams(tp);
                box.addView(title);

                TextView ver = new TextView(ctx);
                ver.setTag("zg_brand_ver");
                String v = "ZetraGram";
                try {
                    String vn = org.telegram.messenger.BuildConfig.VERSION_NAME;
                    if (vn != null && vn.length() > 0) v = vn;
                } catch (Throwable ignored) {
                }
                try {
                    int vc = org.telegram.messenger.BuildConfig.VERSION_CODE;
                    if (vc > 0) v = v + " (" + vc + ")";
                } catch (Throwable ignored) {
                }
                try {
                    java.lang.reflect.Field f = BuildVars.class.getDeclaredField("BUILD_VERSION_STRING");
                    f.setAccessible(true);
                    Object o = f.get(null);
                    if (o != null) {
                        String s = String.valueOf(o);
                        if (s.length() > 0) v = "ZetraGram " + s;
                    }
                } catch (Throwable ignored) {
                }
                try {
                    java.lang.reflect.Field f = BuildVars.class.getDeclaredField("BUILD_HASH");
                    f.setAccessible(true);
                    Object h = f.get(null);
                    if (h != null) {
                        String hs = String.valueOf(h);
                        if (hs.length() > 7) hs = hs.substring(0, 7);
                        if (hs.length() > 0) v = v + " · " + hs;
                    }
                } catch (Throwable ignored) {
                }
                ver.setText(v);
                ver.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
                ver.setTextColor(getThemedColor(Theme.key_windowBackgroundWhiteGrayText));
                ver.setGravity(Gravity.CENTER);
                LinearLayout.LayoutParams vp = new LinearLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
                vp.topMargin = AndroidUtilities.dp(4);
                ver.setLayoutParams(vp);
                box.addView(ver);

                return new RecyclerListView.Holder(box);
            }
            return super.onCreateViewHolder(parent, viewType);
        }

        @Override
        public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {
            try {
                int vt = holder.getItemViewType();
                if (vt == TYPE_BRAND) {
                    // static content created in onCreateViewHolder
                    return;
                }
                if (vt == TYPE_HEADER) {
                    HeaderCell cell = (HeaderCell) holder.itemView;
                    if (position == clientHeaderRow) cell.setText("О клиенте");
                    else if (position == updateHeaderRow) cell.setText("Об обновлении");
                    else if (position == categoriesHeaderRow) cell.setText("Категории");
                } else if (vt == TYPE_TEXT) {
                    TextCell cell = (TextCell) holder.itemView;
                    if (position == forkInfoRow) {
                        cell.setTextAndIcon("Архитектура и сведения", R.drawable.msg_language, true);
                    } else if (position == changelogRow) {
                        cell.setTextAndIcon("Что нового?", R.drawable.msg_notifications, false);
                    } else if (position == generalRow) {
                        cell.setTextAndIcon("Основные", R.drawable.msg_media, true);
                    } else if (position == appearRow) {
                        cell.setTextAndIcon("Внешний вид", R.drawable.msg_theme, true);
                    } else if (position == profileCustRow) {
                        cell.setTextAndIcon("Кастомизация профиля", R.drawable.msg_gallery, true);
                    } else if (position == zgAccountRow) {
                        cell.setTextAndIcon("Аккаунт ZetraGram", R.drawable.msg_bot, true);
                    } else if (position == glassRow) {
                        cell.setTextAndIcon("Жидкое стекло", R.drawable.msg_theme, true);
                    } else if (position == fontsRow) {
                        cell.setTextAndIcon("Шрифты", R.drawable.msg_media, true);
                    } else if (adminRow >= 0 && position == adminRow) {
                        cell.setTextAndIcon("Админ-панель", R.drawable.msg_secret, true);
                    } else if (position == chatsRow) {
                        cell.setTextAndIcon("Чаты", R.drawable.msg_discussion, true);
                    } else if (position == pluginsRow) {
                        cell.setTextAndIcon("Плагины", R.drawable.msg_plugins, true);
                    } else if (position == ringRow) {
                        cell.setTextAndValue(
                                "Кольцо неответа",
                                org.telegram.zg.ZgUnansweredRingHelper.hoursLabel(),
                                true);
                    } else if (position == musicRow) {
                        cell.setTextAndIcon("Музыка", R.drawable.msg_media, true);
                    } else if (position == otherRow) {
                        cell.setTextAndIcon("Ещё", R.drawable.msg_fave, false);
                    }
                    cell.setImageLeft(21);
                    cell.setOffsetFromImage(71);
                }
            } catch (Throwable ignored) {
            }
        }
    }
}

class ZgArchInfoActivity extends BaseNekoSettingsActivity {
    private int h1, baseRow, h2, chanRow, h3, authorRow, h4, srcRow;

    @Override
    protected void updateRows() {
        super.updateRows();
        h1 = addRow("h1");
        baseRow = addRow("base");
        h2 = addRow("h2");
        chanRow = addRow("chan");
        h3 = addRow("h3");
        authorRow = addRow("author");
        h4 = addRow("h4");
        srcRow = addRow("src");
    }

    @Override
    protected String getActionBarTitle() {
        return "Архитектура и сведения";
    }

    @Override
    protected String getKey() {
        return "ZetraGram_arch";
    }

    @Override
    protected BaseListAdapter createAdapter(Context context) {
        return new ListAdapter(context);
    }

    private void open(String url) {
        if (getParentActivity() != null) {
            org.telegram.messenger.browser.Browser.openUrl(getParentActivity(), url);
        }
    }

    @Override
    protected void onItemClick(View view, int position, float x, float y) {
        if (position == baseRow) open("https://github.com/exteraless/exteraless");
        else if (position == chanRow) open("https://t.me/exteraless");
        else if (position == authorRow) open("https://t.me/ZetraGram");
        else if (position == srcRow) open("https://github.com/rowwwex/ZetraGram");
    }

    private class ListAdapter extends BaseListAdapter {
        public ListAdapter(Context context) {
            super(context);
        }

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
                if (position == baseRow) cell.setTextAndValue("exteraless", "Перейти на GitHub", true);
                else if (position == chanRow) cell.setTextAndValue("Перейти", "@exteraless", true);
                else if (position == authorRow) cell.setTextAndValue("Перейти", "@ZetraGram", true);
                else if (position == srcRow) cell.setText("Перейти на GitHub", true);
            }
        }

        @Override
        public boolean isEnabled(RecyclerView.ViewHolder holder) {
            return holder.getItemViewType() == TYPE_TEXT;
        }

        @Override
        public int getItemViewType(int position) {
            if (position == h1 || position == h2 || position == h3 || position == h4) return TYPE_HEADER;
            return TYPE_TEXT;
        }
    }
}
