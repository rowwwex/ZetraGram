package app.exteraless.appearance;

import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.RadialGradient;
import android.graphics.Rect;
import android.graphics.Shader;
import android.graphics.drawable.Drawable;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.core.graphics.ColorUtils;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.ui.ActionBar.Theme;

import java.util.WeakHashMap;

/** Soft organic color bloom, clipped to the upper area of the primary chat list. */
public final class ZetraGramGradientDrawable extends Drawable {
    private static final WeakHashMap<ZetraGramGradientDrawable, Boolean> activeDrawables = new WeakHashMap<>();
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private int alpha = 255;

    public ZetraGramGradientDrawable() {
        synchronized (activeDrawables) { activeDrawables.put(this, Boolean.TRUE); }
    }

    public static void invalidateCurrent() {
        synchronized (activeDrawables) {
            for (ZetraGramGradientDrawable drawable : activeDrawables.keySet()) {
                if (drawable != null) drawable.invalidateSelf();
            }
        }
    }

    private int[] paletteColors() {
        int palette = AppearanceConfig.zetraPalette();
        return new int[] {
                ZetraGramThemeColors.paletteColor(palette, 0),
                ZetraGramThemeColors.paletteColor(palette, 1),
                ZetraGramThemeColors.paletteColor(palette, 2)
        };
    }

    @Override
    public void draw(@NonNull Canvas canvas) {
        if (!AppearanceConfig.zetraEnabled() || !AppearanceConfig.zetraGradientEnabled()) return;
        Rect bounds = getBounds();
        if (bounds.isEmpty()) return;

        int[] colors = paletteColors();
        int topHeight = Math.min(bounds.height(), AndroidUtilities.dp(360));
        int left = bounds.left, top = bounds.top, width = bounds.width();
        canvas.save();
        canvas.clipRect(left, top, bounds.right, top + topHeight);

        int style = AppearanceConfig.zetraTheme();
        int blobAlpha = (Theme.isCurrentThemeDark() ? 48 : 32)
                + (style == 0 ? 0 : style == 1 ? -10 : -22);
        int strong = ColorUtils.setAlphaComponent(colors[0], blobAlpha * alpha / 255);
        int medium = ColorUtils.setAlphaComponent(colors[1], (blobAlpha / 2) * alpha / 255);
        int clear = ColorUtils.setAlphaComponent(colors[0], 0);

        paint.setShader(new RadialGradient(left + width * 0.10f, top + AndroidUtilities.dp(36),
                width * 0.72f, new int[]{strong, medium, clear},
                new float[]{0f, 0.48f, 1f}, Shader.TileMode.CLAMP));
        canvas.drawRect(left, top, bounds.right, top + topHeight, paint);

        paint.setShader(new RadialGradient(left + width * 0.92f, top + AndroidUtilities.dp(142),
                width * 0.62f, new int[]{ColorUtils.setAlphaComponent(colors[1], blobAlpha * alpha / 255), clear},
                new float[]{0f, 1f}, Shader.TileMode.CLAMP));
        canvas.drawRect(left, top, bounds.right, top + topHeight, paint);

        paint.setShader(new RadialGradient(left + width * 0.68f, top + AndroidUtilities.dp(258),
                width * 0.38f, new int[]{ColorUtils.setAlphaComponent(colors[2], (blobAlpha / 2) * alpha / 255), clear},
                new float[]{0f, 1f}, Shader.TileMode.CLAMP));
        canvas.drawRect(left, top, bounds.right, top + topHeight, paint);

        paint.setShader(null);
        canvas.restore();
    }

    @Override public void setAlpha(int value) { alpha = value; invalidateSelf(); }
    @Override public void setColorFilter(@Nullable ColorFilter colorFilter) { paint.setColorFilter(colorFilter); invalidateSelf(); }
    @Override public int getOpacity() { return android.graphics.PixelFormat.TRANSLUCENT; }
}
