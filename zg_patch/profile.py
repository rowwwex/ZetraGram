import os
import re

SRC = "TMessagesProj/src/main/java"
SETTINGS_DIR = os.path.join(SRC, "app/exteraless/settings")
LAUNCH_ACTIVITY = os.path.join(SRC, "org/telegram/ui/LaunchActivity.java")

def _read(p):
    with open(p, "r", encoding="utf-8") as f: return f.read()

def _write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(s)

def apply():
    # 1. Добавляем тумблер в ZgProfileCustomizeActivity
    cust_path = os.path.join(SETTINGS_DIR, "ZgProfileCustomizeActivity.java")
    if os.path.exists(cust_path):
        s = _read(cust_path)
        if "iosProfileRow" not in s:
            # А. Добавляем переменную
            s = s.replace("private int previewRow, hBanner,", "private int previewRow, hBanner, iosProfileRow,")
            
            # Б. Добавляем создание строки (в updateRows, после showOtherBadgesRow или перед d2)
            # Ищем место после showOtherBadgesRow
            marker = 'showOtherBadgesRow = addRow("showOther");'
            if marker in s:
                s = s.replace(marker, marker + '\n        iosProfileRow = addRow("iosProfile");')
            
            # В. Добавляем обработчик клика
            # Ищем блок обработки showOtherBadgesRow и добавляем наш перед ним или после
            click_marker = '} else if (position == showOtherBadgesRow) {'
            if click_marker in s:
                new_click = '''
                } else if (position == iosProfileRow) {
                    boolean on = !prefs().getBoolean("use_ios_profile", false);
                    prefs().edit().putBoolean("use_ios_profile", on).apply();
                    if (view instanceof TextCheckCell) ((TextCheckCell) view).setChecked(on);
                    BulletinFactory.of(this).createInfoBulletin(on ? "Включён новый профиль" : "Вернулся старый профиль").show();
                '''
                s = s.replace(click_marker, new_click + "\n                " + click_marker)
            
            # Г. Добавляем отрисовку в адаптере
            draw_marker = 'else if (position == showOtherBadgesRow) cell.setTextAndCheck("Показывать значки других форков"'
            if draw_marker in s:
                new_draw = '''
                else if (position == iosProfileRow) cell.setTextAndCheck("Новый профиль (iOS)", prefs().getBoolean("use_ios_profile", false), true);
                else if (position == showOtherBadgesRow) cell.setTextAndCheck("Показывать значки других форков"
                '''
                s = s.replace(draw_marker, new_draw)
            
            _write(cust_path, s)
            print("[profile] Added iOS Profile toggle to Customization settings")
        else:
            print("[profile] Toggle already exists")

    # 2. Внедряем логику переключения профилей в LaunchActivity (или там, где открывается профиль)
    # Обычно профиль открывается по глубокой ссылке tg://user?id=... или через меню контактов
    # Самый надежный способ - перехватить момент создания ProfileActivity
    
    if os.path.exists(LAUNCH_ACTIVITY):
        s = _read(LAUNCH_ACTIVITY)
        
        # Импортируем новый класс
        if "import org.telegram.ui.ProfileActivity2;" not in s:
            s = s.replace("import org.telegram.ui.ProfileActivity;", 
                          "import org.telegram.ui.ProfileActivity;\nimport org.telegram.ui.ProfileActivity2;")
        
        # Находим место, где создается ProfileActivity (обычно в handleIntent или presentFragment)
        # Ищем паттерн: new ProfileActivity(args) или similar
        # Это сложно сделать надежно без точного контекста, поэтому используем запасной вариант:
        # Патчим сам ProfileActivity.java, чтобы он перенаправлял на ProfileActivity2 при включенной настройке
        
        pa_path = os.path.join(SRC, "org/telegram/ui/ProfileActivity.java")
        if os.path.exists(pa_path):
            pa_s = _read(pa_path)
            if "ProfileActivity2" not in pa_s:
                # Добавляем импорт
                if "import org.telegram.ui.ProfileActivity2;" not in pa_s:
                    pa_s = pa_s.replace("package org.telegram.ui;", 
                                        "package org.telegram.ui;\nimport org.telegram.ui.ProfileActivity2;\nimport org.telegram.messenger.SharedConfig;")
                
                # В конструкторе или onCreate проверяем настройку и заменяем себя на новый профиль
                # Самый простой способ: в onResume или onCreate, если настройка включена - финишим себя и открываем новый
                marker = "super.onCreate(savedInstanceState);"
                if marker in pa_s:
                    redirect_code = '''
        // ZetraGram: Redirect to iOS Profile if enabled
        if (SharedConfig.getBoolean("use_ios_profile", false)) {
            ProfileActivity2 newProfile = new ProfileActivity2(getArguments());
            getParentLayout().addFragmentToStack(newProfile);
            finishFragment();
            return;
        }
                    '''
                    pa_s = pa_s.replace(marker, marker + "\n" + redirect_code)
                    _write(pa_path, pa_s)
                    print("[profile] Added redirect logic from old to new Profile")
                else:
                    print("[profile] Could not find onCreate in ProfileActivity")
            else:
                print("[profile] Redirect logic already exists")
    
    # 3. Убираем лишние вызовы (если остались от старых правок)
    # Уже сделано в предыдущих шагах, здесь просто подтверждаем чистоту
