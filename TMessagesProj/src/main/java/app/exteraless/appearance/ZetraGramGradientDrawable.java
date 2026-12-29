package app.exteraless.appearance;

import android.graphics.Canvas;
import android.graphics.Color;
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

/**
 * Subtle organic ZetraGram gradient, limited to the upper area of the dialogs screen.
 * It is drawn behind the list, never over chat rows or controls.
 */
public final class ZetraGramGradientDrawable extends Drawable {
    private static final WeakHashMap<ZetraGramGradientDrawable, Boolean> activeDrawables = new WeakHashMap<>();
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private int alpha = 255;

    public ZetraGramGradientDrawable() {
        synchronized (activeDrawables) {
            activeDrawables.put(this, Boolean.TRUE);
        }
    }

    public static void invalidateCurrent() {
        synchronized (activeDrawables) {
            for (ZetraGramGradientDrawable drawable : activeDrawables.keySet()) {
                if (drawable != null) drawable.invalidateSelf();
            }
        }
    }

    private int paletteColor() {
        switch (AppearanceConfig.zetraPalette()) {
            case 1: return Color.rgb(38, 116, 77);
            case 2: return Color.rgb(35, 139, 151);
            case 3: return Color.rgb(111, 83, 163);
            case 4: return Color.rgb(54, 105, 177);
            // The default ZetraGram system palette stays green in both theme modes;
            // it must not inherit Telegram's blue link/value accent.
            default: return Theme.isCurrentThemeDark()
                    ? Color.rgb(42, 116, 76)
                    : Color.rgb(43, 139, 83);
        }
    }

    @Override
    public void draw(@NonNull Canvas canvas) {
        if (!AppearanceConfig.zetraGradientEnabled()) return;
        Rect bounds = getBounds();
        if (bounds.isEmpty()) return;

        int color = paletteColor();
        int topHeight = Math.min(bounds.height(), AndroidUtilities.dp(360));
        int left = bounds.left;
        int top = bounds.top;
        int width = bounds.width();

        canvas.save();
        canvas.clipRect(left, top, bounds.right, top + topHeight);

        int blobAlpha = (Theme.isCurrentThemeDark() ? 48 : 32) + (AppearanceConfig.zetraTheme() == 0 ? 0 : AppearanceConfig.zetraTheme() == 1 ? -10 : -22);
        int strong = ColorUtils.setAlphaComponent(color, blobAlpha * alpha / 255);
        int medium = ColorUtils.setAlphaComponent(color, (blobAlpha / 2) * alpha / 255);
        int clear = ColorUtils.setAlphaComponent(color, 0);

        paint.setShader(new RadialGradient(
                left + width * 0.10f, top + AndroidUtilities.dp(36),
                width * 0.72f, new int[]{strong, medium, clear},
                new float[]{0f, 0.48f, 1f}, Shader.TileMode.CLAMP));
        canvas.drawRect(left, top, bounds.right, top + topHeight, paint);

        paint.setShader(new RadialGradient(
                left + width * 0.92f, top + AndroidUtilities.dp(142),
                width * 0.62f, new int[]{medium, clear},
                new float[]{0f, 1f}, Shader.TileMode.CLAMP));
        canvas.drawRect(left, top, bounds.right, top + topHeight, paint);

        paint.setShader(new RadialGradient(
                left + width * 0.68f, top + AndroidUtilities.dp(258),
                width * 0.38f, new int[]{medium, clear},
                new float[]{0f, 1f}, Shader.TileMode.CLAMP));
        canvas.drawRect(left, top, bounds.right, top + topHeight, paint);

        paint.setShader(null);
        canvas.restore();
    }

    @Override
    public void setAlpha(int value) {
        alpha = value;
        invalidateSelf();
    }

    @Override
    public void setColorFilter(@Nullable ColorFilter colorFilter) {
        paint.setColorFilter(colorFilter);
        invalidateSelf();
    }

    @Override
    public int getOpacity() {
        return android.graphics.PixelFormat.TRANSLUCENT;
    }
}
