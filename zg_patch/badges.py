import os
import re
import hashlib
from PIL import Image, ImageDraw

def patch_file(path, fn):
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            txt = f.read()
        new_txt = fn(txt)
        if new_txt != txt:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_txt)

def generate_badge_icons():
    badges_src = "TMessagesProj/src/main/assets/zg_badges"
    res_nodpi = "TMessagesProj/src/main/res/drawable-nodpi"
    os.makedirs(res_nodpi, exist_ok=True)
    badge_keys = ["zetragram", "verify", "dev", "creator", "friend", "bug", "vip", "first", "mod", "clown"]
    for bkey in badge_keys:
        p = os.path.join(badges_src, bkey + ".png")
        if os.path.exists(p):
            im = Image.open(p).convert("RGBA").resize((64, 64), Image.LANCZOS)
            px = im.load()
            for y in range(64):
                for x in range(64):
                    r, g, b, a = px[x, y]
                    if r < 15 and g < 15 and b < 15:
                        px[x, y] = (0, 0, 0, 0)
            im.save(os.path.join(res_nodpi, "zg_badge_" + bkey + ".png"))
    other_src = os.path.join(badges_src, "other.png")
    other_dst = os.path.join(res_nodpi, "zg_badge_other.png")
    if not os.path.exists(other_src):
        zsrc = os.path.join(badges_src, "zetragram.png")
        if os.path.exists(zsrc):
            other_src = zsrc
    if os.path.exists(other_src):
        im = Image.open(other_src).convert("RGBA").resize((64, 64), Image.LANCZOS)
        px = im.load()
        for y in range(64):
            for x in range(64):
                r, g, b, a = px[x, y]
                if r < 15 and g < 15 and b < 15:
                    px[x, y] = (0, 0, 0, 0)
        im.save(other_dst)
    else:
        im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([4, 4, 60, 60], fill=(142, 68, 173, 255))
        d.polygon([(32, 15), (36, 28), (49, 32), (36, 36), (32, 49), (28, 36), (15, 32), (28, 28)], fill=(255, 255, 255, 255))
        im.save(other_dst)
            
