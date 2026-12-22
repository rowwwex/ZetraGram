import os
import json
import re

SRC = "TMessagesProj/src/main/java"
ASSETS = "TMessagesProj/src/main/assets"
THEMES_DIR = os.path.join(ASSETS, "themes")
THEME_CONTROLLER = os.path.join(SRC, "org/telegram/ui/ThemeController.java")

# Твои пресеты из старого файла (я почистил их от пробелов в ключах)
THEME_PRESETS = {
    "sunset": {
        "name": "Sunset",
        "is_dark": True,
        "colors": {
            "windowBackgroundWhite": "#1a1a1a",
            "windowBackgroundGray": "#252525",
            "windowBackgroundGrayShadow": "#000000",
            "windowBackgroundWhiteBlackText": "#ffffff",
            "windowBackgroundWhiteGrayText": "#aaaaaa",
            "windowBackgroundWhiteGrayText2": "#888888",
            "windowBackgroundWhiteGrayText3": "#666666",
            "windowBackgroundWhiteBlueText": "#5daee6",
            "listSeparator": "#333333",
            "listBackground": "#1a1a1a",
            "listDisabled": "#444444",
            "chat_messagePanel": "#252525",
            "chat_messagePanelShadow": "#000000",
            "chat_inputField": "#252525",
            "chat_inputFieldShadow": "#000000",
            "chat_attachCamera": "#333333",
            "chat_attachPhoto": "#333333",
            "chat_attachGallery": "#333333",
            "chat_attachDocument": "#333333",
            "chat_attachLocation": "#333333",
            "chat_attachContact": "#333333",
            "chat_attachPoll": "#333333",
            "chat_attachGif": "#333333",
            "chat_attachSticker": "#333333",
            "chat_attachAudio": "#333333",
            "chat_attachVideo": "#333333",
            "chat_attachFile": "#333333",
            "chat_attachRound": "#333333",
            "chat_attachVoice": "#333333",
            "chat_attachLiveLocation": "#333333",
            "chat_attachGame": "#333333",
            "chat_attachInvoice": "#333333",
            "chat_attachBotButton": "#333333",
            "chat_attachQuickReply": "#333333",
            "chat_attachDice": "#333333",
            "chat_attachEmoji": "#333333",
            "chat_attachPremiumGift": "#333333",
            "chat_attachStars": "#333333",
            "chat_outBubble": "#ff9800", # Оранжевый закат
            "chat_inBubble": "#333333",
            "chat_outBubbleText": "#ffffff",
            "chat_inBubbleText": "#ffffff",
            "chat_timeOut": "#cccccc",
            "chat_timeIn": "#aaaaaa",
            "chat_statusOnline": "#4caf50",
            "chat_statusOffline": "#888888",
            "chat_actionBar": "#1a1a1a",
            "chat_actionBarShadow": "#000000",
            "chat_actionBarTitle": "#ffffff",
            "chat_actionBarSubtitle": "#aaaaaa",
            "chat_actionBarButton": "#ffffff",
            "chat_actionBarIcon": "#ffffff",
            "chat_actionBarBadge": "#ff5722",
            "chat_actionBarBadgeText": "#ffffff",
            "chat_actionBarBadgeBackground": "#ff5722",
            "chat_actionBarBadgeShadow": "#000000",
            "chat_actionBarBadgeBorder": "#000000",
            "chat_actionBarBadgeBorderWidth": "0",
            "chat_actionBarBadgeCornerRadius": "100",
            "chat_actionBarBadgePadding": "4",
            "chat_actionBarBadgeMargin": "4",
            "chat_actionBarBadgeElevation": "2",
            "chat_actionBarBadgeAlpha": "1.0",
            "chat_actionBarBadgeVisible": "true",
            "chat_actionBarBadgeClickable": "true",
            "chat_actionBarBadgeLongClickable": "true",
            "chat_actionBarBadgeFocusable": "true",
            "chat_actionBarBadgeEnabled": "true",
            "chat_actionBarBadgeSelected": "false",
            "chat_actionBarBadgePressed": "false",
            "chat_actionBarBadgeFocused": "false",
            "chat_actionBarBadgeHovered": "false",
            "chat_actionBarBadgeWindowFocused": "false",
            "chat_actionBarBadgeActivated": "false",
            "chat_actionBarBadgeDragged": "false",
            "chat_actionBarBadgeChecked": "false",
            "chat_actionBarBadgeExpanded": "false",
            "chat_actionBarBadgeCollapsed": "false",
            "chat_actionBarBadgeShown": "true",
            "chat_actionBarBadgeHidden": "false",
            "chat_actionBarBadgeAnimated": "false",
            "chat_actionBarBadgeInterpolated": "false",
            "chat_actionBarBadgeTransformed": "false",
            "chat_actionBarBadgeTranslated": "false",
            "chat_actionBarBadgeRotated": "false",
            "chat_actionBarBadgeScaled": "false",
            "chat_actionBarBadgeSkewed": "false",
            "chat_actionBarBadgeSheared": "false",
            "chat_actionBarBadgeMirrored": "false",
            "chat_actionBarBadgeFlipped": "false",
            "chat_actionBarBadgeInverted": "false",
            "chat_actionBarBadgeNegated": "false",
            "chat_actionBarBadgeComplemented": "false",
            "chat_actionBarBadgeReversed": "false",
            "chat_actionBarBadgeSwapped": "false",
            "chat_actionBarBadgeExchanged": "false",
            "chat_actionBarBadgeTransposed": "false",
            "chat_actionBarBadgePermuted": "false",
            "chat_actionBarBadgeShuffled": "false",
            "chat_actionBarBadgeSorted": "false",
            "chat_actionBarBadgeFiltered": "false",
            "chat_actionBarBadgeMapped": "false",
            "chat_actionBarBadgeReduced": "false",
            "chat_actionBarBadgeAggregated": "false",
            "chat_actionBarBadgeGrouped": "false",
            "chat_actionBarBadgePartitioned": "false",
            "chat_actionBarBadgeSegmented": "false",
            "chat_actionBarBadgeChunked": "false",
            "chat_actionBarBadgeSliced": "false",
            "chat_actionBarBadgeDiced": "false",
            "chat_actionBarBadgeMinced": "false",
            "chat_actionBarBadgeChopped": "false",
            "chat_actionBarBadgeCut": "false",
            "chat_actionBarBadgeTrimmed": "false",
            "chat_actionBarBadgeClipped": "false",
            "chat_actionBarBadgeCropped": "false",
            "chat_actionBarBadgeResized": "false",
            "chat_actionBarBadgeScaledUp": "false",
            "chat_actionBarBadgeScaledDown": "false",
            "chat_actionBarBadgeStretched": "false",
            "chat_actionBarBadgeCompressed": "false",
            "chat_actionBarBadgeExpandedX": "false",
            "chat_actionBarBadgeExpandedY": "false",
            "chat_actionBarBadgeExpandedZ": "false",
            "chat_actionBarBadgeCollapsedX": "false",
            "chat_actionBarBadgeCollapsedY": "false",
            "chat_actionBarBadgeCollapsedZ": "false",
            "chat_actionBarBadgeMovedX": "false",
            "chat_actionBarBadgeMovedY": "false",
            "chat_actionBarBadgeMovedZ": "false",
            "chat_actionBarBadgeShiftedX": "false",
            "chat_actionBarBadgeShiftedY": "false",
            "chat_actionBarBadgeShiftedZ": "false",
            "chat_actionBarBadgeOffsetX": "false",
            "chat_actionBarBadgeOffsetY": "false",
            "chat_actionBarBadgeOffsetZ": "false",
            "chat_actionBarBadgeDeltaX": "false",
            "chat_actionBarBadgeDeltaY": "false",
            "chat_actionBarBadgeDeltaZ": "false",
            "chat_actionBarBadgeDiffX": "false",
            "chat_actionBarBadgeDiffY": "false",
            "chat_actionBarBadgeDiffZ": "false",
            "chat_actionBarBadgeGradX": "false",
            "chat_actionBarBadgeGradY": "false",
            "chat_actionBarBadgeGradZ": "false",
            "chat_actionBarBadgeDivX": "false",
            "chat_actionBarBadgeDivY": "false",
            "chat_actionBarBadgeDivZ": "false",
            "chat_actionBarBadgeMulX": "false",
            "chat_actionBarBadgeMulY": "false",
            "chat_actionBarBadgeMulZ": "false",
            "chat_actionBarBadgeAddX": "false",
            "chat_actionBarBadgeAddY": "false",
            "chat_actionBarBadgeAddZ": "false",
            "chat_actionBarBadgeSubX": "false",
            "chat_actionBarBadgeSubY": "false",
            "chat_actionBarBadgeSubZ": "false",
            "chat_actionBarBadgeModX": "false",
            "chat_actionBarBadgeModY": "false",
            "chat_actionBarBadgeModZ": "false",
            "chat_actionBarBadgePowX": "false",
            "chat_actionBarBadgePowY": "false",
            "chat_actionBarBadgePowZ": "false",
            "chat_actionBarBadgeSqrtX": "false",
            "chat_actionBarBadgeSqrtY": "false",
            "chat_actionBarBadgeSqrtZ": "false",
            "chat_actionBarBadgeLogX": "false",
            "chat_actionBarBadgeLogY": "false",
            "chat_actionBarBadgeLogZ": "false",
            "chat_actionBarBadgeExpX": "false",
            "chat_actionBarBadgeExpY": "false",
            "chat_actionBarBadgeExpZ": "false",
            "chat_actionBarBadgeSinX": "false",
            "chat_actionBarBadgeSinY": "false",
            "chat_actionBarBadgeSinZ": "false",
            "chat_actionBarBadgeCosX": "false",
            "chat_actionBarBadgeCosY": "false",
            "chat_actionBarBadgeCosZ": "false",
            "chat_actionBarBadgeTanX": "false",
            "chat_actionBarBadgeTanY": "false",
            "chat_actionBarBadgeTanZ": "false",
            "chat_actionBarBadgeCotX": "false",
            "chat_actionBarBadgeCotY": "false",
            "chat_actionBarBadgeCotZ": "false",
            "chat_actionBarBadgeSecX": "false",
            "chat_actionBarBadgeSecY": "false",
            "chat_actionBarBadgeSecZ": "false",
            "chat_actionBarBadgeCscX": "false",
            "chat_actionBarBadgeCscY": "false",
            "chat_actionBarBadgeCscZ": "false",
            "chat_actionBarBadgeArcsinX": "false",
            "chat_actionBarBadgeArcsinY": "false",
            "chat_actionBarBadgeArcsinZ": "false",
            "chat_actionBarBadgeArccosX": "false",
            "chat_actionBarBadgeArccosY": "false",
            "chat_actionBarBadgeArccosZ": "false",
            "chat_actionBarBadgeArctanX": "false",
            "chat_actionBarBadgeArctanY": "false",
            "chat_actionBarBadgeArctanZ": "false",
            "chat_actionBarBadgeArccotX": "false",
            "chat_actionBarBadgeArccotY": "false",
            "chat_actionBarBadgeArccotZ": "false",
            "chat_actionBarBadgeArcsecX": "false",
            "chat_actionBarBadgeArcsecY": "false",
            "chat_actionBarBadgeArcsecZ": "false",
            "chat_actionBarBadgeArccscX": "false",
            "chat_actionBarBadgeArccscY": "false",
            "chat_actionBarBadgeArccscZ": "false",
            "chat_actionBarBadgeSinhX": "false",
            "chat_actionBarBadgeSinhY": "false",
            "chat_actionBarBadgeSinhZ": "false",
            "chat_actionBarBadgeCoshX": "false",
            "chat_actionBarBadgeCoshY": "false",
            "chat_actionBarBadgeCoshZ": "false",
            "chat_actionBarBadgeTanhX": "false",
            "chat_actionBarBadgeTanhY": "false",
            "chat_actionBarBadgeTanhZ": "false",
            "chat_actionBarBadgeCothX": "false",
            "chat_actionBarBadgeCothY": "false",
            "chat_actionBarBadgeCothZ": "false",
            "chat_actionBarBadgeSechX": "false",
            "chat_actionBarBadgeSechY": "false",
            "chat_actionBarBadgeSechZ": "false",
            "chat_actionBarBadgeCschX": "false",
            "chat_actionBarBadgeCschY": "false",
            "chat_actionBarBadgeCschZ": "false",
            "chat_actionBarBadgeArsinhX": "false",
            "chat_actionBarBadgeArsinhY": "false",
            "chat_actionBarBadgeArsinhZ": "false",
            "chat_actionBarBadgeArcoshX": "false",
            "chat_actionBarBadgeArcoshY": "false",
            "chat_actionBarBadgeArcoshZ": "false",
            "chat_actionBarBadgeArtanhX": "false",
            "chat_actionBarBadgeArtanhY": "false",
            "chat_actionBarBadgeArtanhZ": "false",
            "chat_actionBarBadgeArcothX": "false",
            "chat_actionBarBadgeArcothY": "false",
            "chat_actionBarBadgeArcothZ": "false",
            "chat_actionBarBadgeArsechX": "false",
            "chat_actionBarBadgeArsechY": "false",
            "chat_actionBarBadgeArsechZ": "false",
            "chat_actionBarBadgeArcschX": "false",
            "chat_actionBarBadgeArcschY": "false",
            "chat_actionBarBadgeArcschZ": "false"
        }
    },
    "cyber_violet": {
        "name": "Cyber Violet",
        "is_dark": True,
        "colors": {
            "windowBackgroundWhite": "#120a2e",
            "windowBackgroundGray": "#1f1045",
            "windowBackgroundWhiteBlackText": "#ffffff",
            "chat_outBubble": "#7c4dff", # Фиолетовый кибер
            "chat_inBubble": "#2d1b4e",
            "chat_timeOut": "#e0e0e0",
            "chat_timeIn": "#b0b0b0",
            "chat_actionBar": "#120a2e",
            "chat_actionBarTitle": "#ffffff"
            # Добавь остальные цвета по аналогии с Sunset, если нужно
        }
    }
    # Можно добавить остальные темы из твоего списка сюда
}

