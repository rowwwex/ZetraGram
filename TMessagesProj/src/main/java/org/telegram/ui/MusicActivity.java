package org.telegram.ui;

import android.Manifest;
import android.content.ContentUris;
import android.content.ContentResolver;
import android.content.Context;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.provider.MediaStore;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.TextView;

import androidx.recyclerview.widget.RecyclerView;
import androidx.core.content.ContextCompat;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.R;
import org.telegram.messenger.ZetraMusicPlaybackService;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Cells.TextCell;
import org.telegram.ui.Components.LayoutHelper;
import org.telegram.ui.Components.RecyclerListView;

import java.util.ArrayList;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;
import tw.nekomimi.nekogram.ui.cells.HeaderCell;

/** Local audio library and lightweight player for ZetraGram. */
public class MusicActivity extends BaseNekoSettingsActivity {
    private static final int TYPE_PLAYER = 100;
    private static final int REQUEST_AUDIO = 7712;
    private static final ArrayList<Track> tracks = new ArrayList<>();
    private static final ExecutorService scanExecutor = Executors.newSingleThreadExecutor();
    private boolean scanInProgress;
    private boolean libraryLoading;
    private boolean screenActive;
    private int scanGeneration;
    private int headerRow, playerRow, permissionRow = -1, emptyRow = -1;
    private final ArrayList<Integer> trackRows = new ArrayList<>();
    private final Handler uiHandler = new Handler(Looper.getMainLooper());
    private final Runnable playerTicker = new Runnable() {
        @Override public void run() {
            if (listAdapter != null && playerRow >= 0) {
                listAdapter.notifyItemChanged(playerRow);
                uiHandler.postDelayed(this, 1000);
            }
        }
    };

    private static final class Track {
        final long id;
        final String title;
        final String artist;
        final long duration;
        final Uri uri;
        Track(long id, String title, String artist, long duration) {
            this.id = id;
            this.title = title;
            this.artist = artist;
            this.duration = duration;
            this.uri = ContentUris.withAppendedId(MediaStore.Audio.Media.EXTERNAL_CONTENT_URI, id);
        }
    }

    @Override protected boolean hasWhiteActionBar() { return true; }
    @Override protected String getActionBarTitle() { return "Музыка"; }
    @Override protected String getKey() { return "ZetraGram_music"; }
    @Override protected BaseListAdapter createAdapter(Context context) { return new MusicAdapter(context); }

    private String permission() {
        return Build.VERSION.SDK_INT >= 33 ? Manifest.permission.READ_MEDIA_AUDIO : Manifest.permission.READ_EXTERNAL_STORAGE;
    }

    private boolean hasAudioPermission() {
        return getParentActivity() != null && ContextCompat.checkSelfPermission(getParentActivity(), permission()) == PackageManager.PERMISSION_GRANTED;
    }

    @Override protected void updateRows() {
        super.updateRows();
        headerRow = addRow("libraryHeader");
        playerRow = addRow("playerControls");
        trackRows.clear();
        permissionRow = emptyRow = -1;
        if (!hasAudioPermission()) {
            permissionRow = addRow("permission");
        } else {
            if (tracks.isEmpty()) emptyRow = addRow(libraryLoading ? "loading" : "empty");
            else for (int i = 0; i < tracks.size(); i++) trackRows.add(addRow("track_" + i));
        }
    }

    @Override public void onResume() {
        super.onResume();
        screenActive = true;
        if (hasAudioPermission()) {
            loadTracks();
        } else {
            updateRows();
            if (listAdapter != null) listAdapter.notifyDataSetChanged();
        }
        uiHandler.removeCallbacks(playerTicker);
        uiHandler.post(playerTicker);
    }

    @Override
    public void onRequestPermissionsResultFragment(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResultFragment(requestCode, permissions, grantResults);
        if (requestCode == REQUEST_AUDIO) {
            if (hasAudioPermission()) {
                loadTracks();
            } else {
                updateRows();
                if (listAdapter != null) listAdapter.notifyDataSetChanged();
            }
        }
    }

    @Override public void onPause() {
        screenActive = false;
        scanGeneration++;
        scanInProgress = false;
        libraryLoading = false;
        uiHandler.removeCallbacks(playerTicker);
        super.onPause();
    }

