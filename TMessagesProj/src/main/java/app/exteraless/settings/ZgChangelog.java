package app.exteraless.settings;

import android.content.Context;
import org.json.JSONArray;
import org.json.JSONObject;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.Theme;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;

public final class ZgChangelog {
    private static JSONObject fetchJson(String urlStr) {
        try {
            HttpURLConnection c = (HttpURLConnection) new URL(urlStr).openConnection();
            c.setConnectTimeout(8000);
            c.setReadTimeout(8000);
            c.setRequestProperty("User-Agent", "ZetraGram");
            c.setInstanceFollowRedirects(true);
            if (c.getResponseCode() >= 400) return null;
            BufferedReader br = new BufferedReader(new InputStreamReader(c.getInputStream(), StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder(); String line;
            while ((line = br.readLine()) != null) sb.append(line);
            br.close();
            return new JSONObject(sb.toString());
        } catch (Throwable t) { return null; }
    }

    public static void showWhatsNewDialog(Context ctx) {
        if (ctx == null) return;
        new Thread(() -> {
            try {
                JSONObject c = fetchJson("https://raw.githubusercontent." + "com/rowwwex/ZetraGram/main/changelog.json");
                StringBuilder sb = new StringBuilder();
                String nl = System.lineSeparator();
                if (c != null && c.optJSONArray("versions") != null) {
                    JSONArray arr = c.getJSONArray("versions");
                    for (int i = 0; i < arr.length(); i++) {
                        JSONObject v = arr.getJSONObject(i);
                        if (i > 0) sb.append(nl).append(nl);
                        sb.append("v").append(v.optString("version")).append(nl);
                        sb.append(v.optString("notes"));
                    }
                }
                String res = sb.toString().trim();
                if (res.isEmpty()) res = "Пока нет данных об изменениях. Попробуйте позже — список обновляется автоматически с каждым релизом.";
                final String text = res;
                AndroidUtilities.runOnUIThread(() -> {
                    android.widget.TextView tv = new android.widget.TextView(ctx);
                    int pad = AndroidUtilities.dp(20);
                    tv.setPadding(pad, AndroidUtilities.dp(12), pad, AndroidUtilities.dp(8));
                    tv.setText(text);
                    tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 15);
                    tv.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
                    tv.setLineSpacing(AndroidUtilities.dp(2), 1f);
                    new AlertDialog.Builder(ctx).setTitle("Что нового?").setView(tv)
                            .setPositiveButton("Закрыть", null).show();
                });
            } catch (Throwable t) {
                AndroidUtilities.runOnUIThread(() -> new AlertDialog.Builder(ctx)
                        .setTitle("Что нового?")
                        .setMessage("Не удалось загрузить список изменений. Проверьте соединение.")
                        .setPositiveButton("ОК", null).show());
            }
        }).start();
    }
}