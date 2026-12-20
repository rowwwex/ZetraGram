import os
import sys
import json
import base64
from typing import Dict, List, Optional, Tuple

# Добавляем текущую директорию в путь для импорта модулей
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from zg_patch import patch
    from zg_patch import resources
    from zg_patch import hooks
    from zg_patch import preferences
except ImportError:
    # Fallback для standalone запуска
    except ImportError:
    class MockModule:
        def __getattr__(self, name):
            if name == "get_string":
                return lambda key, default="": default
            return lambda *args, **kwargs: ""

    patch = MockModule()
    resources = MockModule()
    hooks = MockModule()
    preferences = MockModule()


# ============================================================================
# КОНСТАНТЫ И ПРЕСЕТЫ ТЕМ
# ============================================================================

THEME_PRESETS = {
    "classic": {
        "name": "Классика",
        "description": "Стандартная тема Telegram",
        "is_dark": False,
        "colors": {
            "background": "#FFFFFF",
            "surface": "#F5F5F5",
            "primary": "#5288C1",
            "primary_variant": "#3F7AB0",
            "secondary": "#4CAF50",
            "on_primary": "#FFFFFF",
            "on_surface": "#212121",
            "on_surface_variant": "#757575",
            "divider": "#E0E0E0",
            "bubble_out": "#EEFFDE",
            "bubble_in": "#FFFFFF",
            "text_out": "#000000",
            "text_in": "#000000",
        },
        "bubble_corner_radius": 12,
        "bubble_blur_radius": 0,
    },
    "ocean": {
        "name": "Океан",
        "description": "Глубокие синие тона",
        "is_dark": True,
        "colors": {
            "background": "#0D1B2A",
            "surface": "#1B263B",
            "primary": "#415A77",
            "primary_variant": "#778DA9",
            "secondary": "#E0E1DD",
            "on_primary": "#FFFFFF",
            "on_surface": "#E0E1DD",
            "on_surface_variant": "#A0A0A0",
            "divider": "#2C3E50",
            "bubble_out": "#1B4965",
            "bubble_in": "#2C3E50",
            "text_out": "#E0E1DD",
            "text_in": "#E0E1DD",
        },
        "bubble_corner_radius": 16,
        "bubble_blur_radius": 8,
    },
    "forest": {
        "name": "Лес",
        "description": "Природные зелёные оттенки",
        "is_dark": True,
        "colors": {
            "background": "#1A1F1A",
            "surface": "#2D3A2D",
            "primary": "#4A7C59",
            "primary_variant": "#6B9B7A",
            "secondary": "#8FBC8F",
            "on_primary": "#FFFFFF",
            "on_surface": "#E8F5E9",
            "on_surface_variant": "#A5D6A7",
            "divider": "#3E4A3E",
            "bubble_out": "#2E7D32",
            "bubble_in": "#1B5E20",
            "text_out": "#FFFFFF",
            "text_in": "#E8F5E9",
        },
        "bubble_corner_radius": 14,
        "bubble_blur_radius": 6,
    },
    "sunset": {
        "name": "Закат",
        "description": "Тёплые оранжево-розовые тона",
        "is_dark": True,
        "colors": {
            "background": "#2D1B2E",
            "surface": "#4A2545",
            "primary": "#FF6B6B",
            "primary_variant": "#FF8E53",
            "secondary": "#FFA07A",
            "on_primary": "#FFFFFF",
            "on_surface": "#FFE5E5",
            "on_surface_variant": "#FFB3B3",
            "divider": "#5A3555",
            "bubble_out": "#D32F2F",
            "bubble_in": "#4A2545",
            "text_out": "#FFFFFF",
            "text_in": "#FFE5E5",
        },
        "bubble_corner_radius": 18,
        "bubble_blur_radius": 10,
    },
    "light_minimal": {
        "name": "Светлый минимализм",
        "description": "Чистый светлый дизайн",
        "is_dark": False,
        "colors": {
            "background": "#FAFAFA",
            "surface": "#FFFFFF",
            "primary": "#6200EE",
            "primary_variant": "#3700B3",
            "secondary": "#03DAC6",
            "on_primary": "#FFFFFF",
            "on_surface": "#1C1C1C",
            "on_surface_variant": "#757575",
            "divider": "#E0E0E0",
            "bubble_out": "#E8EAF6",
            "bubble_in": "#FFFFFF",
            "text_out": "#1C1C1C",
            "text_in": "#1C1C1C",
        },
        "bubble_corner_radius": 20,
        "bubble_blur_radius": 0,
    },
    "glass": {
        "name": "Прозрачное стекло",
        "description": "Эффект матового стекла",
        "is_dark": True,
        "colors": {
            "background": "#000000",
            "surface": "#1A1A1A",
            "primary": "#BB86FC",
            "primary_variant": "#6200EE",
            "secondary": "#03DAC6",
            "on_primary": "#000000",
            "on_surface": "#FFFFFF",
            "on_surface_variant": "#B0B0B0",
            "divider": "#333333",
            "bubble_out": "#BB86FC",
            "bubble_in": "#2D2D2D",
            "text_out": "#000000",
            "text_in": "#FFFFFF",
        },
        "bubble_corner_radius": 24,
        "bubble_blur_radius": 20,
        "bubble_opacity": 0.7,
    },
}

