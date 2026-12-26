package org.telegram.messenger;

import android.content.Context;
import android.content.SharedPreferences;

import org.telegram.tgnet.SerializedData;
import org.telegram.tgnet.TLRPC;

import java.util.ArrayList;
import java.util.List;

public class AuthTokensHelper {

    public static ArrayList<TLRPC.TL_auth_loggedOut> getSavedLogOutTokens() {
        SharedPreferences preferences = ApplicationLoader.applicationContext.getSharedPreferences("saved_tokens", Context.MODE_PRIVATE);
        int count = preferences.getInt("count", 0);
        if (count == 0) {
            return null;
        }

        ArrayList<TLRPC.TL_auth_loggedOut> tokens = new ArrayList<>();
        boolean needsMigration = false;
        for (int i = 0; i < count; i++) {
            String value = preferences.getString("log_out_token_" + i, "");
            if (!AuthTokensCrypto.isEncrypted(value)) {
                needsMigration = true;
            }
            try {
                SerializedData data = new SerializedData(AuthTokensCrypto.decode(value));
                TLRPC.TL_auth_loggedOut token = TLRPC.TL_auth_loggedOut.TLdeserialize(
                        data, data.readInt32(true), true);
                if (token != null) {
                    tokens.add(token);
                }
            } catch (Exception e) {
                FileLog.e(e);
            }
        }
        if (needsMigration && !tokens.isEmpty()) {
            saveLogOutTokens(tokens);
        }
        return tokens.isEmpty() ? null : tokens;
    }

    public static void saveLogOutTokens(ArrayList<TLRPC.TL_auth_loggedOut> tokens) {
        if (tokens == null) {
            return;
        }
        SharedPreferences preferences = ApplicationLoader.applicationContext.getSharedPreferences("saved_tokens", Context.MODE_PRIVATE);
        ArrayList<String> encrypted = new ArrayList<>();
        for (int i = 0; i < Math.min(20, tokens.size()); i++) {
            try {
                TLRPC.TL_auth_loggedOut token = tokens.get(i);
                SerializedData data = new SerializedData(token.getObjectSize());
                token.serializeToStream(data);
                encrypted.add(AuthTokensCrypto.encode(data.toByteArray()));
            } catch (Exception e) {
                FileLog.e(e);
                return; // Do not replace existing tokens with a partial/plaintext set.
            }
        }
        SharedPreferences.Editor editor = preferences.edit().clear();
        editor.putInt("count", encrypted.size());
        for (int i = 0; i < encrypted.size(); i++) {
            editor.putString("log_out_token_" + i, encrypted.get(i));
        }
        editor.apply();
    }

    public static ArrayList<TLRPC.TL_auth_authorization> getSavedLogInTokens() {
        SharedPreferences preferences = ApplicationLoader.applicationContext.getSharedPreferences("saved_tokens_login", Context.MODE_PRIVATE);
        int count = preferences.getInt("count", 0);
        if (count == 0) {
            return null;
        }

        ArrayList<TLRPC.TL_auth_authorization> tokens = new ArrayList<>();
        boolean needsMigration = false;
        for (int i = 0; i < count; i++) {
            String value = preferences.getString("log_in_token_" + i, "");
            if (!AuthTokensCrypto.isEncrypted(value)) {
                needsMigration = true;
            }
            try {
                SerializedData data = new SerializedData(AuthTokensCrypto.decode(value));
                TLRPC.auth_Authorization token = TLRPC.auth_Authorization.TLdeserialize(
                        data, data.readInt32(true), true);
                if (token instanceof TLRPC.TL_auth_authorization) {
                    tokens.add((TLRPC.TL_auth_authorization) token);
                }
            } catch (Exception e) {
                FileLog.e(e);
            }
        }
        if (needsMigration && !tokens.isEmpty()) {
            saveLogInTokens(tokens);
        }
        return tokens.isEmpty() ? null : tokens;
    }

    public static void saveLogInToken(TLRPC.TL_auth_authorization token) {
        if (token == null) {
            return;
        }
        ArrayList<TLRPC.TL_auth_authorization> tokens = getSavedLogInTokens();
        if (tokens == null) {
            tokens = new ArrayList<>();
        }
        tokens.add(0, token);
        saveLogInTokens(tokens);
    }

    private static void saveLogInTokens(ArrayList<TLRPC.TL_auth_authorization> tokens) {
        SharedPreferences preferences = ApplicationLoader.applicationContext.getSharedPreferences("saved_tokens_login", Context.MODE_PRIVATE);
        ArrayList<String> encrypted = new ArrayList<>();
        for (int i = 0; i < Math.min(20, tokens.size()); i++) {
            try {
                TLRPC.TL_auth_authorization token = tokens.get(i);
                SerializedData data = new SerializedData(token.getObjectSize());
                token.serializeToStream(data);
                encrypted.add(AuthTokensCrypto.encode(data.toByteArray()));
            } catch (Exception e) {
                FileLog.e(e);
                return; // Keep existing tokens if Keystore encryption fails.
            }
        }
        SharedPreferences.Editor editor = preferences.edit().clear();
        editor.putInt("count", encrypted.size());
        for (int i = 0; i < encrypted.size(); i++) {
            editor.putString("log_in_token_" + i, encrypted.get(i));
        }
        editor.apply();
        BackupAgent.requestBackup();
    }

    public static void addLogOutToken(TLRPC.TL_auth_loggedOut response) {
        if (response == null) {
            return;
        }
        SharedPreferences preferences = ApplicationLoader.applicationContext.getSharedPreferences("saved_tokens", Context.MODE_PRIVATE);
        int count = preferences.getInt("count", 0);
        if (count >= 20) {
            return;
        }
        try {
            SerializedData data = new SerializedData(response.getObjectSize());
            response.serializeToStream(data);
            String encrypted = AuthTokensCrypto.encode(data.toByteArray());
            preferences.edit().putString("log_out_token_" + count, encrypted)
                    .putInt("count", count + 1).apply();
            BackupAgent.requestBackup();
        } catch (Exception e) {
            FileLog.e(e);
        }
    }

    public static void clearLogInTokens() {
        ApplicationLoader.applicationContext.getSharedPreferences("saved_tokens_login", Context.MODE_PRIVATE).edit().clear().apply();
        ApplicationLoader.applicationContext.getSharedPreferences("saved_tokens", Context.MODE_PRIVATE).edit().clear().apply();
    }
}
