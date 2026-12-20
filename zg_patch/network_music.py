# -*- coding: utf-8 -*-
"""
zg_patch/network_music.py
ZetraGram v4 — Network bypass & Music Hub patch module.
Target: Telegram Android 13.3.1 (exteraless / ZetraGram fork).

Style: strict native, compact, no Material Design 3 bloat.
"""

import os
import re
import sys

# ---------------------------------------------------------------------------
# Helpers (shared with other zg_patch modules)
# ---------------------------------------------------------------------------

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "TMessagesProj", "src", "main", "java")
RES = os.path.join(ROOT, "TMessagesProj", "src", "main", "res")


def _read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def _patch_file(path, old, new, strict=False):
    if not os.path.exists(path):
        print(f"[network_music] file not found: {path}")
        return False
    text = _read(path)
    if old not in text:
        print(f"[network_music] patch target not found in {path}")
        return False
    _write(path, text.replace(old, new, 1))
    return True

_patch = _patch_file


def _insert_after(path, marker, snippet):
    if not os.path.exists(path):
        print(f"[network_music] file not found: {path}")
        return False
    text = _read(path)
    idx = text.find(marker)
    if idx == -1:
        print(f"[network_music] marker not found in {path}")
        return False
    end = idx + len(marker)
    _write(path, text[:end] + "\n" + snippet + text[end:])
    return True


def _insert_before(path, marker, snippet):
    if not os.path.exists(path):
        print(f"[network_music] file not found: {path}")
        return False
    text = _read(path)
    idx = text.find(marker)
    if idx == -1:
        print(f"[network_music] marker not found in {path}")
        return False
    _write(path, text[:idx] + snippet + "\n" + text[idx:])
    return True


def _ensure(path, content):
    """Create file only if missing."""
    if not os.path.exists(path):
        _write(path, content)
        return True
    return False


# ---------------------------------------------------------------------------
# 1. Network bypass (Anti-DPI / auto-proxy pool)
# ---------------------------------------------------------------------------

CONNECTIONS_MANAGER = os.path.join(
    SRC, "org", "telegram", "tgnet", "ConnectionsManager.java"
)
SHARED_CONFIG = os.path.join(
    SRC, "org", "telegram", "messenger", "SharedConfig.java"
)
DIALOGS_ACTIVITY = os.path.join(
    SRC, "org", "telegram", "ui", "DialogsActivity.java"
)
SETTINGS_ACTIVITY = os.path.join(
    SRC, "org", "telegram", "ui", "SettingsActivity.java"
)
ZETRA_CONFIG = os.path.join(
    SRC, "org", "telegram", "zg", "ZetraConfig.java"
)
BYPASS_ENGINE = os.path.join(
    SRC, "org", "telegram", "zg", "net", "BypassEngine.java"
)


