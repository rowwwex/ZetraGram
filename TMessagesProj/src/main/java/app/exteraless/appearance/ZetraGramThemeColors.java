package app.exteraless.appearance;

import org.telegram.ui.ActionBar.Theme;

/**
 * Shared ZetraGram color roles for ordinary app surfaces and controls.
 * Dialog surfaces and dedicated media/wallpaper colors are intentionally left untouched.
 */
public final class ZetraGramThemeColors {
    private ZetraGramThemeColors() {}

    private static volatile boolean legacyAppearanceActive;

    public static void setLegacyAppearanceActive(boolean active) {
        legacyAppearanceActive = active;
    }

    public static boolean isLegacyAppearanceActive() {
        return legacyAppearanceActive;
    }

    private static final int[][] PALETTES = {
            {0xff2b8b53, 0xff83b58a, 0xffc4d6a5},
            {0xff28744d, 0xff70a77a, 0xffb5c99a},
            {0xff238b97, 0xff69b9b1, 0xffb2d8c8},
            {0xff6f53a3, 0xffa58ac7, 0xffd5bddb},
            {0xff3669b1, 0xff75a4d5, 0xffb9d1e8}
    };

    public static int paletteColor(int palette, int shade) {
        return PALETTES[Math.max(0, Math.min(PALETTES.length - 1, palette))]
                [Math.max(0, Math.min(2, shade))];
    }

    public static int resolve(int key, int original) {
        if (legacyAppearanceActive) return original;

        final int palette = AppearanceConfig.zetraPalette();
        final int theme = AppearanceConfig.zetraTheme();
        final boolean dark = Theme.isCurrentThemeDark();
        final int accent = paletteColor(palette, 0);

        // Ordinary app surfaces. Dialog backgrounds are deliberately not overridden.
        if (key == Theme.key_windowBackgroundWhite) {
            if (theme == 0) return dark ? 0xff1b2420 : 0xfff7faf6;
            if (theme == 1) return dark ? 0xff202522 : 0xfff0f2ef;
            return dark ? 0xff191919 : 0xfffafafa;
        }
        if (key == Theme.key_windowBackgroundGray) {
            if (theme == 0) return dark ? 0xff151d19 : 0xffedf2ed;
            if (theme == 1) return dark ? 0xff191e1b : 0xffe8ebe7;
            return dark ? 0xff121212 : 0xfff2f2f2;
        }

        // Accent roles used by ordinary controls, links and selected states.
        if (key == Theme.key_windowBackgroundWhiteBlueText
                || key == Theme.key_windowBackgroundWhiteBlueText2
                || key == Theme.key_windowBackgroundWhiteBlueText3
                || key == Theme.key_windowBackgroundWhiteBlueText4
                || key == Theme.key_windowBackgroundWhiteBlueText5
                || key == Theme.key_windowBackgroundWhiteBlueText6
                || key == Theme.key_windowBackgroundWhiteBlueText7
                || key == Theme.key_windowBackgroundWhiteBlueButton
                || key == Theme.key_windowBackgroundWhiteBlueIcon
                || key == Theme.key_windowBackgroundWhiteValueText
                || key == Theme.key_windowBackgroundWhiteLinkText
                || key == Theme.key_switchTrackBlueChecked
                || key == Theme.key_switchTrackBlueThumbChecked
                || key == Theme.key_switch2TrackChecked
                || key == Theme.key_radioBackgroundChecked
                || key == Theme.key_checkboxCheck
                || key == Theme.key_checkboxSquareCheck
                || key == Theme.key_featuredStickers_addButton) {
            return accent;
        }
        return original;
    }
}
