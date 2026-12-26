package org.telegram.messenger;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.BroadcastReceiver;
import android.content.IntentFilter;
import android.content.SharedPreferences;
import android.content.ContentUris;
import android.database.Cursor;
import android.content.Intent;
import android.media.AudioAttributes;
import android.media.AudioFocusRequest;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.net.Uri;
import android.provider.MediaStore;
import android.os.Build;
import android.os.IBinder;
import android.os.PowerManager;
import android.text.TextUtils;

import androidx.annotation.Nullable;
import androidx.core.app.NotificationCompat;
import android.support.v4.media.MediaMetadataCompat;
import android.support.v4.media.session.MediaSessionCompat;
import android.support.v4.media.session.PlaybackStateCompat;
import androidx.core.content.ContextCompat;

import org.telegram.ui.LaunchActivity;

import java.util.ArrayList;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import android.os.Handler;
import android.os.Looper;

/** Foreground playback service for the user's local music library. */
public class ZetraMusicPlaybackService extends Service implements AudioManager.OnAudioFocusChangeListener {
    public static final String ACTION_PLAY = "org.zetragram.music.PLAY";
    public static final String ACTION_TOGGLE = "org.zetragram.music.TOGGLE";
    public static final String ACTION_NEXT = "org.zetragram.music.NEXT";
    public static final String ACTION_PREVIOUS = "org.zetragram.music.PREVIOUS";
    public static final String ACTION_STOP = "org.zetragram.music.STOP";

    private static final String CHANNEL_ID = "zetra_local_music";
    private static final int NOTIFICATION_ID = 71331;
    private static final String PREFS = "zetra_local_music_playback";
    private static volatile ZetraMusicPlaybackService instance;
    private static final ExecutorService libraryExecutor = Executors.newSingleThreadExecutor();
    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private int libraryLoadGeneration;


    private final ArrayList<String> uris = new ArrayList<>();
    private final ArrayList<String> titles = new ArrayList<>();
    private final ArrayList<String> artists = new ArrayList<>();
    private MediaPlayer player;
    private AudioManager audioManager;
    private AudioFocusRequest focusRequest;
    private int index = -1;
    private boolean prepared;
    private boolean foreground;
    private boolean resumeOnFocusGain;
    private int pendingSeekPosition;
    private MediaSessionCompat mediaSession;
    private final BroadcastReceiver noisyReceiver = new BroadcastReceiver() {
        @Override public void onReceive(Context context, Intent intent) {
            if (AudioManager.ACTION_AUDIO_BECOMING_NOISY.equals(intent.getAction())) pauseFromSession();
        }
    };

    public static void playQueue(Context context, int startIndex) {
        Intent intent = new Intent(context, ZetraMusicPlaybackService.class);
        intent.setAction(ACTION_PLAY);
        intent.putExtra("index", startIndex);
        start(context, intent);
    }

    public static void control(Context context, String action) {
        if (instance == null) return;
        Intent intent = new Intent(context, ZetraMusicPlaybackService.class);
        intent.setAction(action);
        start(context, intent);
    }

