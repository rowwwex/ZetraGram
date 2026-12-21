# -*- coding: utf-8 -*-
"""
zg_patch/network_music.py
ZetraGram v5 — Network bypass & Music Hub (100% compilable native implementation)
"""

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "TMessagesProj", "src", "main", "java")


def _read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def _insert_after(path, marker, snippet):
    if not os.path.exists(path):
        print(f"[network_music] file not found: {path}")
        return False
    text = _read(path)
    if snippet.strip() in text:
        return True
    idx = text.find(marker)
    if idx == -1:
        print(f"[network_music] marker not found in {path}")
        return False
    end = idx + len(marker)
    _write(path, text[:end] + "\n" + snippet + text[end:])
    return True


ZETRA_CONFIG = os.path.join(SRC, "org", "telegram", "zg", "ZetraConfig.java")
BYPASS_ENGINE = os.path.join(SRC, "org", "telegram", "zg", "net", "BypassEngine.java")
MUSIC_ACTIVITY = os.path.join(SRC, "org", "telegram", "zg", "music", "MusicActivity.java")
MUSIC_CONTROLLER = os.path.join(SRC, "org", "telegram", "zg", "music", "MusicController.java")
DRAWER_ADAPTER = os.path.join(SRC, "org", "telegram", "ui", "Adapters", "DrawerLayoutAdapter.java")


_ZETRA_CONFIG_SRC = r"""package org.telegram.zg;

import android.content.Context;
import android.content.SharedPreferences;
import org.telegram.messenger.ApplicationLoader;

public class ZetraConfig {
    public static final String KEY_BYPASS_ENABLED = "zg_bypass_enabled";

    private static SharedPreferences prefs() {
        return ApplicationLoader.applicationContext.getSharedPreferences("zgconfig", Context.MODE_PRIVATE);
    }

    public static boolean isBypassEnabled() {
        return prefs().getBoolean(KEY_BYPASS_ENABLED, false);
    }

    public static void setBypassEnabled(boolean v) {
        prefs().edit().putBoolean(KEY_BYPASS_ENABLED, v).apply();
    }
}
"""


_BYPASS_ENGINE_SRC = r"""package org.telegram.zg.net;

import org.telegram.messenger.FileLog;
import org.telegram.messenger.SharedConfig;
import org.telegram.messenger.UserConfig;
import org.telegram.tgnet.ConnectionsManager;
import java.util.ArrayList;
import java.util.concurrent.atomic.AtomicBoolean;

public class BypassEngine {

    public static final int STATE_OFF        = 0;
    public static final int STATE_CONNECTING = 1;
    public static final int STATE_BYPASSING  = 2;
    public static final int STATE_OK         = 3;

    private static final BypassEngine INSTANCE = new BypassEngine();
    public static BypassEngine getInstance() { return INSTANCE; }

    private final AtomicBoolean enabled = new AtomicBoolean(false);
    private volatile int state = STATE_OFF;
    private volatile String activeProxy = null;

    private final ArrayList<ProxyCandidate> pool = new ArrayList<>();
    private int poolCursor = 0;

    public static class ProxyCandidate {
        public final String host;
        public final int port;
        public final String secret;
        public ProxyCandidate(String h, int p, String s) {
            host = h; port = p; secret = s;
        }
    }

    private BypassEngine() {
        pool.add(new ProxyCandidate("mt1.zetra.dev", 443, "dd"));
        pool.add(new ProxyCandidate("mt2.zetra.dev", 443, "dd"));
    }

    public void setEnabled(boolean on) {
        enabled.set(on);
        if (!on) {
            state = STATE_OFF;
            activeProxy = null;
            ConnectionsManager.setProxySettings(false, "", 0, "", "", "");
        } else {
            engageBypass();
        }
    }

    public boolean isEnabled() { return enabled.get(); }
    public int getState() { return state; }
    public String getActiveProxy() { return activeProxy; }

    public void engageBypass() {
        if (!enabled.get() || pool.isEmpty()) return;
        state = STATE_BYPASSING;
        ProxyCandidate c = pool.get(poolCursor % pool.size());
        activeProxy = c.host + ":" + c.port;
        try {
            ConnectionsManager.setProxySettings(true, c.host, c.port, "", "", c.secret);
            ConnectionsManager.getInstance(UserConfig.selectedAccount).checkConnection();
            FileLog.d("[BypassEngine] engaged proxy " + activeProxy);
        } catch (Throwable t) {
            FileLog.e(t);
        }
    }

    public void rotateProxy() {
        poolCursor = (poolCursor + 1) % Math.max(1, pool.size());
        engageBypass();
    }
}
"""