    private void loadTracks() {
        if (scanInProgress || !hasAudioPermission() || getParentActivity() == null) return;

        scanInProgress = true;
        libraryLoading = true;
        final int generation = ++scanGeneration;
        final ContentResolver resolver = getParentActivity().getContentResolver();

        updateRows();
        if (listAdapter != null) listAdapter.notifyDataSetChanged();

        scanExecutor.execute(() -> {
            ArrayList<Track> result = new ArrayList<>();
            String[] projection = {
                    MediaStore.Audio.Media._ID,
                    MediaStore.Audio.Media.TITLE,
                    MediaStore.Audio.Media.ARTIST,
                    MediaStore.Audio.Media.DURATION
            };

            try (Cursor cursor = resolver.query(
                    MediaStore.Audio.Media.EXTERNAL_CONTENT_URI,
                    projection,
                    MediaStore.Audio.Media.IS_MUSIC + "!=0",
                    null,
                    MediaStore.Audio.Media.TITLE + " COLLATE NOCASE ASC")) {
                if (cursor != null) {
                    int id = cursor.getColumnIndexOrThrow(MediaStore.Audio.Media._ID);
                    int title = cursor.getColumnIndexOrThrow(MediaStore.Audio.Media.TITLE);
                    int artist = cursor.getColumnIndexOrThrow(MediaStore.Audio.Media.ARTIST);
                    int duration = cursor.getColumnIndexOrThrow(MediaStore.Audio.Media.DURATION);

                    while (cursor.moveToNext()) {
                        result.add(new Track(
                                cursor.getLong(id),
                                cursor.getString(title),
                                cursor.getString(artist),
                                cursor.getLong(duration)
                        ));
                    }
                }
            } catch (Throwable ignored) {
            }

            uiHandler.post(() -> {
                if (generation != scanGeneration || !screenActive) return;

                scanInProgress = false;
                libraryLoading = false;
                tracks.clear();
                tracks.addAll(result);

                updateRows();
                if (listAdapter != null) listAdapter.notifyDataSetChanged();
            });
        });
    }

    @Override protected void onItemClick(View view, int position, float x, float y) {
        if (position == permissionRow) {
            if (getParentActivity() != null) getParentActivity().requestPermissions(new String[]{permission()}, REQUEST_AUDIO);
            return;
        }
        int index = trackRows.indexOf(position);
        if (index >= 0) play(index);
    }

    private static void play(int index) {
        if (index < 0 || index >= tracks.size()) return;
        ZetraMusicPlaybackService.playQueue(ApplicationLoader.applicationContext, index);
    }

    private static void togglePlayback() {
        ZetraMusicPlaybackService.control(ApplicationLoader.applicationContext, ZetraMusicPlaybackService.ACTION_TOGGLE);
    }

    private static String formatTime(long ms) {
        long seconds = Math.max(0, ms / 1000);
        return String.format(java.util.Locale.US, "%d:%02d", seconds / 60, seconds % 60);
    }