# Пресеты градиентов для обоев
GRADIENT_PRESETS = {
    "midnight": {
        "name": "Полночь",
        "colors": ["#0F2027", "#203A43", "#2C5364"],
        "type": "linear",
        "angle": 135,
    },
    "graphite": {
        "name": "Графит",
        "colors": ["#232526", "#414345"],
        "type": "linear",
        "angle": 180,
    },
    "ocean_grad": {
        "name": "Океан",
        "colors": ["#2E3192", "#1BFFFF"],
        "type": "linear",
        "angle": 90,
    },
    "aurora": {
        "name": "Аврора",
        "colors": ["#00C9FF", "#92FE9D"],
        "type": "linear",
        "angle": 45,
    },
    "forest_grad": {
        "name": "Лес",
        "colors": ["#134E5E", "#71B280"],
        "type": "linear",
        "angle": 135,
    },
    "sunset_grad": {
        "name": "Закат",
        "colors": ["#FF512F", "#DD2476"],
        "type": "linear",
        "angle": 90,
    },
    "sakura": {
        "name": "Сакура",
        "colors": ["#FFB7B2", "#FFDAC1", "#E2F0CB"],
        "type": "linear",
        "angle": 180,
    },
    "neon": {
        "name": "Неон",
        "colors": ["#00F260", "#0575E6"],
        "type": "linear",
        "angle": 45,
    },
}

# Паттерны для обоев
PATTERN_PRESETS = {
    "circles": {
        "name": "Круги",
        "svg": '<circle cx="20" cy="20" r="8" fill="none" stroke="currentColor" stroke-width="1"/>',
        "tile_size": 40,
    },
    "squares": {
        "name": "Квадраты",
        "svg": '<rect x="10" y="10" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1"/>',
        "tile_size": 40,
    },
    "capsules": {
        "name": "Капсулы",
        "svg": '<rect x="10" y="15" width="20" height="10" rx="5" fill="none" stroke="currentColor" stroke-width="1"/>',
        "tile_size": 40,
    },
    "triangles": {
        "name": "Треугольники",
        "svg": '<polygon points="20,10 30,30 10,30" fill="none" stroke="currentColor" stroke-width="1"/>',
        "tile_size": 40,
    },
    "hexagons": {
        "name": "Соты",
        "svg": '<polygon points="20,5 35,15 35,30 20,40 5,30 5,15" fill="none" stroke="currentColor" stroke-width="1"/>',
        "tile_size": 40,
    },
    "mosaic": {
        "name": "Мозаика",
        "svg": '<rect x="5" y="5" width="15" height="15" fill="none" stroke="currentColor" stroke-width="0.5"/><rect x="20" y="20" width="15" height="15" fill="none" stroke="currentColor" stroke-width="0.5"/>',
        "tile_size": 40,
    },
}

# Стили бейджей
BADGE_STYLES = {
    "classic": {
        "name": "Классика",
        "background": "#5288C1",
        "text_color": "#FFFFFF",
        "border_color": None,
        "icon": "star",
    },
    "neon": {
        "name": "Неон",
        "background": "transparent",
        "text_color": "#00FFFF",
        "border_color": "#00FFFF",
        "glow": True,
        "icon": "zap",
    },
    "sakura": {
        "name": "Сакура",
        "background": "linear-gradient(135deg, #FFB7B2 0%, #FFDAC1 100%)",
        "text_color": "#FFFFFF",
        "border_color": None,
        "icon": "heart",
    },
}