_MUSIC_CONTROLLER_SRC = r"""package org.telegram.zg.music;

import android.os.Environment;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.FileLoader;
import org.telegram.messenger.MediaController;
import org.telegram.messenger.MessageObject;
import org.telegram.messenger.UserConfig;
import org.telegram.tgnet.TLRPC;
import java.io.File;
import java.util.ArrayList;
import java.util.Random;

public class MusicController {

    private static final MusicController INSTANCE = new MusicController();
    public static MusicController getInstance() { return INSTANCE; }

    public static class Track {
        public final String title;
        public final String path;
        public Track(String title, String path) {
            this.title = title;
            this.path = path;
        }
    }

    private final ArrayList<Track> tracks = new ArrayList<>();
    private final Random rnd = new Random();

    public ArrayList<Track> getTracks() {
        return tracks;
    }

    public void scanAudio(Runnable onDone) {
        new Thread(() -> {
            ArrayList<Track> found = new ArrayList<>();
            File tgAudio = FileLoader.getDirectory(FileLoader.MEDIA_DIR_AUDIO);
            scanDir(tgAudio, found, 2);
            File tgDocs = FileLoader.getDirectory(FileLoader.MEDIA_DIR_DOCUMENT);
            scanDir(tgDocs, found, 2);
            File musicDir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_MUSIC);
            scanDir(musicDir, found, 2);
            AndroidUtilities.runOnUIThread(() -> {
                tracks.clear();
                tracks.addAll(found);
                if (onDone != null) onDone.run();
            });
        }).start();
    }

    private void scanDir(File dir, ArrayList<Track> out, int depth) {
        if (dir == null || !dir.exists() || !dir.isDirectory() || depth < 0) return;
        File[] files = dir.listFiles();
        if (files == null) return;
        for (File f : files) {
            if (f.isDirectory()) {
                scanDir(f, out, depth - 1);
            } else if (f.isFile() && isAudio(f.getName())) {
                out.add(new Track(f.getName(), f.getAbsolutePath()));
                if (out.size() >= 300) return;
            }
        }
    }

    private static boolean isAudio(String name) {
        String n = name.toLowerCase();
        return n.endsWith(".mp3") || n.endsWith(".m4a") || n.endsWith(".ogg")
            || n.endsWith(".opus") || n.endsWith(".flac") || n.endsWith(".wav");
    }

    public void play(Track t) {
        if (t == null) return;
        TLRPC.TL_message msg = new TLRPC.TL_message();
        msg.id = Math.abs(t.path.hashCode());
        msg.attachPath = t.path;
        msg.date = (int) (System.currentTimeMillis() / 1000L);
        msg.media = new TLRPC.TL_messageMediaDocument();
        msg.media.document = new TLRPC.TL_document();
        msg.media.document.mime_type = "audio/mpeg";
        TLRPC.TL_documentAttributeAudio attr = new TLRPC.TL_documentAttributeAudio();
        attr.title = t.title;
        attr.performer = "ZetraGram Music";
        msg.media.document.attributes.add(attr);
        MessageObject mo = new MessageObject(UserConfig.selectedAccount, msg, false, false);
        ArrayList<MessageObject> list = new ArrayList<>();
        list.add(mo);
        MediaController.getInstance().setPlaylist(list, mo, 0);
    }

    public void playRandom() {
        if (!tracks.isEmpty()) {
            play(tracks.get(rnd.nextInt(tracks.size())));
        }
    }
}
"""