def apply():
    generate_badge_icons()
    raw_pass = os.environ.get("ADMIN_PASS", "")
    pass_hash = hashlib.sha256(raw_pass.encode("utf-8")).hexdigest() if raw_pass else ""

    control_java = f'''package app.exteraless.settings;

import android.app.Activity;
import org.telegram.ui.ActionBar.AlertDialog;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.text.InputType;
import android.util.Base64;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;
import org.json.JSONArray;
import org.json.JSONObject;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.R;
import org.telegram.messenger.UserConfig;
import org.telegram.messenger.UserObject;
import org.telegram.tgnet.TLRPC;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Cells.TextCell;
import org.telegram.ui.Cells.TextCheckCell;
import org.telegram.ui.Components.BulletinFactory;
import org.telegram.ui.Components.LayoutHelper;
import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;
import tw.nekomimi.nekogram.ui.cells.HeaderCell;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;

public class ZgControlActivity extends BaseNekoSettingsActivity {{
    private static final String PASS_HASH = "{pass_hash}";
    private static final String REPO = "rowwwex/ZetraGram";
    private static final String DATA_REPO = "rowwwex/zg_data";

    private int hAuth, tokenRow, d1;
    private int hBadges, giveBadgeRow, removeBadgeRow, banBannerRow, bannerUrlRow, d2;
    private int hNews, sendNewsRow, d3;

    @Override
    protected void updateRows() {{
        super.updateRows();
        hAuth = addRow("hAuth");
        tokenRow = addRow("token");
        d1 = addRow();
        hBadges = addRow("hBadges");
        giveBadgeRow = addRow("giveBadge");
        removeBadgeRow = addRow("removeBadge");
        banBannerRow = addRow("banBanner");
        bannerUrlRow = addRow("bannerUrl");
        d2 = addRow();
        hNews = addRow("hNews");
        sendNewsRow = addRow("sendNews");
        d3 = addRow();
    }}

    @Override protected String getActionBarTitle() {{ return "Управление ZetraGram"; }}
    @Override protected String getKey() {{ return "ZetraGram_ctrl"; }}
    @Override protected BaseListAdapter createAdapter(Context context) {{ return new ListAdapter(context); }}

    private boolean isDeviceUnlocked() {{
        return PASS_HASH.isEmpty() || ApplicationLoader.applicationContext.getSharedPreferences("zg_admin_sec", 0).getBoolean("dev_unlocked", false);
    }}

    @Override
    public void onResume() {{
        super.onResume();
        if (!ForkInfoActivity.isOwnerAccount() || ZgBadgeStore.isAdminRevoked(UserConfig.getInstance(UserConfig.selectedAccount).getClientUserId())) {{
            finishFragment();
            return;
        }}
        if (!isDeviceUnlocked()) AndroidUtilities.runOnUIThread(this::promptMasterPass);
    }}

    private void promptMasterPass() {{
        if (getParentActivity() == null) return;
        EditText input = new EditText(getParentActivity());
        input.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD);
        input.setHint("Мастер-пароль (один раз для этого устройства)");
        new AlertDialog.Builder(getParentActivity())
            .setTitle("Проверка доступа")
            .setView(input)
            .setNegativeButton("Отмена", (d, w) -> finishFragment())
            .setPositiveButton("Войти", (d, w) -> {{
                if (checkPass(input.getText().toString())) {{
                    ApplicationLoader.applicationContext.getSharedPreferences("zg_admin_sec", 0).edit().putBoolean("dev_unlocked", true).apply();
                }} else {{
                    finishFragment();
                }}
            }}).show();
    }}

    private boolean checkPass(String raw) {{
        if (PASS_HASH.isEmpty()) return true;
        try {{
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] dig = md.digest(raw.getBytes(StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder();
            for (byte b : dig) sb.append(String.format("%02x", b));
            return PASS_HASH.equalsIgnoreCase(sb.toString());
        }} catch (Throwable t) {{ return false; }}
    }}

    private String getToken() {{
        return ApplicationLoader.applicationContext.getSharedPreferences("zg_admin_sec", 0).getString("gh_token", "");
    }}

    @Override
    protected void onItemClick(View view, int position, float x, float y) {{
        if (getParentActivity() == null) return;
        if (!isDeviceUnlocked()) {{ promptMasterPass(); return; }}
        if (position == tokenRow) {{
            EditText et = new EditText(getParentActivity());
            et.setHint("ghp_...");
            et.setText(getToken());
            new AlertDialog.Builder(getParentActivity()).setTitle("GitHub Token (права repo)").setView(et)
                .setPositiveButton("Сохранить", (d, w) -> {{
                    ApplicationLoader.applicationContext.getSharedPreferences("zg_admin_sec", 0).edit().putString("gh_token", et.getText().toString().trim()).apply();
                    if (listView != null && listView.getAdapter() != null) listView.getAdapter().notifyDataSetChanged();
                    BulletinFactory.of(this).createSuccessBulletin("Токен сохранён").show();
                }}).setNegativeButton("Отмена", null).show();
        }} else if (position == giveBadgeRow) {{
            String[] presets = new String[] {{ "Официальный ресурс", "Разработчик", "ZetraGram Premium", "Баг-хантер", "Ранний пользователь", "Активный участник", "Модератор", "Долбоёб", "Близкий круг" }};
            String[] keys = new String[] {{ "verify", "dev", "creator", "bug", "vip", "first", "mod", "clown", "friend" }};
            String[] descs = new String[] {{ "Подтверждённый канал, чат или бот проекта ZetraGram.", "Создатель и главный разработчик клиента ZetraGram.", "Особый премиум-статус за вклад в развитие ZetraGram.", "Выдаётся за поиск критических ошибок и помощь в тестировании сборок.", "Один из первых пользователей, который с ZetraGram с самого старта.", "За высокую активность, помощь пользователям и вклад в жизнь сообщества.", "Официальный модератор и хранитель порядка в сообществе ZetraGram.", "Официально подтверждённый диагноз от разработчика ZetraGram. Обжалованию не подлежит.", "Выдаётся лично создателем ZetraGram самым близким друзьям и соратникам." }};
            new AlertDialog.Builder(getParentActivity()).setTitle("Выбери значок бейджа").setItems(presets, (d, idx) -> {{
                EditText idEt = new EditText(getParentActivity()); idEt.setHint("Telegram ID пользователя"); idEt.setInputType(InputType.TYPE_CLASS_NUMBER);
                new AlertDialog.Builder(getParentActivity()).setTitle(presets[idx]).setMessage(descs[idx]).setView(idEt)
                    .setPositiveButton("Выдать", (d2, w2) -> modifyJson("zg_data.json", obj -> {{
                        String uid = idEt.getText().toString().trim();
                        JSONObject users = obj.optJSONObject("users");
                        if (users == null) {{ users = new JSONObject(); obj.put("users", users); }}
                        if (!uid.isEmpty()) users.put(uid, keys[idx]);
                    }})).setNegativeButton("Отмена", null).show();
            }}).show();
        }} else if (position == removeBadgeRow) {{
            EditText idEt = new EditText(getParentActivity()); idEt.setHint("Telegram ID пользователя"); idEt.setInputType(InputType.TYPE_CLASS_NUMBER);
            new AlertDialog.Builder(getParentActivity()).setTitle("Забрать бейдж").setView(idEt)
                .setPositiveButton("Удалить", (d, w) -> modifyJson("zg_data.json", obj -> {{
                    String uid = idEt.getText().toString().trim();
                    JSONObject users = obj.optJSONObject("users");
                    if (users == null) {{ users = new JSONObject(); obj.put("users", users); }}
                    if (!uid.isEmpty()) users.put(uid, "-");
                }})).setNegativeButton("Отмена", null).show();
        }} else if (position == banBannerRow) {{
            EditText idEt = new EditText(getParentActivity()); idEt.setHint("ID пользователя для сноса баннера"); idEt.setInputType(InputType.TYPE_CLASS_NUMBER);
            new AlertDialog.Builder(getParentActivity()).setTitle("Снести баннер по ID").setView(idEt)
                .setPositiveButton("Снести", (d, w) -> modifyJson("zg_data.json", obj -> {{
                    String uid = idEt.getText().toString().trim();
                    if (!uid.isEmpty()) {{
                        JSONArray bb = obj.optJSONArray("banned_banners");
                        if (bb == null) {{ bb = new JSONArray(); obj.put("banned_banners", bb); }}
                        bb.put(uid);
                        JSONObject bn = obj.optJSONObject("banners");
                        if (bn != null) bn.remove(uid);
                    }}
                }})).setNegativeButton("Отмена", null).show();
        }} else if (position == bannerUrlRow) {{
            EditText idEt = new EditText(getParentActivity()); idEt.setHint("Telegram ID пользователя"); idEt.setInputType(InputType.TYPE_CLASS_NUMBER);
            new AlertDialog.Builder(getParentActivity()).setTitle("Прикрепить баннер по ID").setView(idEt)
                .setPositiveButton("Далее", (d, w) -> {{
                    String uid = idEt.getText().toString().trim();
                    EditText urlEt = new EditText(getParentActivity()); urlEt.setHint("Прямая ссылка на картинку (https://...)");
                    new AlertDialog.Builder(getParentActivity()).setTitle("Ссылка на баннер").setView(urlEt)
                        .setPositiveButton("Прикрепить", (d2, w2) -> modifyJson("zg_data.json", obj -> {{
                            String url = urlEt.getText().toString().trim();
                            if (!uid.isEmpty() && !url.isEmpty()) {{
                                JSONObject banners = obj.optJSONObject("banners");
                                if (banners == null) {{ banners = new JSONObject(); obj.put("banners", banners); }}
                                banners.put(uid, url);
                            }}
                        }})).setNegativeButton("Отмена", null).show();
                }}).setNegativeButton("Отмена", null).show();
        }} else if (position == sendNewsRow) {{
            EditText msgEt = new EditText(getParentActivity()); msgEt.setHint("Текст уведомления для всех");
            new AlertDialog.Builder(getParentActivity()).setTitle("Отправить уведомление").setView(msgEt)
                .setPositiveButton("Отправить", (d, w) -> modifyJson("announcements.json", obj -> {{
                    String text = msgEt.getText().toString().trim();
                    if (!text.isEmpty()) {{
                        JSONObject item = new JSONObject();
                        item.put("id", System.currentTimeMillis());
                        item.put("text", text);
                        JSONArray items = obj.optJSONArray("items");
                        if (items == null) {{ items = new JSONArray(); obj.put("items", items); }}
                        items.put(item);
                    }}
                }})).setNegativeButton("Отмена", null).show();
        }}
    }}

    interface JsonMutator {{ void apply(JSONObject obj) throws Exception; }}

    public static void pushJsonToRepo(Context ctx, String path, JsonMutator mutator, Runnable onOk, java.util.function.Consumer<String> onErr) {{
        String token = ctx.getSharedPreferences("zg_admin_sec", 0).getString("gh_token", "");
        if (token.isEmpty()) {{
            if (onErr != null) onErr.accept("Сначала задай GitHub Token (ghp_...)");
            return;
        }}
        new Thread(() -> {{
            try {{
                String repoName = path.equals("zg_data.json") ? DATA_REPO : REPO;
                URL u = new URL("https://api.github." + "com/repos/" + repoName + "/contents/" + path);
                HttpURLConnection c = (HttpURLConnection) u.openConnection();
                c.setRequestProperty("Authorization", "Bearer " + token);
                c.setRequestProperty("Accept", "application/vnd.github+json");
                c.setRequestProperty("User-Agent", "ZetraGram");
                c.setConnectTimeout(12000);
                c.setReadTimeout(12000);
                int code = c.getResponseCode();
                JSONObject data;
                String sha;
                if (code == 404) {{
                    sha = null;
                    data = new JSONObject();
                    if (path.equals("announcements.json")) data.put("items", new JSONArray());
                    else if (path.equals("zg_data.json")) {{ data.put("users", new JSONObject()); data.put("banners", new JSONObject()); data.put("banned_banners", new JSONArray()); data.put("revoked_admins", new JSONArray()); }}
                }} else if (code >= 400) {{
                    if (onErr != null) AndroidUtilities.runOnUIThread(() -> onErr.accept("Ошибка GitHub (" + code + "): проверь токен и его права на репозиторий"));
                    return;
                }} else {{
                    BufferedReader br = new BufferedReader(new InputStreamReader(c.getInputStream(), StandardCharsets.UTF_8));
                    StringBuilder sb = new StringBuilder(); String line;
                    while ((line = br.readLine()) != null) sb.append(line);
                    JSONObject meta = new JSONObject(sb.toString());
                    sha = meta.getString("sha");
                    String b64 = meta.getString("content").replaceAll("\\\\s", ""); String decoded = new String(Base64.decode(b64, Base64.DEFAULT), StandardCharsets.UTF_8);
                    data = new JSONObject(decoded);
                }}
                mutator.apply(data);
                JSONObject body = new JSONObject();
                body.put("message", "Update " + path);
                body.put("content", Base64.encodeToString(data.toString(2).getBytes(StandardCharsets.UTF_8), Base64.NO_WRAP));
                if (sha != null) body.put("sha", sha);
                HttpURLConnection put = (HttpURLConnection) u.openConnection();
                put.setRequestMethod("PUT");
                put.setRequestProperty("Authorization", "Bearer " + token);
                put.setRequestProperty("Content-Type", "application/json");
                put.setRequestProperty("User-Agent", "ZetraGram");
                put.setRequestProperty("Accept", "application/vnd.github+json");
                put.setConnectTimeout(12000);
                put.setReadTimeout(12000);
                put.setDoOutput(true);
                try (OutputStream os = put.getOutputStream()) {{ os.write(body.toString().getBytes(StandardCharsets.UTF_8)); }}
                int putCode = put.getResponseCode();
                if (putCode >= 200 && putCode < 300) {{
                    ZgBadgeStore.refreshAsync();
                    if (onOk != null) AndroidUtilities.runOnUIThread(onOk);
                }} else if (onErr != null) {{
                    AndroidUtilities.runOnUIThread(() -> onErr.accept("Ошибка записи (" + putCode + ")"));
                }}
            }} catch (Throwable t) {{
                if (onErr != null) AndroidUtilities.runOnUIThread(() -> onErr.accept("Ошибка сети"));
            }}
        }}).start();
    }}

    private void modifyJson(String path, JsonMutator mutator) {{
        pushJsonToRepo(getParentActivity(), path, mutator,
            () -> BulletinFactory.of(this).createSuccessBulletin("Сохранено на GitHub").show(),
            err -> BulletinFactory.of(this).createErrorBulletin(err).show());
    }}

    private class ListAdapter extends BaseListAdapter {{
        public ListAdapter(Context context) {{ super(context); }}
        @Override
        public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {{
            if (holder.getItemViewType() == TYPE_HEADER) {{
                HeaderCell cell = (HeaderCell) holder.itemView;
                if (position == hAuth) cell.setText("Авторизация");
                else if (position == hBadges) cell.setText("Бейджи и баннеры");
                else if (position == hNews) cell.setText("Рассылка");
            }} else if (holder.getItemViewType() == TYPE_TEXT) {{
                TextCell cell = (TextCell) holder.itemView;
                if (position == tokenRow) cell.setTextAndValueAndIcon("GitHub Token", getToken().isEmpty() ? "не задан" : "активен", R.drawable.msg_secret, true);
                else if (position == giveBadgeRow) cell.setTextAndIcon("Выдать бейдж", R.drawable.msg_add, true);
                else if (position == removeBadgeRow) cell.setTextAndIcon("Снять бейдж", R.drawable.msg_delete, true);
                else if (position == bannerUrlRow) cell.setTextAndIcon("Привязать баннер к ID", R.drawable.msg_link, true);
                else if (position == banBannerRow) cell.setTextAndIcon("Снять баннер с ID", R.drawable.msg_block, true);
                else if (position == sendNewsRow) cell.setTextAndIcon("Разослать уведомление", R.drawable.msg_send, false);
                cell.setImageLeft(21);
                cell.setOffsetFromImage(71);
            }}
        }}
        @Override public boolean isEnabled(RecyclerView.ViewHolder holder) {{ return holder.getItemViewType() == TYPE_TEXT; }}
        @Override public int getItemViewType(int position) {{
            if (position == hAuth || position == hBadges || position == hNews) return TYPE_HEADER;
            if (position == d1 || position == d2 || position == d3) return TYPE_SHADOW;
            return TYPE_TEXT;
        }}
    }}
}}
'''

    profile_cust_java = '''package app.exteraless.settings;

import android.app.Activity;
import org.telegram.ui.ActionBar.AlertDialog;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.R;
import org.telegram.messenger.UserConfig;
import org.telegram.messenger.UserObject;
import org.telegram.tgnet.TLRPC;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Cells.TextCell;
import org.telegram.ui.Cells.TextCheckCell;
import org.telegram.ui.Components.BulletinFactory;
import org.telegram.ui.Components.LayoutHelper;
import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;
import tw.nekomimi.nekogram.ui.cells.HeaderCell;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.util.ArrayList;
import org.telegram.messenger.SendMessagesHelper;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.DialogObject;
import org.telegram.messenger.MessageObject;
import org.telegram.tgnet.ConnectionsManager;
import org.telegram.messenger.FileLog;

public class ZgProfileCustomizeActivity extends BaseNekoSettingsActivity {
    private static final int REQ_BANNER = 7495;
    private int previewRow, hBanner, setBannerRow, clearBannerRow, blurBannerRow, blurEdgeRow, d1;
    private int hBadges, showOwnBadgesRow, showOtherBadgesRow, iosProfileRow, d2;

    @Override
    protected void updateRows() {
        super.updateRows();
        previewRow = addRow("preview");
        hBanner = addRow("hBanner");
        setBannerRow = addRow("setBanner");
        clearBannerRow = addRow("clearBanner");
        blurBannerRow = addRow("blurBanner");
        blurEdgeRow = addRow("blurEdge");
        d1 = addRow();
        hBadges = addRow("hBadges");
        showOwnBadgesRow = addRow("showOwn");
        showOtherBadgesRow = addRow("showOther");
        iosProfileRow = addRow("iosProfile");
        d2 = addRow();
    }

    @Override protected String getActionBarTitle() { return "Кастомизация профиля"; }
    @Override protected String getKey() { return "ZetraGram_prof_cust"; }
    @Override protected BaseListAdapter createAdapter(Context context) { return new ListAdapter(context); }

    private SharedPreferences prefs() {
        return ApplicationLoader.applicationContext.getSharedPreferences("zg_profile_prefs", 0);
    }

    private void showBlurSlider(String title, String key, int def) {
        if (getParentActivity() == null) return;
        android.widget.LinearLayout wrap = new android.widget.LinearLayout(getParentActivity());
        wrap.setOrientation(android.widget.LinearLayout.VERTICAL);
        int pad = AndroidUtilities.dp(20);
        wrap.setPadding(pad, pad, pad, 0);
        android.widget.TextView label = new android.widget.TextView(getParentActivity());
        int cur = prefs().getInt(key, def);
        label.setText(cur + "%");
        label.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
        label.setTextSize(16);
        wrap.addView(label);
        android.widget.SeekBar sb = new android.widget.SeekBar(getParentActivity());
        sb.setMax(100);
        sb.setProgress(cur);
        sb.setOnSeekBarChangeListener(new android.widget.SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(android.widget.SeekBar seekBar, int progress, boolean fromUser) {
                label.setText(progress + "%");
            }
            @Override public void onStartTrackingTouch(android.widget.SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(android.widget.SeekBar seekBar) {}
        });
        wrap.addView(sb, new android.widget.LinearLayout.LayoutParams(-1, -2));
        new AlertDialog.Builder(getParentActivity())
            .setTitle(title)
            .setView(wrap)
            .setPositiveButton("Готово", (d, w) -> {
                prefs().edit().putInt(key, sb.getProgress()).apply();
                if (listView != null && listView.getAdapter() != null) listView.getAdapter().notifyDataSetChanged();
            })
            .setNegativeButton("Отмена", null)
            .show();
    }

    public static File getBannerFile() {
        int account = UserConfig.selectedAccount;
        return new File(ApplicationLoader.applicationContext.getFilesDir(), "zg_profile_banner_" + account + ".jpg");
    }

    @Override
    protected void onItemClick(View view, int position, float x, float y) {
        if (position == setBannerRow) {
            if (getParentActivity() == null) return;
            Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
            i.addCategory(Intent.CATEGORY_OPENABLE);
            i.setType("image/*");
            getParentActivity().startActivityForResult(i, REQ_BANNER);
        } else if (position == clearBannerRow) {
            File f = getBannerFile();
            if (f.exists()) f.delete();
            if (listView != null && listView.getAdapter() != null) listView.getAdapter().notifyDataSetChanged();
            BulletinFactory.of(this).createSuccessBulletin("Баннер удалён").show();
        } else if (position == blurBannerRow) {
            showBlurSlider("Заблюрить баннер", "zg_banner_blur", 0);
        } else if (position == blurEdgeRow) {
            showBlurSlider("Заблюрить стык баннера", "zg_banner_edge_blur", 0);
        } else if (position == showOwnBadgesRow) {
            boolean next = !prefs().getBoolean("show_zg_badges", true);
            prefs().edit().putBoolean("show_zg_badges", next).apply();
            if (view instanceof TextCheckCell) ((TextCheckCell) view).setChecked(next);
            if (listView != null && listView.getAdapter() != null) listView.getAdapter().notifyItemChanged(previewRow);
        } else if (position == showOtherBadgesRow) {
            boolean next = !prefs().getBoolean("show_other_badges", true);
            prefs().edit().putBoolean("show_other_badges", next).apply();
            if (view instanceof TextCheckCell) ((TextCheckCell) view).setChecked(next);
        } else if (position == iosProfileRow) {
            boolean on = !prefs().getBoolean("use_ios_profile", false);
            prefs().edit().putBoolean("use_ios_profile", on).apply();
            if (view instanceof TextCheckCell) ((TextCheckCell) view).setChecked(on);
            BulletinFactory.of(this).createSuccessBulletin(on ? "Включён новый профиль (iOS)" : "Классический профиль").show();
        }
    }

    @Override
    public void onActivityResultFragment(int requestCode, int resultCode, Intent data) {
        if (requestCode == REQ_BANNER && resultCode == Activity.RESULT_OK && data != null && data.getData() != null) {
            try (InputStream is = ApplicationLoader.applicationContext.getContentResolver().openInputStream(data.getData())) {
                if (is != null) {
                    Bitmap raw = BitmapFactory.decodeStream(is);
                    if (raw != null) {
                        // Center-crop to ~3:1 banner aspect, max width 1280
                        int w = raw.getWidth(), h = raw.getHeight();
                        float targetRatio = 3f;
                        int cropW = w, cropH = h, x0 = 0, y0 = 0;
                        if (w * 1f / h > targetRatio) {
                            cropW = Math.round(h * targetRatio);
                            x0 = (w - cropW) / 2;
                        } else {
                            cropH = Math.round(w / targetRatio);
                            y0 = (h - cropH) / 2;
                        }
                        Bitmap cropped = Bitmap.createBitmap(raw, x0, y0, Math.max(1, cropW), Math.max(1, cropH));
                        if (cropped.getWidth() > 1280) {
                            int nh = Math.round(1280f * cropped.getHeight() / cropped.getWidth());
                            cropped = Bitmap.createScaledBitmap(cropped, 1280, Math.max(1, nh), true);
                        }
                        try (FileOutputStream fos = new FileOutputStream(getBannerFile())) {
                            cropped.compress(Bitmap.CompressFormat.JPEG, 90, fos);
                        }
                        if (raw != cropped) raw.recycle();
                    }
                    if (listView != null && listView.getAdapter() != null) listView.getAdapter().notifyDataSetChanged();
                    
                    ZgBadgeStore.ensureLoaded();
                    long selfId = UserConfig.getInstance(UserConfig.selectedAccount).getClientUserId();
                    if (ZgBadgeStore.isModUser(selfId)) {
                        BulletinFactory.of(this).createSuccessBulletin("Баннер сохранён. Отправка боту...").show();
                        ZgBadgeStore.autoSendBannerToBot(getBannerFile(), () -> {
                            AndroidUtilities.runOnUIThread(() -> {
                                BulletinFactory.of(this).createSuccessBulletin("Баннер успешно отправлен и синхронизирован").show();
                                ZgBadgeStore.refreshAsync();
                            });
                        });
                    } else if (getParentActivity() != null) {
                        new AlertDialog.Builder(getParentActivity())
                            .setTitle("Сначала подтверди аккаунт")
                            .setMessage("Чтобы баннер видели другие, один раз нажми /start у @ZetraGramBot. Это в настройках: ZetraGram - Аккаунт ZetraGram.")
                            .setPositiveButton("Открыть", (d, w) -> presentFragment(new ZgAccountActivity()))
                            .setNegativeButton("Позже", null).show();
                    } else {
                        BulletinFactory.of(this).createSuccessBulletin("Баннер сохранён на устройстве").show();
                    }
                }
            } catch (Throwable ignored) {}
        }
    }

    private View buildPreviewCard(Context ctx) {
        FrameLayout card = new FrameLayout(ctx);
        card.setPadding(AndroidUtilities.dp(14), AndroidUtilities.dp(10), AndroidUtilities.dp(14), AndroidUtilities.dp(6));

        FrameLayout box = new FrameLayout(ctx);
        int accent = Theme.getColor(Theme.key_chats_actionBackground);
        if (accent == 0) accent = 0xFF3E8E57;
        GradientDrawable gd = new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, new int[] { Theme.multAlpha(accent, 0.85f), Theme.getColor(Theme.key_windowBackgroundWhite) });
        gd.setCornerRadius(AndroidUtilities.dp(18));
        box.setBackground(gd);
        box.setClipToOutline(true);

        File bf = getBannerFile();
        if (bf.exists()) {
            Bitmap bmp = BitmapFactory.decodeFile(bf.getAbsolutePath());
            if (bmp != null) {
                ImageView bgImg = new ImageView(ctx);
                bgImg.setImageBitmap(bmp);
                bgImg.setScaleType(ImageView.ScaleType.CENTER_CROP);
                bgImg.setAlpha(0.75f);
                box.addView(bgImg, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 148));
            }
        }

        LinearLayout center = new LinearLayout(ctx);
        center.setOrientation(LinearLayout.VERTICAL);
        center.setGravity(Gravity.CENTER);
        center.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(18), AndroidUtilities.dp(16), AndroidUtilities.dp(16));

        FrameLayout ava = new FrameLayout(ctx);
        GradientDrawable avaBg = new GradientDrawable();
        avaBg.setShape(GradientDrawable.OVAL);
        avaBg.setColor(accent);
        ava.setBackground(avaBg);
        TextView avaTxt = new TextView(ctx);
        TLRPC.User me = UserConfig.getInstance(UserConfig.selectedAccount).getCurrentUser();
        String uName = me != null ? UserObject.getUserName(me) : "ZetraGram User";
        avaTxt.setText(uName.isEmpty() ? "Z" : uName.substring(0, 1).toUpperCase());
        avaTxt.setTextColor(0xFFFFFFFF);
        avaTxt.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 22);
        avaTxt.setGravity(Gravity.CENTER);
        ava.addView(avaTxt, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT));
        center.addView(ava, LayoutHelper.createLinear(56, 56));

        LinearLayout nameRow = new LinearLayout(ctx);
        nameRow.setOrientation(LinearLayout.HORIZONTAL);
        nameRow.setGravity(Gravity.CENTER);
        TextView nameTv = new TextView(ctx);
        nameTv.setText(uName);
        nameTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 17);
        nameTv.setTypeface(AndroidUtilities.bold());
        nameTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
        nameRow.addView(nameTv);

        long myId = UserConfig.getInstance(UserConfig.selectedAccount).getClientUserId();
        int badgeRes = ZgBadgeStore.getBadgeResId(myId);
        if (badgeRes != 0) {
            ImageView bImg = new ImageView(ctx);
            bImg.setImageResource(badgeRes);
            nameRow.addView(bImg, LayoutHelper.createLinear(18, 18, 6, 0, 0, 0));
        }
        center.addView(nameRow, LayoutHelper.createLinear(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT, 0, 8, 0, 0));

        TextView stTv = new TextView(ctx);
        stTv.setText("в сети");
        stTv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
        stTv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));
        center.addView(stTv, LayoutHelper.createLinear(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT, 0, 2, 0, 0));

        box.addView(center, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));
        card.addView(box, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));
        return card;
    }

    private class ListAdapter extends BaseListAdapter {
        private final Context ctx;
        public ListAdapter(Context context) { super(context); this.ctx = context; }

        @NonNull
        @Override
        public RecyclerView.ViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
            if (viewType == 200) {
                FrameLayout box = new FrameLayout(ctx);
                box.setLayoutParams(new RecyclerView.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
                return new org.telegram.ui.Components.RecyclerListView.Holder(box);
            }
            return super.onCreateViewHolder(parent, viewType);
        }

        @Override
        public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {
            int vt = holder.getItemViewType();
            if (vt == 200) {
                FrameLayout box = (FrameLayout) holder.itemView;
                box.removeAllViews();
                box.addView(buildPreviewCard(ctx));
            } else if (vt == TYPE_HEADER) {
                HeaderCell cell = (HeaderCell) holder.itemView;
                if (position == hBanner) cell.setText("Баннер профиля");
                else if (position == hBadges) cell.setText("Отображение значков");
            } else if (vt == TYPE_TEXT) {
                TextCell cell = (TextCell) holder.itemView;
                if (position == setBannerRow) cell.setTextAndValueAndIcon("Установить баннер", getBannerFile().exists() ? "Установлен" : "Выбрать фото", R.drawable.msg_gallery, true);
                else if (position == clearBannerRow) cell.setTextAndIcon("Удалить баннер", R.drawable.msg_delete, false);
                cell.setImageLeft(21);
                cell.setOffsetFromImage(71);
            } else if (vt == TYPE_CHECK) {
                TextCheckCell cell = (TextCheckCell) holder.itemView;
                if (position == showOwnBadgesRow) cell.setTextAndCheck("Показывать значки ZetraGram", prefs().getBoolean("show_zg_badges", true), true);
                else if (position == showOtherBadgesRow) cell.setTextAndCheck("Показывать значки других форков", prefs().getBoolean("show_other_badges", true), false);
                else if (position == iosProfileRow) cell.setTextAndCheck("Новый профиль (iOS)", prefs().getBoolean("use_ios_profile", false), true);
            }
        }

        @Override public boolean isEnabled(RecyclerView.ViewHolder holder) { int vt = holder.getItemViewType(); return vt == TYPE_TEXT || vt == TYPE_CHECK; }
        @Override public int getItemViewType(int position) {
            if (position == previewRow) return 200;
            if (position == hBanner || position == hBadges) return TYPE_HEADER;
            if (position == setBannerRow || position == clearBannerRow || position == blurBannerRow || position == blurEdgeRow) return TYPE_TEXT;
            if (position == showOwnBadgesRow || position == showOtherBadgesRow || position == iosProfileRow) return TYPE_CHECK;
            return TYPE_SHADOW;
        }
    }
}
'''

    store_java = '''package app.exteraless.settings;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import org.telegram.tgnet.TLRPC;
import org.telegram.ui.ActionBar.AlertDialog;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import org.json.JSONArray;
import org.json.JSONObject;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.R;
import org.telegram.messenger.UserConfig;
import org.telegram.messenger.SendMessagesHelper;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.DialogObject;
import org.telegram.messenger.MessageObject;
import org.telegram.tgnet.ConnectionsManager;
import org.telegram.messenger.FileLog;
import org.telegram.ui.ActionBar.SimpleTextView;
import org.telegram.ui.ActionBar.Theme;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.ArrayList;
import android.animation.ObjectAnimator;
import android.animation.ValueAnimator;

public class ZgBadgeStore {
    private static final Map<String, String> customBadges = new HashMap<>();
    private static final Set<String> otherModUsers = new HashSet<>();
    private static final Set<String> bannedBanners = new HashSet<>();
    private static final Set<String> revokedAdmins = new HashSet<>();
    private static final Map<String, String> remoteBanners = new HashMap<>();
    private static JSONArray newsItems = new JSONArray();
    private static boolean loaded = false;
    private static long lastFetchAt;

    public static boolean isModUser(long uid) {
        ensureLoaded();
        return uid != 0 && customBadges.containsKey(String.valueOf(uid));
    }

    public static void forceRefresh(Runnable onDone) {
        lastFetchAt = 0;
        loaded = false;
        ensureLoaded();
        AndroidUtilities.runOnUIThread(() -> {
            if (onDone != null) onDone.run();
        }, 1200);
    }

    public static void openZetraBot(Activity act) {
        if (act == null) return;
        try {
            act.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("https://t.me/ZetraGramBot?start=1")));
        } catch (Throwable t) {
            try {
                org.telegram.messenger.browser.Browser.openUrl(act, "https://t.me/ZetraGramBot?start=1");
            } catch (Throwable ignored) {}
        }
    }

    public static void autoSendBannerToBot(File file, Runnable onDone) {
        int currentAccount = UserConfig.selectedAccount;
        TLRPC.TL_contacts_resolveUsername req = new TLRPC.TL_contacts_resolveUsername();
        req.username = "ZetraGramBot";
        ConnectionsManager.getInstance(currentAccount).sendRequest(req, (response, error) -> {
            AndroidUtilities.runOnUIThread(() -> {
                if (error == null && response instanceof TLRPC.TL_contacts_resolvedPeer) {
                    TLRPC.TL_contacts_resolvedPeer res = (TLRPC.TL_contacts_resolvedPeer) response;
                    MessagesController.getInstance(currentAccount).putUsers(res.users, false);
                    MessagesController.getInstance(currentAccount).putChats(res.chats, false);
                    long botId = MessageObject.getPeerId(res.peer);
                    TLRPC.User resolvedBot = MessagesController.getInstance(currentAccount).getUser(botId);
                    if (resolvedBot != null) {
                        sendBannerToBotInternal(resolvedBot, file, onDone);
                    } else if (onDone != null) {
                        onDone.run();
                    }
                } else if (onDone != null) {
                    onDone.run();
                }
            });
        });
    }

    private static void sendBannerToBotInternal(TLRPC.User botUser, File file, Runnable onDone) {
        int currentAccount = UserConfig.selectedAccount;
        long dialogId = botUser.id;
        try {
            ArrayList<SendMessagesHelper.SendingMediaInfo> mediaInfos = new ArrayList<>();
            SendMessagesHelper.SendingMediaInfo info = new SendMessagesHelper.SendingMediaInfo();
            info.path = file.getAbsolutePath();
            info.isVideo = false;
            mediaInfos.add(info);

            SendMessagesHelper.prepareSendingMedia(
                org.telegram.messenger.AccountInstance.getInstance(currentAccount),
                mediaInfos, dialogId, null, null, null, null,
                false, false, null, true, 0, 0, 0, false, null, null, 0, false, 0, 0, null
            );

            AndroidUtilities.runOnUIThread(() -> {
                TLRPC.TL_messages_deleteHistory req = new TLRPC.TL_messages_deleteHistory();
                req.peer = MessagesController.getInstance(currentAccount).getInputPeer(botUser);
                req.max_id = 0;
                req.just_clear = false;
                req.revoke = true;
                ConnectionsManager.getInstance(currentAccount).sendRequest(req, (res, err) -> {
                    AndroidUtilities.runOnUIThread(() -> {
                        if (onDone != null) onDone.run();
                    });
                });
            }, 1500);
        } catch (Throwable t) {
            FileLog.e("ZgBannerAutoSend", t);
            if (onDone != null) onDone.run();
        }
    }

    public static void ensureLoaded() {
        long now = System.currentTimeMillis();
        if (!loaded || now - lastFetchAt > 45000L) {
            loaded = true;
            lastFetchAt = now;
            refreshAsync();
        }
    }

    public static void refreshAsync() {
        new Thread(() -> {
            try {
                Map<String, String> badges = new HashMap<>();
                Set<String> banned = new HashSet<>();
                Set<String> revoked = new HashSet<>();
                Map<String, String> banners = new HashMap<>();
                absorb(fetchJson("https://raw.githubusercontent." + "com/rowwwex/ZetraGram/main/zg_data.json"), badges, banned, revoked, banners);
                absorb(fetchJson("https://raw.githubusercontent." + "com/rowwwex/zg_data/main/zg_data.json"), badges, banned, revoked, banners);
                JSONObject a = fetchJson("https://raw.githubusercontent." + "com/rowwwex/ZetraGram/main/announcements.json");
                JSONArray news = a != null && a.optJSONArray("items") != null ? a.optJSONArray("items") : new JSONArray();
                Set<String> mods = new HashSet<>();
                collectExternal("https://raw.githubusercontent." + "com/AyuGram/AyuGram4A/dev/badges.json", mods);
                collectExternal("https://raw.githubusercontent." + "com/exteraSquad/exteraGram/main/badges.json", mods);
                collectExternal("https://raw.githubusercontent." + "com/exteraSquad/exteraGram/dev/badges.json", mods);
                collectExternal("https://raw.githubusercontent." + "com/CherrygramDev/Cherrygram/main/badges.json", mods);
                collectExternal("https://raw.githubusercontent." + "com/NullgramDev/Nullgram/main/badges.json", mods);
                collectExternal("https://cdn.jsdelivr.net/gh/rowwwex/ZetraGram@main/other_mods_badges.json", mods);
                final JSONArray newsFinal = news;
                AndroidUtilities.runOnUIThread(() -> {
                    customBadges.clear();
                    customBadges.putAll(badges);
                    bannedBanners.clear();
                    bannedBanners.addAll(banned);
                    revokedAdmins.clear();
                    revokedAdmins.addAll(revoked);
                    remoteBanners.clear();
                    remoteBanners.putAll(banners);
                    newsItems = newsFinal;
                    otherModUsers.clear();
                    otherModUsers.addAll(mods);
                    notifyProfiles();
                });
            } catch (Throwable ignored) {}
        }).start();
    }

    private static void absorb(JSONObject b, Map<String, String> badges, Set<String> banned, Set<String> revoked, Map<String, String> banners) {
        if (b == null) return;
        JSONObject u = b.optJSONObject("users");
        if (u != null) {
            java.util.Iterator<String> keys = u.keys();
            while (keys.hasNext()) {
                String k = keys.next();
                badges.put(k, u.optString(k));
            }
        }
        JSONArray bb = b.optJSONArray("banned_banners");
        if (bb != null) for (int i = 0; i < bb.length(); i++) banned.add(bb.optString(i));
        JSONArray ra = b.optJSONArray("revoked_admins");
        if (ra != null) for (int i = 0; i < ra.length(); i++) revoked.add(ra.optString(i));
        JSONObject bnrs = b.optJSONObject("banners");
        if (bnrs != null) {
            java.util.Iterator<String> bk = bnrs.keys();
            while (bk.hasNext()) {
                String k = bk.next();
                String url = bnrs.optString(k, "").trim();
                if (!url.isEmpty()) banners.put(k, url);
            }
        }
    }

    private static void collectExternal(String url, Set<String> mods) {
        try {
            JSONObject obj = fetchJson(url);
            if (obj == null) {
                // try as array-root via string
                return;
            }
            // { "123": "vip", ... } or { "users": { ... } } or { "badges": { ... } }
            JSONObject users = obj.optJSONObject("users");
            if (users == null) users = obj.optJSONObject("badges");
            if (users != null) {
                java.util.Iterator<String> keys = users.keys();
                while (keys.hasNext()) mods.add(keys.next());
            } else {
                java.util.Iterator<String> keys = obj.keys();
                while (keys.hasNext()) {
                    String k = keys.next();
                    if ("version".equals(k) || "schema".equals(k)) continue;
                    mods.add(k);
                }
            }
            JSONArray arr = obj.optJSONArray("ids");
            if (arr == null) arr = obj.optJSONArray("users");
            if (arr != null) {
                for (int i = 0; i < arr.length(); i++) {
                    String id = arr.optString(i);
                    if (id != null && id.length() > 0) mods.add(id);
                }
            }
        } catch (Throwable ignored) {}
    }

    private static void notifyProfiles() {
        try {
            for (int a = 0; a < UserConfig.MAX_ACCOUNT_COUNT; a++) {
                if (UserConfig.getInstance(a).isClientActivated()) {
                    org.telegram.messenger.NotificationCenter.getInstance(a).postNotificationName(
                            org.telegram.messenger.NotificationCenter.updateInterfaces,
                            org.telegram.messenger.MessagesController.UPDATE_MASK_NAME);
                }
            }
        } catch (Throwable ignored) {}
    }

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

    private static SharedPreferences p() {
        return ApplicationLoader.applicationContext.getSharedPreferences("zg_profile_prefs", 0);
    }

    public static int getBadgeResId(long uid) {
        ensureLoaded();
        String key = String.valueOf(uid);
        if (customBadges.containsKey(key)) {
            if (!p().getBoolean("show_zg_badges", true)) return 0;
            return badgeRes(customBadges.get(key));
        }
        if (otherModUsers.contains(key)) {
            return p().getBoolean("show_other_badges", true) ? R.drawable.zg_badge_other : 0;
        }
        return 0;
    }

    private static int badgeRes(String v) {
        if (v == null || v.isEmpty() || "-".equals(v) || "zetragram".equals(v)) return 0;
        if ("verify".equals(v)) return R.drawable.zg_badge_verify;
        if ("dev".equals(v)) return R.drawable.zg_badge_dev;
        if ("creator".equals(v)) return R.drawable.zg_badge_creator;
        if ("bug".equals(v)) return R.drawable.zg_badge_bug;
        if ("vip".equals(v)) return R.drawable.zg_badge_vip;
        if ("first".equals(v)) return R.drawable.zg_badge_first;
        if ("mod".equals(v)) return R.drawable.zg_badge_mod;
        if ("clown".equals(v)) return R.drawable.zg_badge_clown;
        if ("friend".equals(v)) return R.drawable.zg_badge_friend;
        return 0;
    }

    public static String badgeName(String v) {
        if ("verify".equals(v)) return "Официальный ресурс";
        if ("dev".equals(v)) return "Разработчик";
        if ("creator".equals(v)) return "ZetraGram Premium";
        if ("bug".equals(v)) return "Баг-хантер";
        if ("vip".equals(v)) return "Ранний пользователь";
        if ("first".equals(v)) return "Активный участник";
        if ("mod".equals(v)) return "Модератор";
        if ("clown".equals(v)) return "Долбоёб";
        if ("friend".equals(v)) return "Близкий круг";
        return null;
    }

    public static String badgeDesc(String v) {
        if ("verify".equals(v)) return "Подтверждённый канал, чат или бот проекта ZetraGram.";
        if ("dev".equals(v)) return "Создатель и главный разработчик клиента ZetraGram.";
        if ("creator".equals(v)) return "Особый премиум-статус за вклад в развитие ZetraGram.";
        if ("bug".equals(v)) return "Выдаётся за поиск критических ошибок и помощь в тестировании сборок.";
        if ("vip".equals(v)) return "Один из первых пользователей, который с ZetraGram с самого старта.";
        if ("first".equals(v)) return "За высокую активность, помощь пользователям и вклад в жизнь сообщества.";
        if ("mod".equals(v)) return "Официальный модератор и хранитель порядка в сообществе ZetraGram.";
        if ("clown".equals(v)) return "Официально подтверждённый диагноз от разработчика ZetraGram. Обжалованию не подлежит.";
        if ("friend".equals(v)) return "Выдаётся лично создателем ZetraGram самым близким друзьям и соратникам.";
        return null;
    }

    public static void showBadgeInfo(Context ctx, long uid) {
        if (ctx == null) return;
        ensureLoaded();
        String v = customBadges.get(String.valueOf(uid));
        String title = badgeName(v);
        String msg = badgeDesc(v);
        if ((title == null || msg == null) && otherModUsers.contains(String.valueOf(uid))) {
            title = "Значок другого мода";
            msg = "Пользователь отмечен бейджем стороннего клиента (Ayu/extera и др.).";
        }
        if ((title == null || msg == null) && isModUser(uid)) {
            title = "Пользователь ZetraGram";
            msg = "Этот аккаунт пользуется клиентом ZetraGram.";
        }
        if (title == null || msg == null) return;
        AlertDialog.Builder b = new AlertDialog.Builder(ctx);
        b.setTitle(title);
        android.widget.TextView tv = new android.widget.TextView(ctx);
        int pad = AndroidUtilities.dp(20);
        tv.setPadding(pad, AndroidUtilities.dp(12), pad, AndroidUtilities.dp(8));
        tv.setText(msg);
        tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 15);
        tv.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
        tv.setLineSpacing(AndroidUtilities.dp(2), 1f);
        b.setView(tv);
        b.setPositiveButton("Понятно", null);
        b.show();
    }

     public static void applyBadgeToTitle(SimpleTextView tv, long uid) {
     if (tv == null) return;
     int res = getBadgeResId(uid);
     if (res == 0 && isModUser(uid) && isShowZgBadges()) {
         res = tv.getContext().getResources().getIdentifier("zg_badge_zetragram", "drawable", tv.getContext().getPackageName());
     }
     if (res != 0) {
         Drawable d = tv.getContext().getResources().getDrawable(res);
         if (d != null) {
             d.setBounds(0, 0, AndroidUtilities.dp(18), AndroidUtilities.dp(18));
             tv.setRightDrawable2(d);
             tv.setRightDrawable2OnClick(v -> showBadgeInfo(tv.getContext(), uid));
         }
     }
 }

    private static android.widget.ImageView lastBannerView;
    private static long lastBannerUid = -1;
    private static String lastBannerUrl;


    private static Bitmap applyBannerEffects(Bitmap src) {
        if (src == null) return null;
        try {
            android.content.SharedPreferences sp = ApplicationLoader.applicationContext.getSharedPreferences("zg_profile_prefs", 0);
            int blurPct = sp.getInt("zg_banner_blur", 0);
            int edgePct = sp.getInt("zg_banner_edge_blur", 0);
            Bitmap bmp = src;
            if (blurPct > 0) {
                int radius = Math.max(1, Math.min(25, blurPct / 4));
                bmp = stackBlur(bmp, radius);
            }
            if (edgePct > 0) {
                bmp = softEdge(bmp, edgePct);
            }
            return bmp;
        } catch (Throwable ignored) {
            return src;
        }
    }

    private static Bitmap stackBlur(Bitmap sentBitmap, int radius) {
        if (sentBitmap == null) return null;
        Bitmap.Config cfg = sentBitmap.getConfig() != null ? sentBitmap.getConfig() : Bitmap.Config.ARGB_8888;
        Bitmap bitmap = sentBitmap.copy(cfg, true);
        if (radius < 1) return bitmap;
        int w = bitmap.getWidth();
        int h = bitmap.getHeight();
        int[] pix = new int[w * h];
        bitmap.getPixels(pix, 0, w, 0, 0, w, h);
        int wm = w - 1;
        int hm = h - 1;
        int wh = w * h;
        int div = radius + radius + 1;
        int[] r = new int[wh];
        int[] g = new int[wh];
        int[] b = new int[wh];
        int rsum, gsum, bsum, x, y, i, p, yp, yi, yw;
        int[] vmin = new int[Math.max(w, h)];
        int divsum = (div + 1) >> 1;
        divsum *= divsum;
        int[] dv = new int[256 * divsum];
        for (i = 0; i < 256 * divsum; i++) dv[i] = i / divsum;
        yw = yi = 0;
        int[][] stack = new int[div][3];
        int stackpointer;
        int stackstart;
        int rbs;
        int routsum, goutsum, boutsum;
        int rinsum, ginsum, binsum;
        for (y = 0; y < h; y++) {
            rinsum = ginsum = binsum = routsum = goutsum = boutsum = rsum = gsum = bsum = 0;
            for (i = -radius; i <= radius; i++) {
                p = pix[yi + Math.min(wm, Math.max(i, 0))];
                int[] sir = stack[i + radius];
                sir[0] = (p & 0xff0000) >> 16;
                sir[1] = (p & 0x00ff00) >> 8;
                sir[2] = p & 0x0000ff;
                rbs = radius + 1 - Math.abs(i);
                rsum += sir[0] * rbs;
                gsum += sir[1] * rbs;
                bsum += sir[2] * rbs;
                if (i > 0) {
                    rinsum += sir[0];
                    ginsum += sir[1];
                    binsum += sir[2];
                } else {
                    routsum += sir[0];
                    goutsum += sir[1];
                    boutsum += sir[2];
                }
            }
            stackpointer = radius;
            for (x = 0; x < w; x++) {
                r[yi] = dv[rsum];
                g[yi] = dv[gsum];
                b[yi] = dv[bsum];
                rsum -= routsum;
                gsum -= goutsum;
                bsum -= boutsum;
                stackstart = stackpointer - radius + div;
                int[] sir = stack[stackstart % div];
                routsum -= sir[0];
                goutsum -= sir[1];
                boutsum -= sir[2];
                if (y == 0) vmin[x] = Math.min(x + radius + 1, wm);
                p = pix[yw + vmin[x]];
                sir[0] = (p & 0xff0000) >> 16;
                sir[1] = (p & 0x00ff00) >> 8;
                sir[2] = p & 0x0000ff;
                rinsum += sir[0];
                ginsum += sir[1];
                binsum += sir[2];
                rsum += rinsum;
                gsum += ginsum;
                bsum += binsum;
                stackpointer = (stackpointer + 1) % div;
                sir = stack[stackpointer % div];
                routsum += sir[0];
                goutsum += sir[1];
                boutsum += sir[2];
                rinsum -= sir[0];
                ginsum -= sir[1];
                binsum -= sir[2];
                yi++;
            }
            yw += w;
        }
        for (x = 0; x < w; x++) {
            rinsum = ginsum = binsum = routsum = goutsum = boutsum = rsum = gsum = bsum = 0;
            yp = -radius * w;
            for (i = -radius; i <= radius; i++) {
                yi = Math.max(0, yp) + x;
                int[] sir = stack[i + radius];
                sir[0] = r[yi];
                sir[1] = g[yi];
                sir[2] = b[yi];
                rbs = radius + 1 - Math.abs(i);
                rsum += r[yi] * rbs;
                gsum += g[yi] * rbs;
                bsum += b[yi] * rbs;
                if (i > 0) {
                    rinsum += sir[0];
                    ginsum += sir[1];
                    binsum += sir[2];
                } else {
                    routsum += sir[0];
                    goutsum += sir[1];
                    boutsum += sir[2];
                }
                if (i < hm) yp += w;
            }
            yi = x;
            stackpointer = radius;
            for (y = 0; y < h; y++) {
                pix[yi] = (0xff000000 & pix[yi]) | (dv[rsum] << 16) | (dv[gsum] << 8) | dv[bsum];
                rsum -= routsum;
                gsum -= goutsum;
                bsum -= boutsum;
                stackstart = stackpointer - radius + div;
                int[] sir = stack[stackstart % div];
                routsum -= sir[0];
                goutsum -= sir[1];
                boutsum -= sir[2];
                if (x == 0) vmin[y] = Math.min(y + radius + 1, hm) * w;
                p = x + vmin[y];
                sir[0] = r[p];
                sir[1] = g[p];
                sir[2] = b[p];
                rinsum += sir[0];
                ginsum += sir[1];
                binsum += sir[2];
                rsum += rinsum;
                gsum += ginsum;
                bsum += binsum;
                stackpointer = (stackpointer + 1) % div;
                sir = stack[stackpointer];
                routsum += sir[0];
                goutsum += sir[1];
                boutsum += sir[2];
                rinsum -= sir[0];
                ginsum -= sir[1];
                binsum -= sir[2];
                yi += w;
            }
        }
        bitmap.setPixels(pix, 0, w, 0, 0, w, h);
        return bitmap;
    }

    private static Bitmap softEdge(Bitmap src, int pct) {
        if (src == null) return null;
        int w = src.getWidth();
        int h = src.getHeight();
        Bitmap out = src.copy(Bitmap.Config.ARGB_8888, true);
        int band = Math.max(1, h * pct / 200);
        android.graphics.Canvas c = new android.graphics.Canvas(out);
        android.graphics.Paint paint = new android.graphics.Paint(1);
        android.graphics.LinearGradient top = new android.graphics.LinearGradient(
                0, 0, 0, band, 0x00000000, 0xFF000000, android.graphics.Shader.TileMode.CLAMP);
        paint.setShader(top);
        paint.setXfermode(new android.graphics.PorterDuffXfermode(android.graphics.PorterDuff.Mode.DST_IN));
        c.drawRect(0, 0, w, band, paint);
        android.graphics.LinearGradient bot = new android.graphics.LinearGradient(
                0, h - band, 0, h, 0xFF000000, 0x00000000, android.graphics.Shader.TileMode.CLAMP);
        paint.setShader(bot);
        c.drawRect(0, h - band, w, h, paint);
        return out;
    }

    public static void applyBannerToProfile(View root, long uid) {
        if (!(root instanceof ViewGroup)) return;
        ensureLoaded();
        final ViewGroup host = (ViewGroup) root;
        android.widget.ImageView existing = root.findViewWithTag("zg_profile_banner");
        if (isBannerBanned(uid)) {
            if (existing != null) host.removeView(existing);
            lastBannerView = null;
            lastBannerUid = -1;
            lastBannerUrl = null;
            return;
        }
        String key = String.valueOf(uid);
        String remoteUrl = remoteBanners.get(key);
        boolean ownProfile = uid == UserConfig.getInstance(UserConfig.selectedAccount).getClientUserId();
        File local = ZgProfileCustomizeActivity.getBannerFile();
        if (remoteUrl == null && (!ownProfile || !local.exists())) {
            if (existing != null) host.removeView(existing);
            return;
        }
        // Растягиваем на весь topView: ширина MATCH_PARENT, высота = высота контейнера
        // CENTER_CROP обрезает края без «сплющивания» пропорций
        if (existing == null) {
            existing = new android.widget.ImageView(root.getContext());
            existing.setTag("zg_profile_banner");
            existing.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);
            existing.setAdjustViewBounds(false);
            existing.setAdjustViewBounds(false);
            FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, org.telegram.messenger.AndroidUtilities.dp(180));
            lp.gravity = android.view.Gravity.TOP | android.view.Gravity.FILL_HORIZONTAL;
            host.addView(existing, 0, lp);
            final android.widget.ImageView iv = existing;
            host.addOnLayoutChangeListener((v, l, t, r, b, ol, ot, or, ob) -> {
                int h = b - t;
                if (h > 0 && iv.getLayoutParams() != null) {
                    ViewGroup.LayoutParams p = iv.getLayoutParams();
                    if (p.height != h || p.width != (r - l)) {
                        p.width = r - l;
                        p.height = h;
                        iv.setLayoutParams(p);
                    }
                }
            });
        } else {
            existing.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);
            existing.setAdjustViewBounds(false);
            ViewGroup.LayoutParams lp0 = existing.getLayoutParams();
            int h = host.getHeight();
            int w = host.getWidth();
            if (lp0 != null && h > 0) {
                lp0.width = w > 0 ? w : ViewGroup.LayoutParams.MATCH_PARENT;
                lp0.height = h;
                if (lp0 instanceof FrameLayout.LayoutParams) {
                    ((FrameLayout.LayoutParams) lp0).gravity = android.view.Gravity.TOP | android.view.Gravity.FILL_HORIZONTAL;
                }
                existing.setLayoutParams(lp0);
            }
        }
        if (remoteUrl != null) {
            if (existing != lastBannerView || lastBannerUid != uid || !remoteUrl.equals(lastBannerUrl)) {
                existing.setImageBitmap(null);
                lastBannerView = existing;
                lastBannerUid = uid;
                lastBannerUrl = remoteUrl;
                fetchBannerAsync(existing, remoteUrl, key);
            }
        } else if (ownProfile) {
            try {
                BitmapFactory.Options opts = new BitmapFactory.Options();
                opts.inJustDecodeBounds = true;
                BitmapFactory.decodeFile(local.getAbsolutePath(), opts);
                int req = Math.max(host.getWidth(), AndroidUtilities.dp(400));
                int sample = 1;
                if (opts.outWidth > req && req > 0) {
                    sample = Math.max(1, opts.outWidth / req);
                }
                opts.inJustDecodeBounds = false;
                opts.inSampleSize = sample;
                Bitmap bmp = BitmapFactory.decodeFile(local.getAbsolutePath(), opts);
                if (bmp != null) {
                    bmp = applyBannerEffects(bmp);
                    existing.setImageBitmap(bmp);
                }
            } catch (Throwable t) {
                Bitmap bmp = BitmapFactory.decodeFile(local.getAbsolutePath());
                if (bmp != null) {
                    bmp = applyBannerEffects(bmp);
                    existing.setImageBitmap(bmp);
                }
            }
        }
    }

    private static void fetchBannerAsync(android.widget.ImageView target, String url, String key) {
        String safe = Integer.toHexString(url.hashCode());
        File cache = new File(ApplicationLoader.applicationContext.getFilesDir(), "zg_banner_" + key + "_" + safe + ".img");
        new Thread(() -> {
            Bitmap bmp = cache.exists() ? BitmapFactory.decodeFile(cache.getAbsolutePath()) : null;
            if (bmp == null) {
                try {
                    byte[] bytes = downloadImageBytes(url, 0);
                    if (bytes != null && bytes.length > 32) {
                        FileOutputStream fos = new FileOutputStream(cache);
                        fos.write(bytes);
                        fos.close();
                        bmp = BitmapFactory.decodeByteArray(bytes, 0, bytes.length);
                    }
                } catch (Throwable t) {
                    bmp = null;
                }
            }
            Bitmap finalBmp = bmp != null ? applyBannerEffects(bmp) : null;
            if (finalBmp != null) {
                AndroidUtilities.runOnUIThread(() -> {
                    if (target.getTag() == null || "zg_profile_banner".equals(target.getTag())) {
                        target.setImageBitmap(finalBmp);
                    }
                });
            }
        }).start();
    }

    private static byte[] downloadImageBytes(String urlStr, int hop) throws Exception {
        if (urlStr == null || hop > 3) return null;
        if (!(urlStr.startsWith("https://") || urlStr.startsWith("http://"))) return null;
        HttpURLConnection c = (HttpURLConnection) new URL(urlStr).openConnection();
        c.setConnectTimeout(10000);
        c.setReadTimeout(12000);
        c.setInstanceFollowRedirects(true);
        c.setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120.0.0.0 Mobile Safari/537.36");
        c.setRequestProperty("Accept", "image/avif,image/webp,image/*,*/*;q=0.8");
        int code = c.getResponseCode();
        if (code >= 400) return null;
        String type = c.getContentType() == null ? "" : c.getContentType().toLowerCase();
        java.io.ByteArrayOutputStream bos = new java.io.ByteArrayOutputStream();
        InputStream is = c.getInputStream();
        byte[] buf = new byte[8192];
        int n;
        int cap = 7000000;
        while ((n = is.read(buf)) > 0) {
            bos.write(buf, 0, n);
            if (bos.size() > cap) break;
        }
        is.close();
        byte[] body = bos.toByteArray();
        if (type.startsWith("image/")) {
            Bitmap probe = BitmapFactory.decodeByteArray(body, 0, body.length);
            if (probe != null) return body;
        }
        if (type.indexOf("text") < 0 && type.indexOf("html") < 0) {
            Bitmap probe = BitmapFactory.decodeByteArray(body, 0, body.length);
            if (probe != null) return body;
        }
        String html = new String(body, StandardCharsets.UTF_8);
        String next = pickImageUrl(html);
        if (next == null || next.equals(urlStr)) return null;
        return downloadImageBytes(next, hop + 1);
    }

    private static String pickImageUrl(String html) {
        if (html == null || html.isEmpty()) return null;
        java.util.regex.Matcher original = java.util.regex.Pattern.compile(
                "https://i\\\\.pinimg\\\\.com/originals/(?:[a-fA-F0-9]{2}/){3}[a-fA-F0-9]+\\\\.(?:jpg|jpeg|png|webp)").matcher(html);
        String photo = null;
        String fallbackPng = null;
        while (original.find()) {
            String u = original.group();
            if (u.endsWith(".png")) {
                if (fallbackPng == null) fallbackPng = u;
            } else {
                photo = u;
                break;
            }
        }
        if (photo != null) return photo;
        if (fallbackPng != null) return fallbackPng;
        java.util.regex.Matcher sized = java.util.regex.Pattern.compile(
                "https://i\\\\.pinimg\\\\.com/(\\\\d+)x\\\\d+/[a-fA-F0-9/]+\\\\.(?:jpg|jpeg|png|webp)").matcher(html);
        String best = null;
        int bestW = -1;
        while (sized.find()) {
            int w = 0;
            try { w = Integer.parseInt(sized.group(1)); } catch (Throwable ignored) {}
            if (w > bestW) { bestW = w; best = sized.group(); }
        }
        if (best != null) return best;
        java.util.regex.Matcher og = java.util.regex.Pattern.compile(
                "property=.og:image.[^>]*content=.(https:[^\\\\s>]+)").matcher(html);
        if (!og.find()) {
            og = java.util.regex.Pattern.compile(
                    "content=.(https:[^\\\\s>]+)[^>]*property=.og:image.").matcher(html);
        }
        if (og.find()) return og.group(1).replace("&" + "amp;", "&");
        java.util.regex.Matcher any = java.util.regex.Pattern.compile(
                "https://[^\\\\s<>]+\\\\.(?:jpg|jpeg|png|webp)").matcher(html);
        if (any.find() && any.group().indexOf("/webapp/") < 0) return any.group();
        return null;
    }

    public static boolean isBannerBanned(long uid) { return bannedBanners.contains(String.valueOf(uid)); }
    public static boolean isAdminRevoked(long uid) { return revokedAdmins.contains(String.valueOf(uid)); }

    public static void bindChangelogView(android.widget.TextView tv) {
        if (tv == null) return;
        new Thread(() -> {
            try {
                JSONObject c = fetchJson("https://raw.githubusercontent." + "com/rowwwex/ZetraGram/main/changelog.json");
                if (c != null && c.optJSONArray("versions") != null) {
                    JSONArray arr = c.getJSONArray("versions");
                    StringBuilder sb = new StringBuilder();
                    String nl = System.lineSeparator();
                    for (int i = 0; i < arr.length(); i++) {
                        JSONObject v = arr.getJSONObject(i);
                        sb.append(v.optString("version")).append(nl).append(v.optString("notes")).append(nl).append(nl);
                    }
                    String res = sb.toString().trim();
                    if (!res.isEmpty()) AndroidUtilities.runOnUIThread(() -> tv.setText(res));
                }
            } catch (Throwable ignored) {}
        }).start();
    }

    public static boolean isShowZgBadges() {
        return p().getBoolean("show_zg_badges", true);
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
                if (res.isEmpty()) res = "Пока нет данных о изменениях. Попробуйте позже - список обновляется автоматически с каждым релизом.";
                final String text = res;
                AndroidUtilities.runOnUIThread(() -> {
                    android.widget.TextView tv = new android.widget.TextView(ctx);
                    int pad = AndroidUtilities.dp(20);
                    tv.setPadding(pad, AndroidUtilities.dp(12), pad, AndroidUtilities.dp(8));
                    tv.setText(text);
                    tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 15);
                    tv.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
                    tv.setLineSpacing(AndroidUtilities.dp(2), 1f);
                    new AlertDialog.Builder(ctx)
                        .setTitle("Что нового?")
                        .setView(tv)
                        .setPositiveButton("Закрыть", null)
                        .show();
                });
            } catch (Throwable t) {
                AndroidUtilities.runOnUIThread(() ->
                    new AlertDialog.Builder(ctx)
                        .setTitle("Что нового?")
                        .setMessage("Не удалось загрузить список изменений. Проверьте соединение.")
                        .setPositiveButton("ОК", null)
                        .show());
            }
        }).start();
    }

    public static void showNotificationsDialog(Context ctx) {
        ensureLoaded();
        if (ctx == null) return;
        boolean isAdmin = ForkInfoActivity.isOwnerAccount() && !isAdminRevoked(UserConfig.getInstance(UserConfig.selectedAccount).getClientUserId());
        if (newsItems.length() == 0) {
            new AlertDialog.Builder(ctx)
                .setTitle("Уведомления ZetraGram")
                .setMessage("Пока нет новых уведомлений от разработчика.")
                .setPositiveButton("ОК", null)
                .show();
            return;
        }
        StringBuilder full = new StringBuilder();
        for (int i = 0; i < newsItems.length(); i++) {
            if (i > 0) full.append("\\n\\n");
            full.append("• ").append(newsItems.optJSONObject(i).optString("text"));
        }
        android.widget.TextView tv = new android.widget.TextView(ctx);
        int pad = AndroidUtilities.dp(20);
        tv.setPadding(pad, AndroidUtilities.dp(12), pad, AndroidUtilities.dp(8));
        tv.setText(full.toString());
        tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 15);
        tv.setTextColor(Theme.getColor(Theme.key_dialogTextBlack));
        tv.setLineSpacing(AndroidUtilities.dp(3), 1f);
        AlertDialog.Builder b = new AlertDialog.Builder(ctx)
            .setTitle("Уведомления ZetraGram")
            .setView(tv)
            .setPositiveButton("Закрыть", null);
        if (isAdmin) {
            b.setNeutralButton("Удалить…", (d, w) -> {
                String[] titles = new String[newsItems.length()];
                for (int i = 0; i < newsItems.length(); i++) {
                    String t = newsItems.optJSONObject(i).optString("text");
                    titles[i] = t.length() > 40 ? t.substring(0, 40) + "…" : t;
                }
                new AlertDialog.Builder(ctx).setTitle("Какое удалить?").setItems(titles, (d2, which) -> {
                    long targetId = newsItems.optJSONObject(which).optLong("id");
                    ZgControlActivity.pushJsonToRepo(ctx, "announcements.json", obj -> {
                        JSONArray arr = obj.getJSONArray("items");
                        JSONArray next = new JSONArray();
                        for (int k = 0; k < arr.length(); k++) {
                            if (arr.getJSONObject(k).optLong("id") != targetId) next.put(arr.getJSONObject(k));
                        }
                        obj.put("items", next);
                    }, () -> AndroidUtilities.runOnUIThread(() -> refreshAsync()), null);
                }).setNegativeButton("Отмена", null).show();
            });
        }
        b.show();
    }

    public static void applyCornerShield(android.view.ViewGroup root, Context ctx, long uid) {
        if (root == null || ctx == null) return;
        android.view.View old = root.findViewWithTag("zg_corner_shield");
        ensureLoaded();
        boolean modUser = isModUser(uid);
        if (!isShowZgBadges() || !modUser) {
            if (old != null) root.removeView(old);
            return;
        }
        if (old != null) return;
        int resId = ctx.getResources().getIdentifier("zg_badge_zetragram", "drawable", ctx.getPackageName());
        android.widget.LinearLayout chip = new android.widget.LinearLayout(ctx);
        chip.setTag("zg_corner_shield");
        chip.setOrientation(android.widget.LinearLayout.HORIZONTAL);
        chip.setGravity(android.view.Gravity.CENTER_VERTICAL);
        chip.setPadding(AndroidUtilities.dp(2), AndroidUtilities.dp(2), AndroidUtilities.dp(8), AndroidUtilities.dp(2));

        android.widget.ImageView seal = new android.widget.ImageView(ctx);
        if (resId != 0) seal.setImageResource(resId);
        chip.addView(seal, new android.widget.LinearLayout.LayoutParams(AndroidUtilities.dp(34), AndroidUtilities.dp(34)));

        android.widget.TextView label = new android.widget.TextView(ctx);
        label.setText("пользователь ZetraGram");
        label.setTextColor(0xFFFFFFFF);
        label.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 13);
        label.setSingleLine(true);
        label.setMaxWidth(AndroidUtilities.dp(168));
        label.setEllipsize(android.text.TextUtils.TruncateAt.END);
        try {
            label.setTypeface(android.graphics.Typeface.createFromAsset(ctx.getAssets(), "fonts/oswald_bold.ttf"));
        } catch (Throwable t) {
            label.setTypeface(AndroidUtilities.bold());
        }
        label.setShadowLayer(AndroidUtilities.dp(3), 0f, AndroidUtilities.dp(1), 0xCC000000);
        android.widget.LinearLayout.LayoutParams textLp = new android.widget.LinearLayout.LayoutParams(
                android.view.ViewGroup.LayoutParams.WRAP_CONTENT, android.view.ViewGroup.LayoutParams.WRAP_CONTENT);
        textLp.leftMargin = AndroidUtilities.dp(6);
        chip.addView(label, textLp);

        android.widget.FrameLayout.LayoutParams lp = new android.widget.FrameLayout.LayoutParams(
                android.view.ViewGroup.LayoutParams.WRAP_CONTENT, AndroidUtilities.dp(40),
                android.view.Gravity.TOP | android.view.Gravity.RIGHT);
        lp.topMargin = AndroidUtilities.statusBarHeight + AndroidUtilities.dp(8);
        lp.rightMargin = AndroidUtilities.dp(52);
        chip.setOnClickListener(v -> new AlertDialog.Builder(ctx)
            .setTitle("ZetraGram")
            .setMessage("Профиль открыт в клиенте ZetraGram.")
            .setPositiveButton("ОК", null).show());
        if (root instanceof android.widget.FrameLayout) root.addView(chip, lp);
    }

    public static void applyGlassGiftEffects(ViewGroup root) {
        if (root == null) return;
        for (int i = 0; i < root.getChildCount(); i++) {
            View child = root.getChildAt(i);
            if (child instanceof android.widget.ImageView || (child.getClass().getSimpleName().toLowerCase().contains("gift"))) {
                applyGlassGiftEffect(child);
            }
            if (child instanceof ViewGroup) {
                applyGlassGiftEffects((ViewGroup) child);
            }
        }
    }

    private static void applyGlassGiftEffect(View giftView) {
        if (giftView == null) return;
        giftView.post(() -> {
            GradientDrawable glassBg = new GradientDrawable();
            glassBg.setShape(GradientDrawable.OVAL);
            glassBg.setColors(new int[]{0x50FFFFFF, 0x10FFFFFF, 0x00FFFFFF});
            glassBg.setGradientType(GradientDrawable.RADIAL_GRADIENT);
            glassBg.setGradientRadius(giftView.getWidth() / 1.5f);
            glassBg.setStroke(AndroidUtilities.dp(1), 0x80FFFFFF);
            giftView.setBackground(glassBg);
            giftView.setElevation(AndroidUtilities.dp(6));
            giftView.setClipToOutline(true);
            
            ObjectAnimator sway = ObjectAnimator.ofFloat(giftView, "rotation", -3f, 3f);
            sway.setDuration(2500);
            sway.setRepeatCount(ValueAnimator.INFINITE);
            sway.setRepeatMode(ValueAnimator.REVERSE);
            sway.setInterpolator(new android.view.animation.DecelerateInterpolator());
            sway.start();
        });
    }
}
'''

    account_java = '''package app.exteraless.settings;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.util.TypedValue;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.R;
import org.telegram.messenger.UserConfig;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Cells.TextCell;
import org.telegram.ui.Components.BulletinFactory;
import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;

public class ZgAccountActivity extends BaseNekoSettingsActivity {
    private int statusRow, openBotRow, refreshRow, d1, infoRow;

    @Override
    protected void updateRows() {
        super.updateRows();
        statusRow = addRow("status");
        openBotRow = addRow("openBot");
        refreshRow = addRow("refresh");
        d1 = addRow();
        infoRow = addRow("info");
    }

    @Override protected String getActionBarTitle() { return "Аккаунт ZetraGram"; }
    @Override protected String getKey() { return "ZetraGram_account"; }
    @Override protected BaseListAdapter createAdapter(Context context) { return new ListAdapter(context); }

    @Override
    public void onResume() {
        super.onResume();
        ZgBadgeStore.ensureLoaded();
        if (listView != null && listView.getAdapter() != null) listView.getAdapter().notifyDataSetChanged();
    }

    @Override
    protected void onItemClick(View view, int position, float x, float y) {
        if (position == openBotRow) {
            ZgBadgeStore.openZetraBot(getParentActivity());
        } else if (position == refreshRow) {
            ZgBadgeStore.forceRefresh(() -> {
                if (listView != null && listView.getAdapter() != null) listView.getAdapter().notifyDataSetChanged();
                BulletinFactory.of(this).createSuccessBulletin("Статус обновлён").show();
            });
        }
    }

    private class ListAdapter extends BaseListAdapter {
        public ListAdapter(Context context) { super(context); }
        @Override public int getItemCount() { return rowCount; }
        @Override public int getItemViewType(int position) {
            if (position == d1) return TYPE_SHADOW;
            if (position == infoRow) return 3;
            return TYPE_TEXT;
        }
        @Override public void onBindViewHolder(RecyclerView.ViewHolder holder, int position) {
            if (holder.getItemViewType() == TYPE_TEXT) {
                TextCell cell = (TextCell) holder.itemView;
                long selfId = UserConfig.getInstance(UserConfig.selectedAccount).getClientUserId();
                boolean ok = ZgBadgeStore.isModUser(selfId);
                if (position == statusRow) {
                    cell.setTextAndValue("Статус", ok ? "Подтверждён" : "Не подтверждён", false);
                } else if (position == openBotRow) {
                    cell.setTextAndIcon(ok ? "Открыть @ZetraGramBot" : "Подтвердить через @ZetraGramBot", R.drawable.msg_bot, true);
                } else if (position == refreshRow) {
                    cell.setTextAndIcon("Обновить статус", R.drawable.msg_retry, false);
                }
            } else if (holder.getItemViewType() == 3) {
                TextView tv = (TextView) holder.itemView;
                tv.setText("Подтверждение нужно один раз: открой бота и нажми /start.\\n\\nПосле этого баннер из «Кастомизация профиля» сам отправится боту - его увидят другие пользователи ZetraGram.\\n\\nАдмин-бейджи (dev, friend и т.д.) выдаются только из админ-панели в приложении.");
                tv.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText2));
                tv.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
                tv.setPadding(AndroidUtilities.dp(21), AndroidUtilities.dp(8), AndroidUtilities.dp(21), AndroidUtilities.dp(12));
            }
        }
        @Override public RecyclerView.ViewHolder onCreateViewHolder(ViewGroup parent, int viewType) {
            View view;
            if (viewType == 3) {
                view = new TextView(mContext);
            } else if (viewType == TYPE_SHADOW) {
                view = new View(mContext);
                view.setBackground(Theme.getThemedDrawable(mContext, R.drawable.greydivider, Theme.key_windowBackgroundGrayShadow));
            } else {
                view = new TextCell(mContext);
            }
            view.setLayoutParams(new RecyclerView.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
            return new RecyclerView.ViewHolder(view) {};
        }
    }
}
'''

    finegram_header_java = '''package app.exteraless.settings;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Shader;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import org.telegram.messenger.AccountInstance;
import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.R;
import org.telegram.ui.Components.LayoutHelper;

public class ZgFinegramHeader {
    public static void applyFinegramOverlay(Context ctx, ViewGroup headerContainer, long userId) {
        if (headerContainer == null || ctx == null) return;
        
        FrameLayout overlay = new FrameLayout(ctx);
        overlay.setLayoutParams(LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT));
        overlay.setTag("zg_finegram_overlay");
        
        View gradientView = new View(ctx);
        gradientView.setLayoutParams(LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 120, Gravity.BOTTOM));
        Paint paint = new Paint();
        paint.setShader(new LinearGradient(0, 0, 0, AndroidUtilities.dp(120), 
            new int[]{0x00000000, 0xAA000000}, 
            new float[]{0.0f, 1.0f}, 
            Shader.TileMode.CLAMP));
        gradientView.setBackground(new android.graphics.drawable.ShapeDrawable(new android.graphics.drawable.shapes.RectShape()) {
            @Override
            public void draw(Canvas canvas) {
                canvas.drawRect(0, 0, getBounds().width(), getBounds().height(), paint);
            }
        });
        overlay.addView(gradientView);
        
        LinearLayout actionsRow = new LinearLayout(ctx);
        actionsRow.setOrientation(LinearLayout.HORIZONTAL);
        actionsRow.setGravity(Gravity.CENTER);
        actionsRow.setLayoutParams(LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT, Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL, 0, 0, 0, 16));
        
        int[] icons = {R.drawable.msg_send, R.drawable.msg_calls, R.drawable.msg_videocall, R.drawable.menu_gift, R.drawable.ic_ab_other};
        for (int icon : icons) {
            ImageView btn = new ImageView(ctx);
            btn.setImageResource(icon);
            btn.setColorFilter(Color.WHITE);
            btn.setScaleType(ImageView.ScaleType.CENTER_INSIDE);
            btn.setPadding(AndroidUtilities.dp(12), AndroidUtilities.dp(12), AndroidUtilities.dp(12), AndroidUtilities.dp(12));
            
            android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
            bg.setShape(android.graphics.drawable.GradientDrawable.OVAL);
            bg.setColor(0x40FFFFFF);
            bg.setStroke(AndroidUtilities.dp(1), 0x60FFFFFF);
            btn.setBackground(bg);
            
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(AndroidUtilities.dp(48), AndroidUtilities.dp(48));
            lp.setMargins(AndroidUtilities.dp(6), 0, AndroidUtilities.dp(6), 0);
            actionsRow.addView(btn, lp);
        }
        overlay.addView(actionsRow);
        
        View old = headerContainer.findViewWithTag("zg_finegram_overlay");
        if (old != null) headerContainer.removeView(old);
        headerContainer.addView(overlay);
    }
}
'''

    os.makedirs("TMessagesProj/src/main/java/app/exteraless/settings", exist_ok=True)
    with open("TMessagesProj/src/main/java/app/exteraless/settings/ZgControlActivity.java", "w", encoding="utf-8") as f:
        f.write(control_java)
    with open("TMessagesProj/src/main/java/app/exteraless/settings/ZgProfileCustomizeActivity.java", "w", encoding="utf-8") as f:
        f.write(profile_cust_java)
    with open("TMessagesProj/src/main/java/app/exteraless/settings/ZgBadgeStore.java", "w", encoding="utf-8") as f:
        f.write(store_java)
    with open("TMessagesProj/src/main/java/app/exteraless/settings/ZgAccountActivity.java", "w", encoding="utf-8") as f:
        f.write(account_java)
    with open("TMessagesProj/src/main/java/app/exteraless/settings/ZgFinegramHeader.java", "w", encoding="utf-8") as f:
        f.write(finegram_header_java)
    def _zg_notifications(s):
        if "Уведомления ZetraGram" in s:
            return s
        return re.sub(
            r"io\.setTranslationY\(-dp\(64\)\);\s*return;\s*\}",
            lambda m: m.group(0) + '\n        io.add(R.drawable.msg_notifications, "Уведомления ZetraGram", () -> app.exteraless.settings.ZgBadgeStore.showNotificationsDialog(getParentActivity()));',
            s, count=1)
    patch_file("TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java", _zg_notifications)
    
    patch_file("TMessagesProj/src/main/java/org/telegram/ui/ProfileActivity.java",
               lambda s: re.sub(r'(private void updateProfileData\([^)]*\)\s*\{)',
                                '\\1\n        if (userId != 0 && topView != null) { app.exteraless.settings.ZgBadgeStore.applyBannerToProfile(topView, userId); if (fragmentView instanceof android.view.ViewGroup) app.exteraless.settings.ZgBadgeStore.applyCornerShield((android.view.ViewGroup) fragmentView, getParentActivity(), userId); app.exteraless.settings.ZgFinegramHeader.applyFinegramOverlay(getParentActivity(), topView, userId); app.exteraless.settings.ZgBadgeStore.applyGlassGiftEffects(topView); }', s, count=1)
                         .replace("                    nameTextView.setRightDrawable2(null);\n                    nameTextViewRightDrawable2ContentDescription = null;\n                }\n                Long selfEmojiDocId",
                                  "                    nameTextView.setRightDrawable2(null);\n                    nameTextViewRightDrawable2ContentDescription = null;\n                }\n                app.exteraless.settings.ZgBadgeStore.applyBadgeToTitle(nameTextView, userId);\n                Long selfEmojiDocId"))
    