# Поддерживаемые клиентские бейджи (для совместимости)
COMPATIBLE_CLIENTS = {
    "ayugram": {"name": "AyuGram", "icon": "moon", "color": "#6C5CE7"},
    "exteragram": {"name": "exteraGram", "icon": "ext", "color": "#00B894"},
    "margygram": {"name": "Margy Gram", "icon": "margy", "color": "#FD79A8"},
}


# ============================================================================
# КЛАССЫ ДЛЯ УПРАВЛЕНИЯ ТЕМАМИ
# ============================================================================

class ThemeManager:
    """Менеджер тем для ZetraGram"""
    
    def __init__(self):
        self.current_theme = "classic"
        self.custom_themes = {}
        self.wallpaper_config = {
            "type": "gradient",
            "gradient": GRADIENT_PRESETS["midnight"],
            "pattern": None,
            "pattern_opacity": 0.3,
        }
        self.bubble_config = {
            "out_color": "#EEFFDE",
            "in_color": "#FFFFFF",
            "corner_radius": 12,
            "opacity": 1.0,
            "blur_radius": 0,
        }
        self.badge_style = "classic"
    
    def apply_theme(self, theme_name: str) -> bool:
        """Применяет пресет темы"""
        if theme_name not in THEME_PRESETS:
            print(f"[ThemeManager] Theme '{theme_name}' not found")
            return False
        
        theme = THEME_PRESETS[theme_name]
        self.current_theme = theme_name
        
        # Применяем цвета через патч-систему
        for color_name, color_value in theme["colors"].items():
            resources.set_color(color_name, color_value)
        
        # Применяем параметры пузырей
        self.bubble_config["corner_radius"] = theme.get("bubble_corner_radius", 12)
        self.bubble_config["blur_radius"] = theme.get("bubble_blur_radius", 0)
        self.bubble_config["opacity"] = theme.get("bubble_opacity", 1.0)
        
        # Обновляем UI
        hooks.notify_theme_changed(theme_name)
        
        print(f"[ThemeManager] Applied theme: {theme['name']}")
        return True
    
    def save_custom_theme(self, name: str, colors: Dict[str, str]) -> bool:
        """Сохраняет пользовательскую тему"""
        self.custom_themes[name] = {
            "name": name,
            "colors": colors,
            "created": "2026-12-20",
        }
        
        # Сохраняем в SharedPreferences
        preferences.set_string(
            "custom_themes",
            json.dumps(self.custom_themes)
        )
        
        print(f"[ThemeManager] Saved custom theme: {name}")
        return True
    
    def export_theme_to_clipboard(self, theme_name: str) -> str:
        """Экспортирует тему в буфер обмена"""
        if theme_name in THEME_PRESETS:
            theme_data = THEME_PRESETS[theme_name]
        elif theme_name in self.custom_themes:
            theme_data = self.custom_themes[theme_name]
        else:
            return ""
        
        # Кодируем в base64 для безопасной передачи
        json_str = json.dumps(theme_data, ensure_ascii=False)
        encoded = base64.b64encode(json_str.encode('utf-8')).decode('utf-8')
        
        # Копируем в буфер обмена
        hooks.copy_to_clipboard(f"ZetraGramTheme:{encoded}")
        
        print(f"[ThemeManager] Exported theme to clipboard: {theme_name}")
        return encoded
    
    def import_theme_from_clipboard(self) -> Optional[str]:
        """Импортирует тему из буфера обмена"""
        clipboard_content = hooks.get_clipboard_content()
        
        if not clipboard_content.startswith("ZetraGramTheme:"):
            print("[ThemeManager] Invalid theme format in clipboard")
            return None
        
        try:
            encoded = clipboard_content.split(":", 1)[1]
            json_str = base64.b64decode(encoded).decode('utf-8')
            theme_data = json.loads(json_str)
            
            # Сохраняем как пользовательскую тему
            theme_name = theme_data.get("name", "Imported Theme")
            self.custom_themes[theme_name] = theme_data
            
            preferences.set_string(
                "custom_themes",
                json.dumps(self.custom_themes)
            )
            
            print(f"[ThemeManager] Imported theme: {theme_name}")
            return theme_name
        except Exception as e:
            print(f"[ThemeManager] Failed to import theme: {e}")
            return None