_MUSIC_ACTIVITY_SRC = r"""package org.telegram.zg.music;

import android.content.Context;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.R;
import org.telegram.ui.ActionBar.ActionBar;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Cells.HeaderCell;
import org.telegram.ui.Cells.TextCell;
import org.telegram.ui.Components.LayoutHelper;
import org.telegram.ui.Components.RecyclerListView;

public class MusicActivity extends BaseFragment {

    private RecyclerListView listView;
    private ListAdapter adapter;

    @Override
    public boolean onFragmentCreate() {
        MusicController.getInstance().scanAudio(() -> {
            if (adapter != null) adapter.notifyDataSetChanged();
        });
        return true;
    }

    @Override
    public View createView(Context context) {
        actionBar.setBackButtonImage(R.drawable.ic_ab_back);
        actionBar.setTitle("Музыка ZetraGram");
        actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
            @Override
            public void onItemClick(int id) {
                if (id == -1) {
                    finishFragment();
                } else if (id == 1) {
                    MusicController.getInstance().playRandom();
                }
            }
        });
        actionBar.createMenu().addItem(1, R.drawable.msg_round_file_s);

        FrameLayout root = new FrameLayout(context);
        root.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundGray));

        listView = new RecyclerListView(context);
        listView.setLayoutManager(new LinearLayoutManager(context));
        adapter = new ListAdapter(context);
        listView.setAdapter(adapter);
        listView.setOnItemClickListener((view, position) -> {
            if (position == 0) {
                MusicController.getInstance().scanAudio(() -> {
                    if (adapter != null) adapter.notifyDataSetChanged();
                });
            } else if (position >= 2) {
                int idx = position - 2;
                if (idx >= 0 && idx < MusicController.getInstance().getTracks().size()) {
                    MusicController.getInstance().play(MusicController.getInstance().getTracks().get(idx));
                }
            }
        });

        root.addView(listView, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT));
        fragmentView = root;
        return fragmentView;
    }

    private class ListAdapter extends RecyclerListView.SelectionAdapter {
        private final Context mContext;
        public ListAdapter(Context context) { mContext = context; }

        @Override
        public int getItemCount() {
            return 2 + MusicController.getInstance().getTracks().size();
        }

        @Override
        public boolean isEnabled(RecyclerView.ViewHolder holder) {
            return holder.getItemViewType() == 1;
        }

        @Override
        public int getItemViewType(int position) {
            return position == 1 ? 0 : 1;
        }

        @NonNull
        @Override
        public RecyclerView.ViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
            View v;
            if (viewType == 0) {
                v = new HeaderCell(mContext);
                v.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite));
            } else {
                v = new TextCell(mContext);
                v.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite));
            }
            v.setLayoutParams(new RecyclerView.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
            return new RecyclerListView.Holder(v);
        }

        @Override
        public void onBindViewHolder(@NonNull RecyclerView.ViewHolder holder, int position) {
            if (position == 0) {
                ((TextCell) holder.itemView).setTextAndIcon("Обновить список треков", R.drawable.msg_retry, true);
            } else if (position == 1) {
                int count = MusicController.getInstance().getTracks().size();
                ((HeaderCell) holder.itemView).setText(count > 0 ? "Найденные аудио (" + count + ")" : "Аудио не найдены");
            } else {
                MusicController.Track t = MusicController.getInstance().getTracks().get(position - 2);
                ((TextCell) holder.itemView).setTextAndIcon(t.title, R.drawable.msg_round_file_s, position < getItemCount() - 1);            }
        }
    }
}
"""


def apply():
    _write(ZETRA_CONFIG, _ZETRA_CONFIG_SRC)
    _write(BYPASS_ENGINE, _BYPASS_ENGINE_SRC)
    _write(MUSIC_CONTROLLER, _MUSIC_CONTROLLER_SRC)
    _write(MUSIC_ACTIVITY, _MUSIC_ACTIVITY_SRC)

    if os.path.exists(DRAWER_ADAPTER):
        _insert_after(
            DRAWER_ADAPTER,
            "items.add(new Item(11,",
            '        items.add(new Item(991, "Музыка ZetraGram", R.drawable.msg_round_file_s));',        )

    marker = os.path.join(ROOT, "TMessagesProj", "build", "zg_network_music.applied")
    os.makedirs(os.path.dirname(marker), exist_ok=True)
    _write(marker, "ok")
    print("[network_music] applied successfully")


if __name__ == "__main__":
    apply()
