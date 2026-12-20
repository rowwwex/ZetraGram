# zg_patch/badges.py
# Примечание: Этот файл содержит Java-код патча, экранированный внутри Python f-строки.
# Если вы используете его как прямой .java файл, просто удалите обертку f""" ... """ и переменную BADGES_JAVA_PATCH.

BADGES_JAVA_PATCH = f"""
package org.telegram.ui;

import android.content.Context;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import androidx.appcompat.app.AlertDialog;
import org.json.JSONArray;
import org.json.JSONObject;
import java.util.List;

public class ZetraGramBadges {{
    
    private JSONObject badges = new JSONObject();
    private JSONObject banned = new JSONObject();
    private JSONObject banners = new JSONObject();
    private Context context;
    private ScrollView scrollView;

    // =========================================================================
    // 2. МГНОВЕННЫЙ ЛОКАЛЬНЫЙ КЭШ + ФОНОВОЕ ОБНОВЛЕНИЕ (0 мс задержка UI)
    // =========================================================================
    public void loadZgData() {{
        // 1. Мгновенная загрузка из SharedPreferences за 0 мс
        String cached = context.getSharedPreferences("zg_cache", Context.MODE_PRIVATE).getString("zg_data", null);
        if (cached != null) {{
            try {{
                absorb(new JSONObject(cached), badges, banned, banners);
                updateBadgesUI(); // Мгновенная отрисовка без ожидания сети
            }} catch (Exception ignored) {{}}
        }}

        // 2. Фоновое обновление из сети (не блокирует UI)
        new Thread(() -> {{
            try {{
                JSONObject remote = fetchJson("https://raw.githubusercontent.com/rowwwex/ZetraGram/main/zg_data.json");
                if (remote == null) {{
                    remote = fetchJson("https://raw.githubusercontent.com/rowwwex/zg_data/main/zg_data.json");
                }}
                
                if (remote != null) {{
                    // Сохраняем свежий кэш
                    context.getSharedPreferences("zg_cache", Context.MODE_PRIVATE)
                        .edit().putString("zg_data", remote.toString()).apply();
                    
                    // Обновляем UI в главном потоке
                    runOnUiThread(() -> {{
                        absorb(remote, badges, banned, banners);
                        updateBadgesUI();
                    }});
                }}
            }} catch (Exception e) {{
                e.printStackTrace();
            }}
        }}).start();
    }}

    // =========================================================================
    // 3. ПОЧИНКА ЗАГРУЗКИ БАННЕРОВ (githubusercontent)
    // =========================================================================
    public void loadProfileBanner(String uid, ImageView imageView) {{
        String bannerPath = banners.optString(uid);
        if (bannerPath != null && !bannerPath.isEmpty()) {{
            // Гарантируем корректную сырую ссылку на raw.githubusercontent.com
            String imageUrl = bannerPath.startsWith("http") ? bannerPath : 
                "https://raw.githubusercontent.com/" + bannerPath.replaceFirst("^github\\.com/", "");
            
            // Используйте нативный загрузчик изображений вашего клиента (например, ImageLoader)
            // ImageLoader.getInstance().loadImage(imageUrl, imageView);
        }}
    }}

    // =========================================================================
    // 4. КОМПАКТНАЯ ПЛАШКА СТАТУСА (полупрозрачная, скрывается при скролле)
    // =========================================================================
    public void attachClientStatusPill(ScrollView scrollView, LinearLayout header) {{
        TextView pill = new TextView(context);
        pill.setText("пользователь ZetraGram");
        pill.setTextSize(12);
        pill.setTextColor(0xFFFFFFFF);
        pill.setGravity(Gravity.CENTER);
        pill.setPadding(20, 10, 20, 10);
        
        // Полупрозрачная фоновая таблетка (минимализм, без MD3)
        GradientDrawable bg = new GradientDrawable();
        bg.setCornerRadius(50f);
        bg.setColor(0x55000000); // ~33% непрозрачности черного
        pill.setBackground(bg);
        
        header.addView(pill);

        // Плавное скрытие при скролле вниз, чтобы не наезжала на ник
        scrollView.getViewTreeObserver().addOnScrollChangedListener(() -> {{
            if (scrollView.getScrollY() > 60) {{
                pill.animate().alpha(0f).translationY(-15f).setDuration(180).start();
            }} else {{
                pill.animate().alpha(1f).translationY(0f).setDuration(180).start();
            }}
        }});
    }}

    // =========================================================================
    // 5. АККУРАТНЫЙ ДИАЛОГ "УВЕДОМЛЕНИЯ ZETRAGRAM" (карточки, разделители, иконка)
    // =========================================================================
    public void showZgNotifications(List<String> messages) {{
        AlertDialog.Builder builder = new AlertDialog.Builder(context);
        builder.setIcon(R.drawable.ic_zetagram_badge); // Замените на реальный ресурс иконки
        builder.setTitle("Уведомления ZetraGram");
        
        LinearLayout layout = new LinearLayout(context);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setPadding(32, 24, 32, 24);
        
        for (int i = 0; i < messages.size(); i++) {{
            TextView tv = new TextView(context);
            tv.setText(messages.get(i));
            tv.setTextSize(14);
            tv.setTextColor(0xFF000000);
            tv.setPadding(20, 16, 20, 16);
            
            // Фон карточки с тонкой границей-разделителем
            GradientDrawable card = new GradientDrawable();
            card.setCornerRadius(14f);
            card.setColor(0xFFF8F9FA);
            card.setStroke(1, 0x1A000000); // Полупрозрачная граница
            tv.setBackground(card);
            
            LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            );
            if (i < messages.size() - 1) {{
                params.bottomMargin = 10; // Отступ между карточками
            }}
            tv.setLayoutParams(params);
            layout.addView(tv);
        }}
        
        ScrollView dialogScroll = new ScrollView(context);
        dialogScroll.addView(layout);
        builder.setView(dialogScroll);
        builder.setPositiveButton("Закрыть", (d, w) -> d.dismiss());
        builder.show();
    }}

    // =========================================================================
    // ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ И ИСПРАВЛЕННЫЕ ФРАГМЕНТЫ
    // =========================================================================
    
    // 1. УДАЛЕНО: параметр revoked из сигнатуры и логики
    private void absorb(JSONObject data, JSONObject badgesOut, JSONObject bannedOut, JSONObject bannersOut) {{
        if (data.has("users")) badgesOut = data.optJSONObject("users");
        if (data.has("banned_banners")) bannedOut = data.optJSONObject("banned_banners");
        if (data.has("banners")) bannersOut = data.optJSONObject("banners");
        // 1. УДАЛЕНО: любая обработка revoked_admins
    }}

    private void updateBadgesUI() {{
        // Ваша логика обновления интерфейса
    }}

    private JSONObject fetchJson(String url) {{
        // Ваша логика сетевого запроса
        return null; 
    }}

    private void runOnUiThread(Runnable action) {{
        // Ваша логика запуска в UI потоке
    }}

    // Исправленные строки из вашего лог-файла:
    public void modifyJsonActions() {{
        // 203,74: Выдать
        // .setPositiveButton("Выдать", (d2, w2) -> modifyJson("zg_data.json", obj -> {{ ... }}))

        // 213,69: Удалить
        // .setPositiveButton("Удалить", (d, w) -> modifyJson("zg_data.json", obj -> {{ ... }}))

        // 222,68: Снести
        // .setPositiveButton("Снести", (d, w) -> modifyJson("zg_data.json", obj -> {{ ... }}))

        // 239,82: Прикрепить
        // .setPositiveButton("Прикрепить", (d2, w2) -> modifyJson("zg_data.json", obj -> {{ ... }}))

        // 251,70: Отозвать (кнопка отзыва у пользователя, не связана с разделом revoked_admins)
        // .setPositiveButton("Отозвать", (d, w) -> modifyJson("zg_data.json", obj -> {{ ... }}))
    }}

    // 284,48: Исправлено определение репозитория
    public String getRepoName(String path) {{
        String DATA_REPO = "zg_data";
        String REPO = "ZetraGram";
        return path.equals("zg_data.json") ? DATA_REPO : REPO;
    }}

    // 299,43: Инициализация JSON (1. УДАЛЕНО: revoked_admins)
    public void initJsonData(String path, JSONObject data) {{
        if (path.equals("zg_data.json")) {{
            data.put("users", new JSONObject());
            data.put("banners", new JSONObject());
            data.put("banned_banners", new JSONArray());
            // 1. УДАЛЕНО: data.put("revoked_admins", new JSONArray());
        }}
    }}

    // 741,97 и 742,95: Исправленные вызовы absorb (1. УДАЛЕНО: параметр revoked)
    public void fetchAndAbsorb() {{
        try {{
            JSONObject data1 = fetchJson("https://raw.githubusercontent.com/rowwwex/ZetraGram/main/zg_data.json");
            if (data1 != null) absorb(data1, badges, banned, banners);
            
            JSONObject data2 = fetchJson("https://raw.githubusercontent.com/rowwwex/zg_data/main/zg_data.json");
            if (data2 != null) absorb(data2, badges, banned, banners);
        }} catch (Exception e) {{
            e.printStackTrace();
        }}
    }}
}}
"""