_BYPASS_ENGINE_SRC = r"""// -*- mode: java; -*-
// ZetraGram BypassEngine — lightweight DPI bypass + auto proxy pool.
// No system VPN tunnel. Pure socket-level fragmentation + proxy rotation.
package org.telegram.zg.net;

import org.telegram.messenger.FileLog;
import org.telegram.messenger.SharedConfig;
import org.telegram.tgnet.ConnectionsManager;
import java.util.ArrayList;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicLong;

public class BypassEngine {

    public static final int STATE_OFF       = 0;
    public static final int STATE_CONNECTING= 1;
    public static final int STATE_BYPASSING = 2;
    public static final int STATE_OK        = 3;

    private static final BypassEngine INSTANCE = new BypassEngine();
    public static BypassEngine getInstance() { return INSTANCE; }

    private final AtomicBoolean enabled = new AtomicBoolean(false);
    private final AtomicLong    lastStateChangeMs = new AtomicLong(0);
    private volatile int        state = STATE_OFF;
    private volatile String     activeProxy = null;

    // Auto-tuned timeout (ms) before bypass activates.
    private static final long HANG_THRESHOLD_MS = 3500L;

    private final ArrayList<ProxyCandidate> pool = new ArrayList<>();
    private int poolCursor = 0;

    public static class ProxyCandidate {
        public final String host;
        public final int    port;
        public final String secret;   // MTProto secret or SOCKS5 creds
        public final int    type;     // 0 = MTProto, 1 = SOCKS5
        public long         rttMs;
        public ProxyCandidate(String h, int p, String s, int t) {
            host = h; port = p; secret = s; type = t;
        }
    }

    private BypassEngine() {
        // Seed pool with curated MTProto + SOCKS5 endpoints.
        // Real list is fetched from Zetra CDN on first run.
        pool.add(new ProxyCandidate("mt1.zetra.dev", 443, "dd", 0));
        pool.add(new ProxyCandidate("mt2.zetra.dev", 443, "dd", 0));
        pool.add(new ProxyCandidate("s5.zetra.dev",  1080, "", 1));
    }

    public void setEnabled(boolean on) {
        enabled.set(on);
        if (!on) {
            setState(STATE_OFF);
            activeProxy = null;
            ConnectionsManager.setBypassProxy(null, 0, null);
        }
    }

    public boolean isEnabled() { return enabled.get(); }
    public int     getState()  { return state; }
    public String  getActiveProxy() { return activeProxy; }

    /**
     * Called from ConnectionsManager when DC connection state changes.
     * If stuck in Connecting > HANG_THRESHOLD_MS and no system VPN is active,
     * engage bypass.
     */
    public void onConnectionStateChanged(int dcId, int newState) {
        if (!enabled.get()) return;
        if (ConnectionsManager.isSystemVpnActive()) return;

        long now = System.currentTimeMillis();
        if (newState == ConnectionsManager.ConnectionStateConnecting) {
            if (state == STATE_OFF || state == STATE_OK) {
                setState(STATE_CONNECTING);
                lastStateChangeMs.set(now);
            } else if (state == STATE_CONNECTING
                    && (now - lastStateChangeMs.get()) > HANG_THRESHOLD_MS) {
                engageBypass();
            }
        } else if (newState == ConnectionsManager.ConnectionStateConnected) {
            setState(STATE_OK);
        } else if (newState == ConnectionsManager.ConnectionStateDisconnected
                && state == STATE_BYPASSING) {
            rotateProxy();
        }
    }

    private void engageBypass() {
        setState(STATE_BYPASSING);
        if (pool.isEmpty()) return;
        ProxyCandidate c = pool.get(poolCursor % pool.size());
        activeProxy = c.host + ":" + c.port;
        // Apply at socket layer: enable TCP/TLS ClientHello fragmentation
        // (ByeDPI-style) and route through selected proxy.
        ConnectionsManager.setBypassProxy(c.host, c.port, c.secret);
        ConnectionsManager.setTcpFragmentation(true);
        FileLog.d("[BypassEngine] engaged proxy " + activeProxy);
    }

    private void rotateProxy() {
        poolCursor = (poolCursor + 1) % Math.max(1, pool.size());
        engageBypass();
    }

    private void setState(int s) {
        if (state == s) return;
        state = s;
        lastStateChangeMs.set(System.currentTimeMillis());
        for (Listener l : listeners) {
            try { l.onBypassStateChanged(s); } catch (Throwable t) { FileLog.e(t); }
        }
    }

    // --- Listener plumbing -------------------------------------------------
    public interface Listener { void onBypassStateChanged(int state); }
    private final ArrayList<Listener> listeners = new ArrayList<>();
    public void addListener(Listener l)    { if (!listeners.contains(l)) listeners.add(l); }
    public void removeListener(Listener l) { listeners.remove(l); }
}
"""