    private static void start(Context context, Intent intent) {
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                ContextCompat.startForegroundService(context.getApplicationContext(), intent);
            } else {
                context.getApplicationContext().startService(intent);
            }
        } catch (Throwable ignored) { }
    }

    public static boolean isPlaying() {
        ZetraMusicPlaybackService s = instance;
        try { return s != null && s.player != null && s.prepared && s.player.isPlaying(); }
        catch (Throwable ignored) { return false; }
    }

    public static int getPosition() {
        ZetraMusicPlaybackService s = instance;
        try { return s != null && s.player != null && s.prepared ? s.player.getCurrentPosition() : 0; }
        catch (Throwable ignored) { return 0; }
    }

    public static int getDuration() {
        ZetraMusicPlaybackService s = instance;
        try { return s != null && s.player != null && s.prepared ? s.player.getDuration() : 0; }
        catch (Throwable ignored) { return 0; }
    }

    public static int getCurrentIndex() {
        ZetraMusicPlaybackService s = instance;
        return s == null ? -1 : s.index;
    }

    public static boolean hasPlayer() {
        ZetraMusicPlaybackService s = instance;
        return s != null && s.player != null;
    }

    public static void seekTo(int positionMs) {
        ZetraMusicPlaybackService s = instance;
        if (s != null) s.seek(positionMs);
    }

    @Override public void onCreate() {
        super.onCreate();
        instance = this;
        audioManager = (AudioManager) getSystemService(AUDIO_SERVICE);
        try { ContextCompat.registerReceiver(this, noisyReceiver, new IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY), ContextCompat.RECEIVER_NOT_EXPORTED); }
        catch (Throwable ignored) { }
        createNotificationChannel();
        try {
            mediaSession = new MediaSessionCompat(this, "ZetraGramLocalMusic");
            mediaSession.setFlags(MediaSessionCompat.FLAG_HANDLES_MEDIA_BUTTONS | MediaSessionCompat.FLAG_HANDLES_TRANSPORT_CONTROLS);
            mediaSession.setCallback(new MediaSessionCompat.Callback() {
                @Override public void onPlay() { toggleIfPaused(); }
                @Override public void onPause() { pauseFromSession(); }
                @Override public void onSkipToNext() { skip(1); }
                @Override public void onSkipToPrevious() { skip(-1); }
                @Override public void onSeekTo(long pos) { seek((int) pos); updateNotification(); }
                @Override public void onStop() { stopPlayback(); }
            });
            mediaSession.setActive(true);
        } catch (Throwable ignored) { }
    }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent == null || intent.getAction() == null) {
            restorePlayback();
            return START_STICKY;
        }
        String action = intent.getAction();
        if (ACTION_PLAY.equals(action)) {
            startForegroundNow();
            final int requestedIndex = intent.getIntExtra("index", 0);
            pendingSeekPosition = 0;
            loadLibraryAsync(() -> {
                index = requestedIndex;
                playCurrent();
            });
        } else if (ACTION_TOGGLE.equals(action)) {
            toggle();
        } else if (ACTION_NEXT.equals(action)) {
            skip(1);
        } else if (ACTION_PREVIOUS.equals(action)) {
            skip(-1);
        } else if (ACTION_STOP.equals(action)) {
            stopPlayback();
        }
        return START_STICKY;
    }

    private void restorePlayback() {
        SharedPreferences preferences = getSharedPreferences(PREFS, MODE_PRIVATE);
        if (!preferences.getBoolean("playing", false)) {
            stopSelf();
            return;
        }

        startForegroundNow();
        String savedUri = preferences.getString("uri", null);
        int savedIndex = preferences.getInt("index", 0);
        int savedPosition = preferences.getInt("position", 0);

        loadLibraryAsync(() -> {
            index = savedUri == null ? savedIndex : uris.indexOf(savedUri);
            if (index < 0) index = savedIndex;
            pendingSeekPosition = savedPosition;
            playCurrent();
        });
    }

    private void saveQueuedState() {
        try {
            getSharedPreferences(PREFS, MODE_PRIVATE).edit()
                    .putBoolean("playing", true)
                    .putInt("index", index)
                    .putString("uri", index >= 0 && index < uris.size() ? uris.get(index) : "")
                    .putInt("position", pendingSeekPosition)
                    .apply();
        } catch (Throwable ignored) { }
    }

    private void savePlaybackState(boolean playing) {
        try {
            SharedPreferences.Editor editor = getSharedPreferences(PREFS, MODE_PRIVATE).edit()
                    .putBoolean("playing", playing).putInt("index", index);
            if (index >= 0 && index < uris.size()) editor.putString("uri", uris.get(index));
            if (player != null && prepared) editor.putInt("position", player.getCurrentPosition());
            else if (!playing) editor.putInt("position", 0);
            editor.apply();
        } catch (Throwable ignored) { }
    }

    private void loadLibraryAsync(Runnable onLoaded) {
        final int generation = ++libraryLoadGeneration;

        libraryExecutor.execute(() -> {
            ArrayList<String> loadedUris = new ArrayList<>();
            ArrayList<String> loadedTitles = new ArrayList<>();
            ArrayList<String> loadedArtists = new ArrayList<>();

            String[] projection = {
                MediaStore.Audio.Media._ID,
                MediaStore.Audio.Media.TITLE,
                MediaStore.Audio.Media.ARTIST
            };

            try (Cursor cursor = getContentResolver().query(
                    MediaStore.Audio.Media.EXTERNAL_CONTENT_URI,
                    projection,
                    MediaStore.Audio.Media.IS_MUSIC + "!=0",
                    null,
                    MediaStore.Audio.Media.TITLE + " COLLATE NOCASE ASC")) {
                if (cursor != null) {
                    int id = cursor.getColumnIndexOrThrow(MediaStore.Audio.Media._ID);
                    int title = cursor.getColumnIndexOrThrow(MediaStore.Audio.Media.TITLE);
                    int artist = cursor.getColumnIndexOrThrow(MediaStore.Audio.Media.ARTIST);

                    while (cursor.moveToNext()) {
                        long trackId = cursor.getLong(id);
                        loadedUris.add(ContentUris.withAppendedId(
                                MediaStore.Audio.Media.EXTERNAL_CONTENT_URI, trackId).toString());
                        loadedTitles.add(cursor.getString(title));
                        loadedArtists.add(cursor.getString(artist));
                    }
                }
            } catch (Throwable ignored) {
            }

            mainHandler.post(() -> {
                if (generation != libraryLoadGeneration || instance != this) return;

                uris.clear();
                titles.clear();
                artists.clear();

                uris.addAll(loadedUris);
                titles.addAll(loadedTitles);
                artists.addAll(loadedArtists);

                onLoaded.run();
            });
        });
    }

    private void playCurrent() {
        if (index < 0 || index >= uris.size()) { stopPlayback(); return; }
        saveQueuedState();
        abandonAudioFocus();
        if (!requestAudioFocus()) { stopPlayback(); return; }
        releasePlayer();
        prepared = false;
        try {
            player = new MediaPlayer();
            player.setWakeMode(getApplicationContext(), PowerManager.PARTIAL_WAKE_LOCK);
            player.setAudioAttributes(new AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build());
            player.setDataSource(this, Uri.parse(uris.get(index)));
            player.setOnPreparedListener(mp -> {
                if (player != mp) return;
                prepared = true;
                try {
                    if (pendingSeekPosition > 0) mp.seekTo(Math.min(pendingSeekPosition, mp.getDuration()));
                    pendingSeekPosition = 0;
                    mp.start();
                } catch (Throwable ignored) { stopPlayback(); return; }
                savePlaybackState(true);
                updateNotification();
            });
            player.setOnCompletionListener(mp -> {
                if (player != mp) return;
                if (index + 1 < uris.size()) { index++; playCurrent(); }
                else stopPlayback();
            });
            player.setOnErrorListener((mp, what, extra) -> {
                if (index + 1 < uris.size()) { index++; playCurrent(); }
                else stopPlayback();
                return true;
            });
            player.prepareAsync();
            startForegroundNow();
            updateNotification();
        } catch (Throwable error) {
            stopPlayback();
        }
    }

    private void toggleIfPaused() {
        if (player == null) {
            if (!uris.isEmpty() && index >= 0) playCurrent();
        } else if (prepared && !isActuallyPlaying() && requestAudioFocus()) {
            try { player.start(); savePlaybackState(true); updateNotification(); } catch (Throwable ignored) { }
        }
    }

    private void pauseFromSession() {
        resumeOnFocusGain = false;
        try { if (player != null && prepared && player.isPlaying()) player.pause(); } catch (Throwable ignored) { }
        abandonAudioFocus();
        savePlaybackState(false);
        updateNotification();
    }

    private void toggle() {
        if (player == null) {
            if (!uris.isEmpty() && index >= 0) playCurrent();
            return;
        }
        if (!prepared) return;
        try {
            if (player.isPlaying()) {
                player.pause();
                resumeOnFocusGain = false;
                savePlaybackState(false);
                abandonAudioFocus();
            } else if (requestAudioFocus()) {
                player.start();
                resumeOnFocusGain = false;
                savePlaybackState(true);
            }
            updateNotification();
        } catch (Throwable ignored) { }
    }

    private void skip(int direction) {
        if (uris.isEmpty()) return;
        if (direction < 0 && index <= 0) index = 0;
        else if (direction > 0 && index >= uris.size() - 1) index = uris.size() - 1;
        else index += direction;
        playCurrent();
    }

    private void seek(int positionMs) {
        try {
            if (player != null && prepared) {
                player.seekTo(Math.max(0, Math.min(positionMs, player.getDuration())));
                savePlaybackState(player.isPlaying());
            }
        } catch (Throwable ignored) { }
    }

    private boolean requestAudioFocus() {
        if (audioManager == null) return true;
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                if (focusRequest == null) {
                    focusRequest = new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN)
                            .setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
                                    .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build())
                            .setOnAudioFocusChangeListener(this).build();
                }
                return audioManager.requestAudioFocus(focusRequest) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED;
            }
            //noinspection deprecation
            return audioManager.requestAudioFocus(this, AudioManager.STREAM_MUSIC, AudioManager.AUDIOFOCUS_GAIN)
                    == AudioManager.AUDIOFOCUS_REQUEST_GRANTED;
        } catch (Throwable ignored) { return false; }
    }

    private void abandonAudioFocus() {
        if (audioManager == null) return;
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O && focusRequest != null) audioManager.abandonAudioFocusRequest(focusRequest);
            else {
                //noinspection deprecation
                audioManager.abandonAudioFocus(this);
            }
        } catch (Throwable ignored) { }
    }

    @Override public void onAudioFocusChange(int focusChange) {
        if (focusChange == AudioManager.AUDIOFOCUS_LOSS) {
            resumeOnFocusGain = false;
            try { if (player != null && prepared && player.isPlaying()) player.pause(); } catch (Throwable ignored) { }
            abandonAudioFocus();
            savePlaybackState(false);
            updateNotification();
        } else if (focusChange == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT
                || focusChange == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK) {
            resumeOnFocusGain = isActuallyPlaying();
            try { if (player != null && prepared && player.isPlaying()) player.pause(); } catch (Throwable ignored) { }
            if (resumeOnFocusGain) savePlaybackState(true);
            updateNotification();
        } else if (focusChange == AudioManager.AUDIOFOCUS_GAIN) {
            if (resumeOnFocusGain) {
                resumeOnFocusGain = false;
                try { if (player != null && prepared && !player.isPlaying()) player.start(); } catch (Throwable ignored) { }
                savePlaybackState(isActuallyPlaying());
            }
            updateNotification();
        }
    }

    private void startForegroundNow() {
        if (foreground) return;
        try {
            startForeground(NOTIFICATION_ID, buildNotification());
            foreground = true;
        } catch (Throwable ignored) { }
    }

    private void updateNotification() {
        Notification notification = buildNotification();
        if (!foreground) {
            try { startForeground(NOTIFICATION_ID, notification); foreground = true; }
            catch (Throwable ignored) { }
        } else {
            try { ((NotificationManager) getSystemService(NOTIFICATION_SERVICE)).notify(NOTIFICATION_ID, notification); }
            catch (Throwable ignored) { }
        }
    }

    private Notification buildNotification() {
        String title = titleAt(index);
        String artist = artistAt(index);
        Intent open = new Intent(this, LaunchActivity.class);
        open.setFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent content = PendingIntent.getActivity(this, 1, open, pendingFlags());
        boolean playing = isActuallyPlaying();
        updateMediaSession(playing);
        NotificationCompat.Builder builder = new NotificationCompat.Builder(this, CHANNEL_ID)
                .setSmallIcon(R.drawable.notification)
                .setContentTitle(title)
                .setContentText(artist)
                .setContentIntent(content)
                .setDeleteIntent(actionIntent(ACTION_STOP, 6))
                .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
                .setOnlyAlertOnce(true)
                .setCategory(NotificationCompat.CATEGORY_TRANSPORT)
                .setOngoing(playing)
                .setShowWhen(false)
                .setStyle(Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP && mediaSession != null
                        ? new Notification.MediaStyle()
                                .setMediaSession((android.media.session.MediaSession.Token) mediaSession.getSessionToken().getToken())
                                .setShowActionsInCompactView(0, 1, 2)
                        : null)
                .addAction(android.R.drawable.ic_media_previous, "Предыдущий", actionIntent(ACTION_PREVIOUS, 2))
                .addAction(playing ? android.R.drawable.ic_media_pause : android.R.drawable.ic_media_play,
                        playing ? "Пауза" : "Продолжить", actionIntent(ACTION_TOGGLE, 3))
                .addAction(android.R.drawable.ic_media_next, "Следующий", actionIntent(ACTION_NEXT, 4))
                .addAction(android.R.drawable.ic_menu_close_clear_cancel, "Остановить", actionIntent(ACTION_STOP, 5));
        return builder.build();
    }

    private void updateMediaSession(boolean playing) {
        if (mediaSession == null) return;
        try {
            mediaSession.setMetadata(new MediaMetadataCompat.Builder()
                    .putString(MediaMetadataCompat.METADATA_KEY_TITLE, titleAt(index))
                    .putString(MediaMetadataCompat.METADATA_KEY_ARTIST, artistAt(index))
                    .putLong(MediaMetadataCompat.METADATA_KEY_DURATION, getDuration())
                    .build());
            long state = playing ? PlaybackStateCompat.STATE_PLAYING : (player == null ? PlaybackStateCompat.STATE_STOPPED : PlaybackStateCompat.STATE_PAUSED);
            PlaybackStateCompat.Builder stateBuilder = new PlaybackStateCompat.Builder()
                    .setActions(PlaybackStateCompat.ACTION_PLAY | PlaybackStateCompat.ACTION_PAUSE
                            | PlaybackStateCompat.ACTION_PLAY_PAUSE | PlaybackStateCompat.ACTION_SKIP_TO_NEXT
                            | PlaybackStateCompat.ACTION_SKIP_TO_PREVIOUS | PlaybackStateCompat.ACTION_SEEK_TO
                            | PlaybackStateCompat.ACTION_STOP)
                    .setState(state, getPosition(), playing ? 1f : 0f);
            mediaSession.setPlaybackState(stateBuilder.build());
        } catch (Throwable ignored) { }
    }

    private PendingIntent actionIntent(String action, int requestCode) {
        Intent intent = new Intent(this, ZetraMusicPlaybackService.class).setAction(action);
        return PendingIntent.getService(this, requestCode, intent, pendingFlags());
    }

    private int pendingFlags() {
        return PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0);
    }

    private String titleAt(int i) { return i >= 0 && i < titles.size() && !TextUtils.isEmpty(titles.get(i)) ? titles.get(i) : "Музыка ZetraGram"; }
    private String artistAt(int i) { return i >= 0 && i < artists.size() && !TextUtils.isEmpty(artists.get(i)) ? artists.get(i) : "Локальная библиотека"; }
    private boolean isActuallyPlaying() { try { return player != null && prepared && player.isPlaying(); } catch (Throwable ignored) { return false; } }

    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationChannel channel = new NotificationChannel(CHANNEL_ID, "Музыкальный плеер", NotificationManager.IMPORTANCE_LOW);
            channel.setDescription("Управление воспроизведением музыки ZetraGram");
            channel.setShowBadge(false);
            NotificationManager manager = getSystemService(NotificationManager.class);
            if (manager != null) manager.createNotificationChannel(channel);
        }
    }

    private void releasePlayer() {
        if (player != null) {
            try { player.setOnPreparedListener(null); player.setOnCompletionListener(null); player.setOnErrorListener(null); player.release(); }
            catch (Throwable ignored) { }
            player = null;
        }
        prepared = false;
    }

    private void stopPlayback() {
        libraryLoadGeneration++;
        try { getSharedPreferences(PREFS, MODE_PRIVATE).edit().clear().apply(); } catch (Throwable ignored) { }
        pendingSeekPosition = 0;
        releasePlayer();
        abandonAudioFocus();
        index = -1;
        uris.clear(); titles.clear(); artists.clear();
        if (foreground) {
            try { stopForeground(true); } catch (Throwable ignored) { }
            foreground = false;
        }
        stopSelf();
    }

    @Override public void onDestroy() {
        libraryLoadGeneration++;
        releasePlayer();
        abandonAudioFocus();
        try { unregisterReceiver(noisyReceiver); } catch (Throwable ignored) { }
        if (mediaSession != null) {
            try { mediaSession.setActive(false); mediaSession.release(); } catch (Throwable ignored) { }
            mediaSession = null;
        }
        if (instance == this) instance = null;
        super.onDestroy();
    }

    @Nullable @Override public IBinder onBind(Intent intent) { return null; }
}