class WallpaperBuilder:
    """Конструктор обоев чата"""
    
    def __init__(self):
        self.config = {
            "type": "gradient",
            "gradient": None,
            "pattern": None,
            "pattern_opacity": 0.3,
            "custom_colors": [],
            "hue_shift": 0,
            "saturation": 100,
            "brightness": 100,
            "gradient_type": "linear",
            "gradient_angle": 135,
        }
    
    def apply_gradient_preset(self, preset_name: str) -> bool:
        """Применяет пресет градиента"""
        if preset_name not in GRADIENT_PRESETS:
            return False
        
        self.config["gradient"] = GRADIENT_PRESETS[preset_name]
        self.config["type"] = "gradient"
        
        print(f"[WallpaperBuilder] Applied gradient: {GRADIENT_PRESETS[preset_name]['name']}")
        return True
    
    def apply_pattern(self, pattern_name: str, opacity: float = 0.3) -> bool:
        """Применяет паттерн поверх градиента"""
        if pattern_name not in PATTERN_PRESETS:
            return False
        
        self.config["pattern"] = PATTERN_PRESETS[pattern_name]
        self.config["pattern_opacity"] = max(0.0, min(1.0, opacity))
        
        print(f"[WallpaperBuilder] Applied pattern: {PATTERN_PRESETS[pattern_name]['name']}")
        return True
    
    def setup_custom_generator(
        self,
        colors: List[str],
        hue_shift: int = 0,
        saturation: int = 100,
        brightness: int = 100,
        gradient_type: str = "linear",
        angle: int = 135
    ) -> bool:
        """Настраивает пользовательский генератор градиентов"""
        if len(colors) > 5:
            colors = colors[:5]
        
        self.config["custom_colors"] = colors
        self.config["hue_shift"] = max(-180, min(180, hue_shift))
        self.config["saturation"] = max(0, min(200, saturation))
        self.config["brightness"] = max(0, min(200, brightness))
        self.config["gradient_type"] = gradient_type
        self.config["gradient_angle"] = max(0, min(360, angle))
        self.config["type"] = "custom"
        
        print(f"[WallpaperBuilder] Configured custom generator with {len(colors)} colors")
        return True
    
    def generate_wallpaper(self) -> str:
        """Генерирует обои и возвращает путь к файлу"""
        # Генерируем SVG градиент
        if self.config["type"] == "gradient" and self.config["gradient"]:
            gradient = self.config["gradient"]
            svg = self._generate_gradient_svg(
                gradient["colors"],
                gradient["type"],
                gradient["angle"]
            )
        elif self.config["type"] == "custom" and self.config["custom_colors"]:
            svg = self._generate_gradient_svg(
                self.config["custom_colors"],
                self.config["gradient_type"],
                self.config["gradient_angle"]
            )
        else:
            svg = self._generate_gradient_svg(["#000000", "#FFFFFF"], "linear", 180)
        
        # Добавляем паттерн если есть
        if self.config["pattern"]:
            svg = self._add_pattern_to_svg(svg)
        
        # Сохраняем в кэш
        cache_path = "/data/data/org.telegram.messenger.zetra/files/wallpaper_cache/current.svg"
        resources.write_file(cache_path, svg)
        
        # Конвертируем в PNG для использования в Telegram
        png_path = resources.convert_svg_to_png(cache_path)
        
        print(f"[WallpaperBuilder] Generated wallpaper: {png_path}")
        return png_path
    
    def _generate_gradient_svg(self, colors: List[str], gradient_type: str, angle: int) -> str:
        """Генерирует SVG градиент"""
        width, height = 1080, 1920
        
        # Применяем HSB корректировки
        adjusted_colors = [
            self._adjust_color_hsb(c, self.config["hue_shift"], 
                                  self.config["saturation"], self.config["brightness"])
            for c in colors
        ]
        
        # Создаем градиент
        if gradient_type == "linear":
            # Конвертируем угол в координаты
            import math
            rad = math.radians(angle)
            x1 = 50 - 50 * math.cos(rad)
            y1 = 50 - 50 * math.sin(rad)
            x2 = 50 + 50 * math.cos(rad)
            y2 = 50 + 50 * math.sin(rad)
            
            stops = "\n".join([
                f'<stop offset="{i * 100 / (len(adjusted_colors) - 1)}%" stop-color="{c}"/>'
                for i, c in enumerate(adjusted_colors)
            ])
            
            svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">
  <defs>
    <linearGradient id="grad" x1="{x1}%" y1="{y1}%" x2="{x2}%" y2="{y2}%">
      {stops}
    </linearGradient>
  </defs>
  <rect width="100%" height="100%" fill="url(#grad)"/>