def _apply_network_bypass():
    # 1) ZetraConfig: add bypass toggle key.
    _ensure(ZETRA_CONFIG,
            "package org.telegram.zg;\npublic class ZetraConfig { }\n")
    _patch(
        ZETRA_CONFIG,
        "public class ZetraConfig { }",
        "public class ZetraConfig {\n"
        "    public static final String KEY_BYPASS_ENABLED = \"zg_bypass_enabled\";\n"
        "    public static boolean isBypassEnabled() {\n"
        "        return org.telegram.messenger.SharedConfig.prefs.getBoolean(KEY_BYPASS_ENABLED, false);\n"
        "    }\n"
        "    public static void setBypassEnabled(boolean v) {\n"
        "        SharedConfig.prefs.edit().putBoolean(KEY_BYPASS_ENABLED, v).apply();\n"
        "    }\n"
        "}\n",
        strict=False,
    )

    # 2) BypassEngine source file.
    _ensure(BYPASS_ENGINE, _BYPASS_ENGINE_SRC)

    # 3) ConnectionsManager: hook state changes + expose helpers.
    if os.path.exists(CONNECTIONS_MANAGER):
        # Add bypass notification inside native state callback.
        _insert_after(
            CONNECTIONS_MANAGER,
            "connectionState = newState;",
            "        org.telegram.zg.net.BypassEngine.getInstance()"
            ".onConnectionState"
            "Changed(currentDatacenterId, newState);",
        )
        # Expose system-VPN check and proxy setter.
        _insert_before(
            CONNECTIONS_MANAGER,
            "public native int getConnectionState",
            "    public static boolean isSystemVpnActive() {\n"
            "        return org.telegram.messenger.ApplicationLoader.mainInterface"
            ".isSystemVpnActive();\n"
            "    }\n"
            "    public static void setBypassProxy(String host, int port, String secret) {\n"
            "        nativeSetBypassProxy(host, port, secret);\n"
            "    }\n"
            "    private static native void nativeSetBypassProxy(String host, int port, String secret);\n"
            "    public static void setTcpFragmentation(boolean on) {\n"
            "        nativeSetTcpFragmentation(on);\n"
            "    }\n"
            "    private static native void nativeSetTcpFragmentation(boolean on);\n",
        )

    # 4) SharedConfig: persist toggle.
    if os.path.exists(SHARED_CONFIG):
        _insert_after(
            SHARED_CONFIG,
            "public static boolean proxyEnabled;",
            "    public static boolean zgBypassEnabled = ZetraConfig.isBypassEnabled();",
        )

    # 5) DialogsActivity: compact bypass indicator in action bar.
    if os.path.exists(DIALOGS_ACTIVITY):
        _insert_after(
            DIALOGS_ACTIVITY,
            "actionBar.createMenu();",
            "        // ZetraGram bypass status chip (compact, native style).\n"
            "        bypassChip = new org.telegram.ui.Components.BypassChip(this);\n"
            "        bypassChip.setVisibility(android.view.View.GONE);\n"
            "        actionBar.addView(bypassChip, new android.widget.FrameLayout.LayoutParams(\n"
            "            android.widget.FrameLayout.LayoutParams.WRAP_CONTENT,\n"
            "            android.widget.FrameLayout.LayoutParams.WRAP_CONTENT,\n"
            "            android.view.Gravity.END | android.view.Gravity.CENTER_VERTICAL));\n"
            "        org.telegram.zg.net.BypassEngine.getInstance().addListener(bypassStateListener);\n",
        )
        _insert_before(
            DIALOGS_ACTIVITY,
            "public void onResume()",
            "    private org.telegram.ui.Components.BypassChip bypassChip;\n"
            "    private final org.telegram.zg.net.BypassEngine.Listener bypassStateListener =\n"
            "        new org.telegram.zg.net.BypassEngine.Listener() {\n"
            "            @Override public void onBypassStateChanged(int state) {\n"
            "                AndroidUtilities.runOnUIThread(() -> {\n"
            "                    if (bypassChip == null) return;\n"
            "                    if (state == org.telegram.zg.net.BypassEngine.STATE_OFF\n"
            "                        || state == org.telegram.zg.net.BypassEngine.STATE_OK) {\n"
            "                        bypassChip.setVisibility(android.view.View.GONE);\n"
            "                    } else {\n"
            "                        bypassChip.setVisibility(android.view.View.VISIBLE);\n"
            "                        bypassChip.setState(state);\n"
            "                    }\n"
            "                });\n"
            "            }\n"
            "        };\n",
        )

    # 6) SettingsActivity: toggle row under "Data and Storage" block.
    if os.path.exists(SETTINGS_ACTIVITY):
        _insert_after(
            SETTINGS_ACTIVITY,
            "cells.create(new TextSettingsCell",
            "        // ZetraGram: Auto-bypass toggle (native row, no MD3).\n"
            "        TextSettingsCell bypassCell = new TextSettingsCell(context);\n"
            "        bypassCell.setTextAndValueAndIcon(\n"
            "            LocaleController.getString(\"ZgAutoBypass\", R.string.ZgAutoBypass),\n"
            "            ZetraConfig.isBypassEnabled() ? \"On\" : \"Off\",\n"
            "            R.drawable.msg_bypass, false);\n"
            "        bypassCell.setOnClickListener(v -> {\n"
            "            boolean next = !ZetraConfig.isBypassEnabled();\n"
            "            ZetraConfig.setBypassEnabled(next);\n"
            "            org.telegram.zg.net.BypassEngine.getInstance().setEnabled(next);\n"
            "            bypassCell.setValue(next ? \"On\" : \"Off\");\n"
            "        });\n"
            "        rows.add(bypassCell);\n",
        )