    private class MusicAdapter extends BaseListAdapter {
        MusicAdapter(Context context) { super(context); }
        @Override public int getItemViewType(int position) {
            if (position == headerRow) return TYPE_HEADER;
            if (position == playerRow) return TYPE_PLAYER;
            return TYPE_TEXT;
        }
        @Override public boolean isEnabled(RecyclerView.ViewHolder holder) {
            int p = holder.getAdapterPosition();
            return p == permissionRow || trackRows.contains(p);
        }
        @Override public RecyclerView.ViewHolder onCreateViewHolder(ViewGroup parent, int type) {
            if (type == TYPE_PLAYER) {
                LinearLayout panel = new LinearLayout(mContext);
                panel.setOrientation(LinearLayout.VERTICAL);
                panel.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(12), AndroidUtilities.dp(16), AndroidUtilities.dp(12));
                panel.setBackgroundColor(getThemedColor(Theme.key_windowBackgroundWhite));
                TextView now = new TextView(mContext);
                now.setTag("nowPlaying");
                now.setTextSize(14);
                now.setTextColor(getThemedColor(Theme.key_windowBackgroundWhiteBlackText));
                now.setMaxLines(1);
                now.setEllipsize(TextUtils.TruncateAt.END);
                panel.addView(now, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));
                SeekBar seek = new SeekBar(mContext);
                seek.setTag("seek");
                seek.setMax(1000);
                seek.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
                    @Override public void onProgressChanged(SeekBar bar, int progress, boolean fromUser) { }
                    @Override public void onStartTrackingTouch(SeekBar bar) { }
                    @Override public void onStopTrackingTouch(SeekBar bar) {
                        try { int duration = ZetraMusicPlaybackService.getDuration(); if (duration > 0) ZetraMusicPlaybackService.seekTo((int) (duration * (bar.getProgress() / 1000f))); } catch (Throwable ignored) { }
                    }
                });
                panel.addView(seek, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, 32, 0, 4, 0, 0));
                TextView timer = new TextView(mContext);
                timer.setTag("timer");
                timer.setTextSize(11);
                timer.setTextColor(getThemedColor(Theme.key_windowBackgroundWhiteGrayText));
                timer.setGravity(Gravity.END);
                panel.addView(timer, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));
                LinearLayout controls = new LinearLayout(mContext);
                controls.setGravity(Gravity.CENTER);
                TextView previous = control("|◀");
                previous.setOnClickListener(v -> { if (!tracks.isEmpty()) ZetraMusicPlaybackService.control(ApplicationLoader.applicationContext, ZetraMusicPlaybackService.ACTION_PREVIOUS); });
                TextView playPause = control("▶ / ❚❚");
                playPause.setOnClickListener(v -> togglePlayback());
                TextView next = control("▶|");
                next.setOnClickListener(v -> { if (!tracks.isEmpty()) ZetraMusicPlaybackService.control(ApplicationLoader.applicationContext, ZetraMusicPlaybackService.ACTION_NEXT); });
                controls.addView(previous, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(44), 1));
                controls.addView(playPause, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(44), 1));
                controls.addView(next, new LinearLayout.LayoutParams(0, AndroidUtilities.dp(44), 1));
                panel.addView(controls, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, 44));
                return new RecyclerListView.Holder(panel);
            }
            return super.onCreateViewHolder(parent, type);
        }
        private TextView control(String text) {
            TextView v = new TextView(mContext);
            v.setText(text); v.setTextSize(15); v.setGravity(Gravity.CENTER);
            v.setTextColor(getThemedColor(Theme.key_windowBackgroundWhiteBlueText));
            v.setBackground(Theme.createSelectorDrawable(getThemedColor(Theme.key_listSelector), Theme.RIPPLE_MASK_ROUNDRECT_6DP));
            return v;
        }
        @Override public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {
            int type = holder.getItemViewType();
            if (type == TYPE_HEADER) {
                ((HeaderCell) holder.itemView).setText("Локальная библиотека");
            } else if (type == TYPE_PLAYER) {
                TextView now = holder.itemView.findViewWithTag("nowPlaying");
                String label = ZetraMusicPlaybackService.getCurrentIndex() >= 0 && ZetraMusicPlaybackService.getCurrentIndex() < tracks.size()
                        ? tracks.get(ZetraMusicPlaybackService.getCurrentIndex()).title + " — " + tracks.get(ZetraMusicPlaybackService.getCurrentIndex()).artist
                        : "Ничего не воспроизводится";
                now.setText(label);
                SeekBar seek = holder.itemView.findViewWithTag("seek");
                TextView timer = holder.itemView.findViewWithTag("timer");
                int duration = 0, positionNow = 0;
                duration = ZetraMusicPlaybackService.getDuration();
                positionNow = ZetraMusicPlaybackService.getPosition();
                if (seek != null && !seek.isPressed()) seek.setProgress(duration > 0 ? (int) (positionNow * 1000f / duration) : 0);
                if (timer != null) timer.setText(formatTime(positionNow) + " / " + formatTime(duration));
            } else {
                TextCell cell = (TextCell) holder.itemView;
                if (position == permissionRow) cell.setTextAndValue("Разрешить доступ к музыке", "Нажмите, чтобы открыть библиотеку", false);
                else if (position == emptyRow) cell.setText(libraryLoading ? "Загрузка музыки..." : "Музыкальные файлы не найдены", false);
                else {
                    int index = trackRows.indexOf(position);
                    if (index >= 0 && index < tracks.size()) {
                        Track t = tracks.get(index);
                        cell.setTextAndValue(t.title, t.artist, index != tracks.size() - 1);
                    }
                }
            }
        }
    }
}