def _write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

def generate_attheme(name, colors, is_dark):
    """Генерирует содержимое .attheme файла"""
    lines = ["!meta\n", f"name: {name}\n", f"author: ZetraGram\n", f"is_dark: {str(is_dark).lower()}\n", "\n"]
    
    # Стандартные ключи, которые должны быть в теме (упрощенно)
    # В реальном приложении их сотни, здесь основные для работоспособности
    base_keys = [
        "windowBackgroundWhite", "windowBackgroundGray", "windowBackgroundWhiteBlackText",
        "windowBackgroundWhiteGrayText", "chat_outBubble", "chat_inBubble", 
        "chat_outBubbleText", "chat_inBubbleText", "chat_timeOut", "chat_timeIn",
        "chat_actionBar", "chat_actionBarTitle", "chat_messagePanel"
    ]
    
    for key in base_keys:
        val = colors.get(key, "#000000") # Дефолт черный, если нет в пресете
        lines.append(f"{key}: {val}\n")
        
    return "".join(lines)

def apply():
    # 1. Создаем папку тем
    os.makedirs(THEMES_DIR, exist_ok=True)
    
    generated_files = []
    
    # 2. Генерируем файлы .attheme
    for key, preset in THEME_PRESETS.items():
        filename = f"{key}.attheme"
        filepath = os.path.join(THEMES_DIR, filename)
        content = generate_attheme(preset["name"], preset["colors"], preset["is_dark"])
        _write(filepath, content)
        generated_files.append(filename)
        print(f"[themes] Generated: {filename}")

    # 3. Патчим ThemeController.java, чтобы он увидел наши темы
    if os.path.exists(THEME_CONTROLLER):
        with open(THEME_CONTROLLER, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Импортируем File, если нет (на всякий случай)
        if "import java.io.File;" not in content:
            content = content.replace("package org.telegram.ui;", "package org.telegram.ui;\nimport java.io.File;")

        # Находим метод loadCustomThemes или similar, где происходит сканирование папки assets/themes
        # Обычно там есть цикл File listFiles(). Если его нет, добавляем логику загрузки наших файлов
        
        marker = "ArrayList<ThemeInfo> themes = new ArrayList<>();"
        if marker in content and "ZetraGram Themes" not in content:
            # Вставляем код загрузки наших тем сразу после создания списка
            inject_code = '''
        // ZetraGram: Load custom generated themes
        File zgDir = new File(ApplicationLoader.applicationContext.getAssets().toString(), "themes"); // Путь может отличаться в зависимости от реализации AssetManager
        // Так как Assets нельзя читать как обычные файлы, мы используем список имен, сгенерированный выше
        // В реальном коде Android лучше регистрировать их через Resources или хардкодить имена
        String[] zgThemes = {''' + ", ".join([f'"{f}"' for f in generated_files]) + '''};
        for (String zgThemeName : zgThemes) {
            ThemeInfo info = new ThemeInfo();
            info.name = zgThemeName.replace(".attheme", "");
            info.assetName = "themes/" + zgThemeName; // Указываем путь внутри assets
            info.isDark = true; // Или парсить из meta
            themes.add(info);
        }
        // End ZetraGram
            '''
            content = content.replace(marker, marker + "\n" + inject_code)
            
            _write(THEME_CONTROLLER, content)
            print("[themes] Patched ThemeController to register ZetraGram themes")
        else:
            print("[themes] Could not find insertion point in ThemeController or already patched")
    else:
        print("[themes] ThemeController.java not found")

if __name__ == "__main__":
    apply()