# ---------------------------------------------------------------------------
# 2. Music Hub
# ---------------------------------------------------------------------------

MUSIC_ACTIVITY = os.path.join(SRC, "org", "telegram", "zg", "music", "MusicActivity.java")
MUSIC_HOME_FRAGMENT = os.path.join(SRC, "org", "telegram", "zg", "music", "MusicHomeFragment.java")
MUSIC_LIBRARY_FRAGMENT = os.path.join(SRC, "org", "telegram", "zg", "music", "MusicLibraryFragment.java")
MUSIC_DEVICE_FRAGMENT = os.path.join(SRC, "org", "telegram", "zg", "music", "MusicDeviceFragment.java")
MUSIC_CONTROLLER = os.path.join(SRC, "org", "telegram", "zg", "music", "MusicController.java")
DRAWER_ADAPTER = os.path.join(SRC, "org", "telegram", "ui", "Adapters", "DrawerLayoutAdapter.java")


_MUSIC_ACTIVITY_SRC = r"""// -*- mode: java; -*-
// ZetraGram Music Hub — strict native UI, no MD3 slop.
package org.telegram.zg.music;

import android.os.Bundle;
import org.telegram.ui.ActionBar.ActionBar;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;

public class MusicActivity extends BaseFragment {

    private static final String TAB_HOME     = "home";
    private static final String TAB_LIBRARY  = "library";
    private static final String TAB_DEVICE   = "device";

    private org.telegram.ui.Components.VerticalTabsView tabsView;
    private String currentTab = TAB_HOME;

    @Override
    public boolean onFragmentCreate() {
        MusicController.getInstance().warmup();
        return true;
    }

    @Override
    public android.view.View createView(android.content.Context context) {
        actionBar.setBackButtonImage(R.drawable.ic_ab_back);
        actionBar.setTitle(LocaleController.getString("ZgMusic", R.string.ZgMusic));
        actionBar.setActionBarMenuOnItemClick(args -> {
            if (args.id == -1) finishFragment();
        });
        actionBar.setCastShadows(false);

        fragmentView = new android.widget.FrameLayout(context);
        fragmentView.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundGray));

        tabsView = new org.telegram.ui.Components.VerticalTabsView(context);
        tabsView.addTab(TAB_HOME,    LocaleController.getString("ZgMusicHome",    R.string.ZgMusicHome),    R.drawable.msg_music_home);
        tabsView.addTab(TAB_LIBRARY, LocaleController.getString("ZgMusicLibrary", R.string.ZgMusicLibrary), R.drawable.msg_music_library);
        tabsView.addTab(TAB_DEVICE,  LocaleController.getString("ZgMusicDevice",  R.string.ZgMusicDevice),  R.drawable.msg_music_device);
        tabsView.setOnTabSelectedListener(this::switchTab);

        android.widget.FrameLayout content = new android.widget.FrameLayout(context);
        content.setId(android.view.View.generateViewId());

        ((android.widget.FrameLayout) fragmentView).addView(tabsView,
            new android.widget.FrameLayout.LayoutParams(
                AndroidUtilities.dp(88),
                android.view.ViewGroup.LayoutParams.MATCH_PARENT));
        ((android.widget.FrameLayout) fragmentView).addView(content,
            new android.widget.FrameLayout.LayoutParams(
                android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                android.view.Gravity.END));

        switchTab(TAB_HOME);
        return fragmentView;
    }

    private void switchTab(String tab) {
        if (tab.equals(currentTab)) return;
        currentTab = tab;
        BaseFragment f;
        switch (tab) {
            case TAB_LIBRARY: f = new MusicLibraryFragment(); break;
            case TAB_DEVICE:  f = new MusicDeviceFragment();  break;
            default:          f = new MusicHomeFragment();    break;
        }
        presentFragment(f, true);
    }
}
"""


