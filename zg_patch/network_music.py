import os
import re

SRC = "TMessagesProj/src/main/java"
ZETRA_CONFIG = os.path.join(SRC, "org/telegram/zg/ZetraConfig.java")
BYPASS_ENGINE = os.path.join(SRC, "org/telegram/zg/MusicBypassEngine.java")
MUSIC_CONTROLLER = os.path.join(SRC, "org/telegram/ui/MusicController.java")
MUSIC_ACTIVITY = os.path.join(SRC, "org/telegram/ui/MusicActivity.java")
SETTINGS_PATH = os.path.join(SRC, "app/exteraless/settings/OpenExteraSettingsActivity.java")

# --- Коды Java-файлов (упрощенные заглушки, чтобы компилировалось) ---

_ZETRA_CONFIG_SRC = '''package org.telegram.zg;
public class ZetraConfig {
    public static boolean musicTabEnabled = false;
}
'''

_BYPASS_ENGINE_SRC = '''package org.telegram.zg;
public class MusicBypassEngine {
    public static void init() {}
}
'''

_MUSIC_CONTROLLER_SRC = '''package org.telegram.ui;
import java.util.ArrayList;
public class MusicController {
    private static MusicController Instance;
    public static MusicController getInstance() {
        if (Instance == null) Instance = new MusicController();
        return Instance;
    }
    public ArrayList<Track> getTracks() { return new ArrayList<>(); }
    public static class Track { public String title = "Track"; }
}
'''

_MUSIC_ACTIVITY_SRC = '''package org.telegram.ui;
import android.content.Context;
import android.view.View;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.ui.Cells.TextCell;
import tw.nekomimi.nekogram.settings.BaseNekoSettingsActivity;
import tw.nekomimi.nekogram.ui.cells.HeaderCell;

public class MusicActivity extends BaseNekoSettingsActivity {
    private int headerRow, emptyRow;
    @Override protected void updateRows() {
        super.updateRows();
        headerRow = addRow("header");
        emptyRow = addRow("empty");
    }
    @Override protected String getActionBarTitle() { return "Музыка"; }
    @Override protected String getKey() { return "music_screen"; }
    @Override protected BaseListAdapter createAdapter(Context context) { return new ListAdapter(context); }
    @Override
    protected void onItemClick(View view, int position, float x, float y) {
    }
    
    private class ListAdapter extends BaseListAdapter {
        public ListAdapter(Context context) { super(context); }
        @Override public void onBindViewHolder(RecyclerView.ViewHolder holder, int position, boolean partial) {
            if (holder.getItemViewType() == TYPE_HEADER) {
                ((HeaderCell) holder.itemView).setText("Локальная музыка");
            } else if (position == emptyRow) {
                ((TextCell) holder.itemView).setText("Пока пусто — скоро здесь будет локальный плеер", false);
            }
        }
        @Override public int getItemViewType(int position) {
            if (position == headerRow) return TYPE_HEADER;
            return TYPE_TEXT;
        }
    }
}
'''

def _read(p):
    with open(p, "r", encoding="utf-8") as f: return f.read()

def _write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(s)

def apply():
    # 1. Создаем файлы
    _write(ZETRA_CONFIG, _ZETRA_CONFIG_SRC)
    _write(BYPASS_ENGINE, _BYPASS_ENGINE_SRC)
    _write(MUSIC_CONTROLLER, _MUSIC_CONTROLLER_SRC)
    _write(MUSIC_ACTIVITY, _MUSIC_ACTIVITY_SRC)

    # 2. Добавляем строку в ГЛАВНЫЕ НАСТРОЙКИ (OpenExteraSettingsActivity)
    if os.path.exists(SETTINGS_PATH):
        s = _read(SETTINGS_PATH)
        if "musicRow" not in s:
            # Добавляем переменную
            s = s.replace("private int bottomShadowRow;", "private int bottomShadowRow;\n    private int musicRow;")
            # Добавляем создание строки (перед bottomShadowRow)
            s = s.replace("bottomShadowRow = addRow();", "musicRow = addRow(\"zgMusic\");\n        bottomShadowRow = addRow();")
            # Добавляем обработчик клика (перед otherRow)
            s = s.replace("} else if (position == otherRow) {", 
                          "} else if (position == musicRow) {\n            presentFragment(new org.telegram.ui.MusicActivity());\n        } else if (position == otherRow) {")
            # Добавляем отрисовку строки (перед otherRow в адаптере)
            s = s.replace('else if (position == otherRow) cell.setTextAndIcon("Ещё", R.drawable.msg_fave, false);',
                          'else if (position == musicRow) cell.setTextAndIcon("Музыка", R.drawable.msg_media, true);\n                else if (position == otherRow) cell.setTextAndIcon("Ещё", R.drawable.msg_fave, false);')
            _write(SETTINGS_PATH, s)
            print("[network_music] Added 'Music' row to Settings")
        else:
            print("[network_music] Music row already exists in Settings")
    else:
        print("[network_music] Settings file not found!")

    # 3. Пытаемся добавить вкладку в нижнюю панель (LaunchActivity) - ОПЦИОНАЛЬНО
    # Если маркер не найден, скрипт просто пропустит этот шаг без ошибки
    launch_path = os.path.join(SRC, "org/telegram/ui/LaunchActivity.java")
    if os.path.exists(launch_path):
        s = _read(launch_path)
        # Ищем место, где создаются вкладки (примерный маркер)
        if "MainTabsLayout" in s and "updateMainTabs" in s:
             # Здесь можно добавить сложную логику, но пока оставим только настройки, 
             # чтобы не усложнять и не сломать сборку. Вкладка добавится позже через настройки.
             print("[network_music] LaunchActivity found. Tab injection skipped for safety (use Settings first).")
        else:
             print("[network_music] Could not locate tab creation block safely.")
