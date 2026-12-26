package org.telegram.messenger;

import android.app.backup.BackupAgentHelper;

/**
 * Authentication tokens in saved_tokens and saved_tokens_login are secrets.
 * They must never be copied to Android Auto Backup or device-to-device restore.
 * The manifest disables backup; this empty helper is retained because older
 * code still calls requestBackup().
 */
public class BackupAgent extends BackupAgentHelper {
    @Override
    public void onCreate() {
        // Intentionally do not register SharedPreferencesBackupHelper.
    }

    public static void requestBackup() {
        // Intentionally disabled: authentication tokens are not backup data.
    }
}