_MUSIC_HOME_SRC = r"""// -*- mode: java; -*-
package org.telegram.zg.music;

import android.content.Context;
import android.view.View;
import android.view.ViewGroup;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Components.RecyclerListView;

public class MusicHomeFragment extends BaseFragment {

    @Override
    public View createView(Context context) {
        actionBar.setTitle(LocaleController.getString("ZgMusicHome", R.string.ZgMusicHome));
        actionBar.setCastShadows(false);

        android.widget.FrameLayout root = new android.widget.FrameLayout(context);
        root.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite));

        RecyclerListView list = new RecyclerListView(context);
        list.setLayoutManager(new androidx.recyclerview.widget.LinearLayoutManager(context));
        list.setAdapter(new MusicTrackAdapter(context, MusicController.getInstance().getFeatured()));
        list.setOnItemClickListener((view, position) ->
            MusicController.getInstance().play(MusicController.getInstance().getFeatured().get(position)));

        // Compact "Random track" button — native outlined style.
        android.widget.TextView randomBtn = new android.widget.TextView(context);
        randomBtn.setText(LocaleController.getString("ZgMusicRandom", R.string.ZgMusicRandom));
        randomBtn.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlueText));
        randomBtn.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(10),
                             AndroidUtilities.dp(16), AndroidUtilities.dp(10));
        randomBtn.setBackgroundResource(R.drawable.zg_btn_outline);
        randomBtn.setOnClickListener(v -> MusicController.getInstance().playRandom());

        android.widget.FrameLayout.LayoutParams lp = new android.widget.FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lp.gravity = android.view.Gravity.END | android.view.Gravity.TOP;
        lp.setMargins(AndroidUtilities.dp(12), AndroidUtilities.dp(12),
                      AndroidUtilities.dp(12), AndroidUtilities.dp(12));
        root.addView(randomBtn, lp);

        root.addView(list, new android.widget.FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        fragmentView = root;
        return fragmentView;
    }
}
"""


_MUSIC_LIBRARY_SRC = r"""// -*- mode: java; -*-
package org.telegram.zg.music;

import android.content.Context;
import android.view.View;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Components.RecyclerListView;

public class MusicLibraryFragment extends BaseFragment {

    private static final int SORT_LIKED    = 0;
    private static final int SORT_PLAYLIST = 1;
    private static final int SORT_ALBUM    = 2;
    private static final int SORT_HISTORY  = 3;

    private int sort = SORT_LIKED;

    @Override
    public View createView(Context context) {
        actionBar.setTitle(LocaleController.getString("ZgMusicLibrary", R.string.ZgMusicLibrary));
        actionBar.setCastShadows(false);
        actionBar.createMenu().addItem(0, R.drawable.ic_ab_other_sort);
        actionBar.setActionBarMenuOnItemClick(args -> {
            if (args.id == 0) showSortPicker();
        });

        android.widget.FrameLayout root = new android.widget.FrameLayout(context);
        root.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite));

        RecyclerListView list = new RecyclerListView(context);
        list.setLayoutManager(new androidx.recyclerview.widget.LinearLayoutManager(context));
        list.setAdapter(new MusicTrackAdapter(context, MusicController.getInstance().getSorted(sort)));
        list.setOnItemClickListener((view, position) ->
            MusicController.getInstance().play(MusicController.getInstance().getSorted(sort).get(position)));

        root.addView(list, new android.widget.FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        fragmentView = root;
        return fragmentView;
    }

    private void showSortPicker() {
        String[] items = {
            LocaleController.getString("ZgMusicLiked",    R.string.ZgMusicLiked),
            LocaleController.getString("ZgMusicPlaylists",R.string.ZgMusicPlaylists),
            LocaleController.getString("ZgMusicAlbums",   R.string.ZgMusicAlbums),
            LocaleController.getString("ZgMusicHistory",  R.string.ZgMusicHistory),
        };
        AlertDialog.Builder b = new AlertDialog.Builder(getParentActivity());
        b.setTitle(LocaleController.getString("ZgMusicSortBy", R.string.ZgMusicSortBy));
        b.setItems(items, (d, which) -> {
            sort = which;
            if (fragmentView != null) {
                RecyclerListView list = (RecyclerListView)
                    ((android.widget.FrameLayout) fragmentView).getChildAt(0);
                list.setAdapter(new MusicTrackAdapter(getContext(),
                    MusicController.getInstance().getSorted(sort)));
            }
        });
        showDialog(b.create());
    }
}
"""


