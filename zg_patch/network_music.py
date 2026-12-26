"""Validation for ZetraGram's local music player and foreground service.

This module intentionally never generates or overwrites Java sources.
"""
import os
import xml.etree.ElementTree as ET

SRC = "TMessagesProj/src/main/java"
MUSIC_ACTIVITY = os.path.join(SRC, "org/telegram/ui/MusicActivity.java")
PLAYBACK_SERVICE = os.path.join(SRC, "org/telegram/messenger/ZetraMusicPlaybackService.java")
SETTINGS_PATH = os.path.join(SRC, "app/exteraless/settings/OpenExteraSettingsActivity.java")
MANIFEST_PATH = "TMessagesProj/src/main/AndroidManifest.xml"


def apply():
    for path in (MUSIC_ACTIVITY, PLAYBACK_SERVICE, SETTINGS_PATH, MANIFEST_PATH):
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Required music integration file is missing: {path}")

    with open(MUSIC_ACTIVITY, "r", encoding="utf-8") as f:
        activity = f.read()
    with open(PLAYBACK_SERVICE, "r", encoding="utf-8") as f:
        service = f.read()
    with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
        settings = f.read()
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = f.read()

    checks = {
        "MediaStore library in activity": "MediaStore.Audio.Media" in activity,
        "service-based playback controls": "ZetraMusicPlaybackService" in activity,
        "MediaPlayer playback engine": "new MediaPlayer()" in service,
        "foreground media service": "startForeground(" in service,
        "notification controls": "ACTION_NEXT" in service and "ACTION_TOGGLE" in service,
        "media session": "MediaSessionCompat" in service,
        "settings entry": "musicRow" in settings and "new org.telegram.ui.MusicActivity()" in settings,
        "manifest service registration": "org.telegram.messenger.ZetraMusicPlaybackService" in manifest,
        "foreground playback permission": "android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK" in manifest,
    }
    failed = [name for name, ok in checks.items() if not ok]
    if failed:
        raise RuntimeError("Music integration validation failed: " + ", ".join(failed))

    ET.parse(MANIFEST_PATH)
    print("[network_music] Local library, foreground playback service, notification/media session and settings entry verified.")
