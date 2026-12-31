package app.exteraless.appearance;

import androidx.core.graphics.ColorUtils;

import org.telegram.ui.ActionBar.Theme;

/** Shared ZetraGram color roles. Chat wallpapers and dialog-specific colors stay untouched. */
public final class ZetraGramThemeColors {
    private ZetraGramThemeColors() {}

    private static volatile boolean legacyAppearanceActive;
    private static final int[][] PALETTES = {
            {0xff2b8b53, 0xff83b58a, 0xffc4d6a5},
            {0xff28744d, 0xff70a77a, 0xffb5c99a},
            {0xff238b97, 0xff69b9b1, 0xffb2d8c8},
            {0xff6f53a3, 0xffa58ac7, 0xffd5bddb},
            {0xff3669b1, 0xff75a4d5, 0xffb9d1e8}
    };

    public static void setLegacyAppearanceActive(boolean active) { legacyAppearanceActive = active; }
    public static boolean isLegacyAppearanceActive() { return legacyAppearanceActive; }

    public static int paletteColor(int palette, int shade) {
        return PALETTES[Math.max(0, Math.min(PALETTES.length - 1, palette))]
                [Math.max(0, Math.min(2, shade))];
    }

    private static int tint(int base, int color, float amount) {
        return ColorUtils.blendARGB(base, color, amount);
    }

    private static int pageBackground(boolean dark, int palette, int style) {
        if (style == 2) return dark ? 0xff15131a : 0xfff7f5fa;
        if (style == 1) return tint(dark ? 0xff19171e : 0xfff1eef4, paletteColor(palette, 0), 0.025f);
        return tint(dark ? 0xff15131a : 0xfff5f2f8, paletteColor(palette, 0), dark ? 0.10f : 0.055f);
    }

    private static int cardSurface(boolean dark, int palette, int style) {
        if (style == 2) return dark ? 0xff191919 : 0xffffffff;
        if (style == 1) return tint(dark ? 0xff211e27 : 0xfffcfaff, paletteColor(palette, 1), 0.025f);
        return tint(dark ? 0xff201c28 : 0xfffcfaff, paletteColor(palette, 1), dark ? 0.11f : 0.065f);
    }

    private static int selectedSurface(boolean dark, int palette, int style) {
        return tint(cardSurface(dark, palette, style), paletteColor(palette, 0),
                style == 2 ? 0.10f : style == 1 ? 0.075f : 0.14f);
    }

    public static int resolve(int key, int original) {
        if (legacyAppearanceActive || !AppearanceConfig.zetraEnabled()) return original;

        final int palette = AppearanceConfig.zetraPalette();
        final int style = AppearanceConfig.zetraTheme();
        final boolean dark = Theme.isCurrentThemeDark();
        final int accent = paletteColor(palette, 0);
        final int page = pageBackground(dark, palette, style);
        final int surface = cardSurface(dark, palette, style);

        if (key == Theme.key_windowBackgroundWhite || key == Theme.key_actionBarDefault) return surface;
        if (key == Theme.key_windowBackgroundGray || key == Theme.key_graySection) return page;
        if (key == Theme.key_windowBackgroundChecked) return selectedSurface(dark, palette, style);
        if (key == Theme.key_windowBackgroundUnchecked) return surface;
        if (key == Theme.key_windowBackgroundWhiteInputField) return tint(surface, paletteColor(palette, 1), dark ? 0.10f : 0.07f);
        if (key == Theme.key_windowBackgroundWhiteInputFieldActivated) return accent;

        if (key == Theme.key_windowBackgroundWhiteBlueText
                || key == Theme.key_windowBackgroundWhiteBlueText2
                || key == Theme.key_windowBackgroundWhiteBlueText3
                || key == Theme.key_windowBackgroundWhiteBlueText4
                || key == Theme.key_windowBackgroundWhiteBlueText5
                || key == Theme.key_windowBackgroundWhiteBlueText6
                || key == Theme.key_windowBackgroundWhiteBlueText7
                || key == Theme.key_windowBackgroundWhiteGreenText
                || key == Theme.key_windowBackgroundWhiteGreenText2
                || key == Theme.key_windowBackgroundWhiteBlueButton
                || key == Theme.key_windowBackgroundWhiteBlueIcon
                || key == Theme.key_windowBackgroundWhiteValueText
                || key == Theme.key_windowBackgroundWhiteLinkText
                || key == Theme.key_windowBackgroundWhiteBlueHeader
                || key == Theme.key_switchTrackBlueChecked
                || key == Theme.key_switchTrackBlueThumbChecked
                || key == Theme.key_switchTrackChecked
                || key == Theme.key_switch2TrackChecked
                || key == Theme.key_radioBackgroundChecked
                || key == Theme.key_checkboxCheck
                || key == Theme.key_checkboxSquareCheck
                || key == Theme.key_featuredStickers_addButton
                || key == Theme.key_profile_tabSelectedLine) return accent;

        if (key == Theme.key_listSelector || key == Theme.key_settings_listSelector) {
            return ColorUtils.setAlphaComponent(paletteColor(palette, 1), dark ? 34 : 24);
        }
        return original;
    }
}