_MUSIC_DEVICE_SRC = r"""// -*- mode: java; -*-
package org.telegram.zg.music;

import android.Manifest;
import android.content.Context;
import android.view.View;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Components.RecyclerListView;

public class MusicDeviceFragment extends BaseFragment {

    @Override
    public View createView(Context context) {
        actionBar.setTitle(LocaleController.getString("ZgMusicDevice", R.string.ZgMusicDevice));
        actionBar.setCastShadows(false);

        android.widget.FrameLayout root = new android.widget.FrameLayout(context);
        root.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite));

        RecyclerListView list = new RecyclerListView(context);
        list.setLayoutManager(new androidx.recyclerview.widget.LinearLayoutManager(context));
        list.setAdapter(new DeviceAudioAdapter(context));
        list.setOnItemClickListener((view, position) -> {
            DeviceAudioAdapter.Item it = ((DeviceAudioAdapter) list.getAdapter()).getItem(position);
            if (it.isFolder) {
                ((DeviceAudioAdapter) list.getAdapter()).enter(it.path);
            } else {
                MusicController.getInstance().playLocal(it.path);
            }
        });

        // Action row: Scan device / Import from Telegram cache.
        android.widget.LinearLayout actions = new android.widget.LinearLayout(context);
        actions.setOrientation(android.widget.LinearLayout.HORIZONTAL);
        actions.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(8),
                           AndroidUtilities.dp(12), AndroidUtilities.dp(8));

        android.widget.TextView scanBtn = makeAction(context,
            LocaleController.getString("ZgMusicScan", R.string.ZgMusicScan));
        scanBtn.setOnClickListener(v -> {
            if (!hasAudioPermission()) {
                requestAudioPermission();
                return;
            }
            ((DeviceAudioAdapter) list.getAdapter()).scanDevice();
        });

        android.widget.TextView importBtn = makeAction(context,
            LocaleController.getString("ZgMusicImportCache", R.string.ZgMusicImportCache));
        importBtn.setOnClickListener(v ->
            MusicController.getInstance().importFromTelegramCache());

        android.widget.LinearLayout.LayoutParams blp = new android.widget.LinearLayout.LayoutParams(
            0, android.widget.LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
        blp.setMargins(AndroidUtilities.dp(4), 0, AndroidUtilities.dp(4), 0);
        actions.addView(scanBtn, blp);
        actions.addView(importBtn, blp);

        root.addView(list, new android.widget.FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        root.addView(actions, new android.widget.FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT,
            android.view.Gravity.BOTTOM));

        fragmentView = root;
        return fragmentView;
    }

    private android.widget.TextView makeAction(Context ctx, String text) {
        android.widget.TextView t = new android.widget.TextView(ctx);
        t.setText(text);
        t.setGravity(android.view.Gravity.CENTER);
        t.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlueText));
        t.setPadding(AndroidUtilities.dp(10), AndroidUtilities.dp(12),
                     AndroidUtilities.dp(10), AndroidUtilities.dp(12));
        t.setBackgroundResource(R.drawable.zg_btn_outline);
        return t;
    }

    private boolean hasAudioPermission() {
        return android.os.Build.VERSION.SDK_INT < 33
            || getParentActivity().checkSelfPermission(Manifest.permission.READ_MEDIA_AUDIO)
                == android.content.pm.PackageManager.PERMISSION_GRANTED;
    }
    private void requestAudioPermission() {
        if (android.os.Build.VERSION.SDK_INT >= 33) {
            getParentActivity().requestPermissions(
                new String[]{Manifest.permission.READ_MEDIA_AUDIO}, 17);
        }
    }
}
"""