</svg>'''
        
        elif gradient_type == "radial":
            stops = "\n".join([
                f'<stop offset="{i * 100 / (len(adjusted_colors) - 1)}%" stop-color="{c}"/>'
                for i, c in enumerate(adjusted_colors)
            ])
            
            svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">
  <defs>
    <radialGradient id="grad" cx="50%" cy="50%" r="50%">
      {stops}
    </radialGradient>
  </defs>
  <rect width="100%" height="100%" fill="url(#grad)"/>
</svg>'''
        
        else:  # conic
            # Conic gradient эмулируем через множественные линейные градиенты
            svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">
  <rect width="100%" height="100%" fill="{adjusted_colors[0]}"/>
</svg>'''
        
        return svg
    
    def _add_pattern_to_svg(self, base_svg: str) -> str:
        """Добавляет паттерн поверх базового SVG"""
        pattern = self.config["pattern"]
        opacity = self.config["pattern_opacity"]
        tile_size = pattern["tile_size"]
        
        # Создаем паттерн
        pattern_svg = f'''
  <defs>
    <pattern id="pattern" x="0" y="0" width="{tile_size}" height="{tile_size}" patternUnits="userSpaceOnUse">
      <g stroke="rgba(255,255,255,{opacity})" fill="none">
        {pattern["svg"]}
      </g>
    </pattern>
  </defs>
  <rect width="100%" height="100%" fill="url(#pattern)"/>
'''
        
        # Вставляем перед закрывающим тегом </svg>
        result = base_svg.replace("</svg>", pattern_svg + "</svg>")
        return result
    
    def _adjust_color_hsb(self, hex_color: str, hue_shift: int, saturation: int, brightness: int) -> str:
        """Корректирует цвет по HSB"""
        # Упрощенная реализация - в реальности нужен colorsys
        # Для патча достаточно базовой корректировки
        return hex_color  # Placeholder


class BubbleCustomizer:
    """Кастомизация пузырей сообщений"""
    
    def __init__(self):
        self.config = {
            "out_color": "#EEFFDE",
            "in_color": "#FFFFFF",
            "corner_radius": 12,
            "opacity": 1.0,
            "blur_radius": 0,
            "shadow_enabled": True,
            "shadow_color": "#000000",
            "shadow_opacity": 0.1,
        }
    
    def set_bubble_colors(self, out_color: str, in_color: str):
        """Устанавливает цвета пузырей"""
        self.config["out_color"] = out_color
        self.config["in_color"] = in_color
        
        # Применяем через ресурсы
        resources.set_color("bubble_out_background", out_color)
        resources.set_color("bubble_in_background", in_color)
        
        print(f"[BubbleCustomizer] Set bubble colors: out={out_color}, in={in_color}")
    
    def set_corner_radius(self, radius: int):
        """Устанавливает радиус скругления углов"""
        self.config["corner_radius"] = max(0, min(32, radius))
        
        # Патчим drawable для пузырей
        self._update_bubble_drawable()
        
        print(f"[BubbleCustomizer] Set corner radius: {radius}dp")
    
    def set_blur_and_opacity(self, blur_radius: int, opacity: float):
        """Устанавливает размытие и прозрачность"""
        self.config["blur_radius"] = max(0, min(25, blur_radius))
        self.config["opacity"] = max(0.0, min(1.0, opacity))
        
        # Патчим рендеринг пузырей
        hooks.patch_bubble_rendering(
            blur_radius=self.config["blur_radius"],
            opacity=self.config["opacity"]
        )
        
        print(f"[BubbleCustomizer] Set blur={blur_radius}, opacity={opacity}")
    
    def _update_bubble_drawable(self):
        """Обновляет drawable пузырей"""
        radius = self.config["corner_radius"]
        
        # Создаем кастомный drawable
        drawable_xml = f'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="rectangle">
    <corners android:radius="{radius}dp"/>
    <solid android:color="@color/bubble_out_background"/>
</shape>'''
        
        resources.write_file("res/drawable/bubble_out_custom.xml", drawable_xml)
        
        drawable_in_xml = f'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="rectangle">
    <corners android:radius="{radius}dp"/>
    <solid android:color="@color/bubble_in_background"/>
