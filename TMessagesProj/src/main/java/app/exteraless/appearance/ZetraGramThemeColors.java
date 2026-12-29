package app.exteraless.appearance;

import org.telegram.ui.ActionBar.Theme;

/** ZetraGram color roles for ordinary app surfaces and controls. */
public final class ZetraGramThemeColors {
    private ZetraGramThemeColors() {}

    public static int resolve(int key, int original) {
        final int palette = AppearanceConfig.zetraPalette();
        final int theme = AppearanceConfig.zetraTheme();
        final boolean dark = Theme.isCurrentThemeDark();
        final int accent;
        switch (palette) {
            case 1: accent = 0xff28744d; break;
            case 2: accent = 0xff238b97; break;
            case 3: accent = 0xff6f53a3; break;
            case 4: accent = 0xff3669b1; break;
            default: accent = dark ? 0xff2a744c : 0xff2b8b53; break;
        }
        if (key == Theme.key_windowBackgroundWhite || key == Theme.key_dialogBackground || key == Theme.key_actionBarDefault) {
            if (theme == 0) return dark ? 0xff1b2420 : 0xfff7faf6;
            if (theme == 1) return dark ? 0xff202522 : 0xfff0f2ef;
            return dark ? 0xff191919 : 0xfffafafa;
        }
        if (key == Theme.key_windowBackgroundGray || key == Theme.key_dialogBackgroundGray) {
            if (theme == 0) return dark ? 0xff151d19 : 0xffedf2ed;
            if (theme == 1) return dark ? 0xff191e1b : 0xffe8ebe7;
            return dark ? 0xff121212 : 0xfff2f2f2;
        }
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