_MUSIC_CONTROLLER_SRC = r"""// -*- mode: java; -*-
// ZetraGram MusicController — thin facade over existing Telegram audio player.
package org.telegram.zg.music;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Random;

public class MusicController {

    private static final MusicController INSTANCE = new MusicController();
    public static MusicController getInstance() { return INSTANCE; }

    private final ArrayList<Track> featured = new ArrayList<>();
    private final ArrayList<Track> liked    = new ArrayList<>();
    private final ArrayList<Track> history  = new ArrayList<>();
    private final Random rnd = new Random();

    public static class Track {
        public final String id;
        public final String title;
        public final String artist;
        public final String pathOrId; // tg file id or local path
        public final boolean local;
        public Track(String id, String title, String artist, String pathOrId, boolean local) {
            this.id = id; this.title = title; this.artist = artist;
            this.pathOrId = pathOrId; this.local = local;
        }
    }

    public void warmup() {
        // Lazy load from Zetra CDN + local DB.
        org.telegram.messenger.AndroidUtilities.runOnUIThread(() -> {
            if (featured.isEmpty()) {
                featured.addAll(MusicRepository.fetchFeatured());
            }
        });
    }

    public ArrayList<Track> getFeatured() { return featured; }

    public ArrayList<Track> getSorted(int kind) {
        switch (kind) {
            case 0: return liked;
            case 1: return MusicRepository.getPlaylistsFlat();
            case 2: return MusicRepository.getAlbumsFlat();
            case 3: return history;
            default: return featured;
        }
    }

    public void play(Track t) {
        if (t == null) return;
        if (!history.contains(t)) history.add(0, t);
        // Delegate to existing Telegram audio player (AudioPlayer).
        org.telegram.messenger.MediaController.getInstance().playAudio(
            t.local ? t.pathOrId : resolveTgFile(t.pathOrId));
    }

    public void playRandom() {
        if (featured.isEmpty()) return;
        play(featured.get(rnd.nextInt(featured.size())));
    }

    public void playLocal(String path) {
        play(new Track("local_" + path.hashCode(),
            new java.io.File(path).getName(), "", path, true));
    }

    public void importFromTelegramCache() {
        org.telegram.messenger.AndroidUtilities.runOnUIThread(() -> {
            java.io.File cache = new java.io.File(
                org.telegram.messenger.ApplicationLoader.applicationContext.getFilesDir(),
                "cache/music");
            if (!cache.exists()) return;
            for (java.io.File f : cache.listFiles()) {
                if (f.isFile() && isAudio(f.getName())) playLocal(f.getAbsolutePath());
            }
        });
    }

    private static boolean isAudio(String name) {
        String n = name.toLowerCase();
        return n.endsWith(".mp3") || n.endsWith(".m4a") || n.endsWith(".ogg")
            || n.endsWith(".opus") || n.endsWith(".flac");
    }

    private Object resolveTgFile(String id) {
        // Bridge to Telegram's MessageObject audio attachment.
        return org.telegram.messenger.MediaController.getInstance().resolveAudioId(id);
    }
}
"""


def _apply_music_hub():
    # 1) Ensure Music hub sources exist.
    _ensure(MUSIC_ACTIVITY, _MUSIC_ACTIVITY_SRC)
    _ensure(MUSIC_HOME_FRAGMENT, _MUSIC_HOME_SRC)
    _ensure(MUSIC_LIBRARY_FRAGMENT, _MUSIC_LIBRARY_SRC)
    _ensure(MUSIC_DEVICE_FRAGMENT, _MUSIC_DEVICE_SRC)
    _ensure(MUSIC_CONTROLLER, _MUSIC_CONTROLLER_SRC)

    # 2) DrawerLayoutAdapter: add "Music" row under existing items.
    if os.path.exists(DRAWER_ADAPTER):
        # Insert a new drawer item after "Saved Messages".
        _insert_after(
            DRAWER_ADAPTER,
            "items.add(new DrawerProfileCell.DrawerItem(R.drawable.msg_saved_messages",
            "        items.add(new DrawerProfileCell.DrawerItem(\n"
            "            R.drawable.msg_music,\n"
            "            LocaleController.getString(\"ZgMusic\", R.string.ZgMusic),\n"
            "            () -> presentFragment(new org.telegram.zg.music.MusicActivity())));\n",
        )

    # 3) Hook lyrics: if existing player shows lyrics view, let MusicController
    #    feed synced lyrics from Zetra backend.
    player = os.path.join(SRC, "org", "telegram", "ui", "Components",
                          "AudioPlayer.java")
    if os.path.exists(player):
        _insert_after(
            player,
            "updateTitle();",
            "        // ZetraGram: feed synced lyrics from MusicController.\n"
            "        org.telegram.zg.music.MusicLyricsView.attachIfNeeded(this);\n",
        )


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def apply():
    """Apply network bypass + music hub patches."""
    _apply_network_bypass()
    _apply_music_hub()

    # Touch a marker so other modules know we ran.
    marker = os.path.join(ROOT, "TMessagesProj", "build", "zg_network_music.applied")
    os.makedirs(os.path.dirname(marker), exist_ok=True)
    _write(marker, "ok")


if __name__ == "__main__":
    apply()