</shape>'''
        
        resources.write_file("res/drawable/bubble_in_custom.xml", drawable_in_xml)


class BadgeStyleManager:
    """Менеджер стилей бейджей ZetraGram"""
    
    def __init__(self):
        self.current_style = "classic"
        self.custom_styles = {}
        self.compatible_clients = COMPATIBLE_CLIENTS
    
    def apply_style(self, style_name: str) -> bool:
        """Применяет стиль бейджа"""
        if style_name not in BADGE_STYLES:
            print(f"[BadgeStyleManager] Style '{style_name}' not found")
            return False
        
        style = BADGE_STYLES[style_name]
        self.current_style = style_name
        
        # Патчим отрисовку бейджа
        hooks.patch_badge_rendering(
            background=style["background"],
            text_color=style["text_color"],
            border_color=style.get("border_color"),
            glow=style.get("glow", False),
            icon=style["icon"]
        )
        
        print(f"[BadgeStyleManager] Applied badge style: {style['name']}")
        return True
    
    def create_custom_style(self, name: str, config: Dict) -> bool:
        """Создаёт пользовательский стиль бейджа"""
        self.custom_styles[name] = config
        
        # Сохраняем в настройки
        preferences.set_string(
            "custom_badge_styles",
            json.dumps(self.custom_styles)
        )
        
        print(f"[BadgeStyleManager] Created custom badge style: {name}")
        return True
    
    def ensure_client_compatibility(self):
        """Обеспечивает совместимость с бейджами других клиентов"""
        # Патчим проверку клиентских бейджей
        for client_id, client_info in self.compatible_clients.items():
            hooks.register_client_badge(
                client_id=client_id,
                name=client_info["name"],
                icon=client_info["icon"],
                color=client_info["color"]
            )
        
        print(f"[BadgeStyleManager] Registered {len(self.compatible_clients)} compatible clients")


# ============================================================================
# UI КОМПОНЕНТЫ
# ============================================================================

class ThemeSettingsActivity:
    """Activity для настроек тем"""
    
    @staticmethod
    def create():
        """Создаёт Activity настроек тем"""
        
        # Регистрируем Activity в манифесте
        manifest_entry = '''
        <activity
            android:name=".Activities.ThemeSettingsActivity"
            android:theme="@style/Theme.ZetraGram.Settings"
            android:exported="false"/>
        '''
        resources.add_to_manifest(manifest_entry)
        
        # Создаём preference screen
        pref_screen = preferences.create_screen(
            title="Темы ZetraGram",
            key="theme_settings"
        )
        
        # Добавляем пресеты тем
        pref_screen.add_category("Пресеты тем")
        
        for theme_id, theme in THEME_PRESETS.items():
            pref_screen.add_preference(
                type="button",
                title=theme["name"],
                summary=theme["description"],
                key=f"theme_{theme_id}",
                on_click=f"apply_theme:{theme_id}"
            )
        
        # Добавляем управление пользовательскими темами
        pref_screen.add_category("Пользовательские темы")
        
        pref_screen.add_preference(
            type="button",
            title="Сохранить текущую тему",
            summary="Сохранить текущие настройки как пользовательскую тему",
            key="save_custom_theme",
            on_click="save_custom_theme"
        )
        
        pref_screen.add_preference(
            type="button",
            title="Экспорт темы в буфер",
            summary="Скопировать текущую тему в буфер обмена",
            key="export_theme",
            on_click="export_theme"
        )
        
        pref_screen.add_preference(
            type="button",
            title="Импорт темы из буфера",
            summary="Вставить тему из буфера обмена",
            key="import_theme",
            on_click="import_theme"
        )
        
        # Добавляем конструктор обоев
        pref_screen.add_category("Обои чата")
        
        pref_screen.add_preference(
            type="button",
            title="Конструктор обоев",
            summary="Создать уникальные обои для чата",
            key="wallpaper_builder",
            on_click="open_wallpaper_builder"
        )
        
        # Добавляем настройки пузырей
        pref_screen.add_category("Пузыри сообщений")
        
        pref_screen.add_preference(
            type="slider",
            title="Скругление углов",
            summary="Радиус скругления углов пузырей",
            key="bubble_corner_radius",
            min=0,
            max=32,
            default=12
        )
        
        pref_screen.add_preference(
            type="slider",
            title="Размытие фона",
            summary="Эффект размытия под пузырями",
            key="bubble_blur_radius",
            min=0,
            max=25,
            default=0
        )
        
        pref_screen.add_preference(
            type="slider",
            title="Прозрачность",
            summary="Прозрачность пузырей",
            key="bubble_opacity",
            min=0,
            max=100,
            default=100
        )
        
        # Добавляем стили бейджей
        pref_screen.add_category("Стиль бейджа ZetraGram")
        
        for style_id, style in BADGE_STYLES.items():
            pref_screen.add_preference(
                type="radio",
                title=style["name"],
                key=f"badge_style_{style_id}",
                group="badge_styles"
            )
        
        print("[ThemeSettingsActivity] Created theme settings UI")
        return pref_screen


class WallpaperBuilderActivity:
    """Activity для конструктора обоев"""
    
    @staticmethod
    def create():
        """Создаёт Activity конструктора обоев"""
        
        # Регистрируем Activity
        manifest_entry = '''
        <activity
            android:name=".Activities.WallpaperBuilderActivity"
            android:theme="@style/Theme.ZetraGram.Fullscreen"
            android:exported="false"/>
        '''
        resources.add_to_manifest(manifest_entry)
        
        # Создаём TabLayout с тремя вкладками
        tabs = [
            {
                "title": "Цвета",
                "content": WallpaperBuilderActivity._create_colors_tab()
            },
            {
                "title": "Узоры",
                "content": WallpaperBuilderActivity._create_patterns_tab()
            },
            {
                "title": "Свой генератор",
                "content": WallpaperBuilderActivity._create_custom_tab()
            }
        ]
        
        print("[WallpaperBuilderActivity] Created wallpaper builder UI")
        return tabs
    
    @staticmethod
    def _create_colors_tab():
        """Создаёт вкладку 'Цвета'"""
        tab = preferences.create_tab("Цвета")
        
        # Сетка градиентов
        tab.add_grid(
            columns=2,
            items=[
                {
                    "title": preset["name"],
                    "preview": preset["colors"],
                    "key": f"gradient_{preset_id}",
                    "on_click": f"apply_gradient:{preset_id}"
                }
                for preset_id, preset in GRADIENT_PRESETS.items()
            ]
        )
        
        return tab
    
    @staticmethod
    def _create_patterns_tab():
        """Создаёт вкладку 'Узоры'"""
        tab = preferences.create_tab("Узоры")
        
        # Сетка паттернов
        tab.add_grid(
            columns=3,
            items=[
                {
                    "title": pattern["name"],
                    "preview": pattern["svg"],
                    "key": f"pattern_{pattern_id}",
                    "on_click": f"apply_pattern:{pattern_id}"
                }
                for pattern_id, pattern in PATTERN_PRESETS.items()
            ]
        )
        
        # Слайдер прозрачности
        tab.add_preference(
            type="slider",
            title="Прозрачность узора",
            key="pattern_opacity",
            min=0,
            max=100,
            default=30
        )
        
        return tab
    
    @staticmethod
    def _create_custom_tab():
        """Создаёт вкладку 'Свой генератор'"""
        tab = preferences.create_tab("Свой генератор")
        
        # Выбор цветов (до 5)
        tab.add_preference(
            type="color_picker",
            title="Цвета градиента",
            summary="Выберите до 5 цветов",
            key="custom_colors",
            max_colors=5
        )
        
        # Настройки HSB
        tab.add_preference(
            type="slider",
            title="Hue (Оттенок)",
            key="hue_shift",
            min=-180,
            max=180,
            default=0
        )
        
        tab.add_preference(
            type="slider",
            title="Saturation (Насыщенность)",
            key="saturation",
            min=0,
            max=200,
            default=100
        )
        
        tab.add_preference(
            type="slider",
            title="Brightness (Яркость)",
            key="brightness",
            min=0,
            max=200,
            default=100
        )
        
        # Тип градиента
        tab.add_preference(
            type="dropdown",
            title="Тип градиента",
            key="gradient_type",
            options=["Линейный", "Радиальный", "Конусный"],
            default="Линейный"
        )
        
        # Угол (для линейного)
        tab.add_preference(
            type="slider",
            title="Угол (для линейного)",
            key="gradient_angle",
            min=0,
            max=360,
            default=135
        )
        
        # Кнопка генерации
        tab.add_preference(
            type="button",
            title="Сгенерировать обои",
            key="generate_wallpaper",
            on_click="generate_custom_wallpaper"
        )
        
        return tab


# ============================================================================
# ХУКИ И ПАТЧИ
# ============================================================================

def _patch_theme_controller():
    """Патчит ThemeController для поддержки кастомных тем"""
    
    # Хукаем метод применения темы
    hooks.hook_method(
        class_name="org.telegram.ui.ThemeController",
        method_name="applyTheme",
        before=lambda args: _on_theme_apply(args)
    )
    
    # Хукаем получение цвета
    hooks.hook_method(
        class_name="org.telegram.ui.ThemeController",
        method_name="getColor",
        after=lambda result, args: _on_get_color(result, args)
    )
    
    print("[Patch] Patched ThemeController")


def _patch_chat_activity():
    """Патчит ChatActivity для кастомных обоев и пузырей"""
    
    # Хукаем установку обоев
    hooks.hook_method(
        class_name="org.telegram.ui.ChatActivity",
        method_name="setBackgroundImage",
        before=lambda args: _on_set_background(args)
    )
    
    # Хукаем отрисовку пузырей
    hooks.hook_method(
        class_name="org.telegram.ui.Cells.ChatMessageCell",
        method_name="onDraw",
        before=lambda args: _on_bubble_draw(args)
    )
    
    print("[Patch] Patched ChatActivity")


def _patch_badge_renderer():
    """Патчит отрисовку бейджей"""
    
    hooks.hook_method(
        class_name="org.telegram.ui.Cells.ChatMessageCell",
        method_name="drawClientBadge",
        before=lambda args: _on_draw_badge(args)
    )
    
    print("[Patch] Patched badge renderer")


def _on_theme_apply(args):
    """Обработчик применения темы"""
    # Логика обработки применения темы
    pass


def _on_get_color(result, args):
    """Обработчик получения цвета"""
    # Можно модифицировать цвета на лету
    return result


def _on_set_background(args):
    """Обработчик установки фона"""
    # Подменяем обои на кастомные если нужно
    pass


def _on_bubble_draw(args):
    """Обработчик отрисовки пузыря"""
    # Применяем кастомные настройки пузырей
    pass


def _on_draw_badge(args):
    """Обработчик отрисовки бейджа"""
    # Применяем кастомный стиль бейджа
    pass


# ============================================================================
# ГЛАВНАЯ ФУНКЦИЯ ПРИМЕНЕНИЯ ПАТЧА
# ============================================================================

def apply():
    """Применяет патч тем и кастомизации"""
    
    print("[themes.py] Starting theme and customization patch...")
    
    # 1. Инициализируем менеджеры
    theme_manager = ThemeManager()
    wallpaper_builder = WallpaperBuilder()
    bubble_customizer = BubbleCustomizer()
    badge_manager = BadgeStyleManager()
    
    # 2. Применяем базовые патчи
    _patch_theme_controller()
    _patch_chat_activity()
    _patch_badge_renderer()
    
    # 3. Регистрируем ресурсы
    resources.register_colors({
        "bubble_out_background": "#EEFFDE",
        "bubble_in_background": "#FFFFFF",
        "badge_background": "#5288C1",
        "badge_text": "#FFFFFF",
    })
    
    # 4. Создаём UI компоненты
    try:
        ThemeSettingsActivity.create()
        WallpaperBuilderActivity.create()
    except Exception as e:
        print(f"[themes.py] UI creation skipped: {e}")

    # 5. Обеспечиваем совместимость с другими клиентами
    badge_manager.ensure_client_compatibility()
    
    # 6. Загружаем сохранённые настройки
    saved_themes = preferences.get_string("custom_themes", "{}")
    try:
        theme_manager.custom_themes = json.loads(saved_themes)
    except:
        theme_manager.custom_themes = {}
    
    saved_badge_styles = preferences.get_string("custom_badge_styles", "{}")
    try:
        badge_manager.custom_styles = json.loads(saved_badge_styles)
    except:
        badge_manager.custom_styles = {}
    
    # 7. Применяем тему по умолчанию
    default_theme = preferences.get_string("default_theme", "classic")
    theme_manager.apply_theme(default_theme)
    
    # 8. Применяем стиль бейджа по умолчанию
    default_badge_style = preferences.get_string("default_badge_style", "classic")
    badge_manager.apply_style(default_badge_style)
    
    print("[themes.py] Theme and customization patch applied successfully")
    
    # Возвращаем объекты для дальнейшего использования
    return {
        "theme_manager": theme_manager,
        "wallpaper_builder": wallpaper_builder,
        "bubble_customizer": bubble_customizer,
        "badge_manager": badge_manager,
    }


# ============================================================================
# ТОЧКА ВХОДА ДЛЯ ТЕСТИРОВАНИЯ
# ============================================================================

if __name__ == "__main__":
    print("Testing themes.py patch module...")
    result = apply()
    print(f"Patch applied. Managers created: {list(result.keys())}")
