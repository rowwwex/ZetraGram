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

    private int[] paletteColors() {
        switch (AppearanceConfig.zetraPalette()) {
            case 1: return new int[]{0xff28744d, 0xff70a77a, 0xffb5c99a};
            case 2: return new int[]{0xff238b97, 0xff69b9b1, 0xffb2d8c8};
            case 3: return new int[]{0xff6f53a3, 0xffa58ac7, 0xffd5bddb};
            case 4: return new int[]{0xff3669b1, 0xff75a4d5, 0xffb9d1e8};
            default: return Theme.isCurrentThemeDark() ? new int[]{0xff2a744c, 0xff659b70, 0xffa7bd8c} : new int[]{0xff2b8b53, 0xff83b58a, 0xffc4d6a5};
        }
    }

    @Override
    public void draw(@NonNull Canvas canvas) {
        if (!AppearanceConfig.zetraGradientEnabled()) return;
        Rect bounds = getBounds();
        if (bounds.isEmpty()) return;

        int[] colors = paletteColors();
        int color = colors[0];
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
                width * 0.62f, new int[]{ColorUtils.setAlphaComponent(colors[1], blobAlpha * alpha / 255), clear},
                new float[]{0f, 1f}, Shader.TileMode.CLAMP));
        canvas.drawRect(left, top, bounds.right, top + topHeight, paint);

        paint.setShader(new RadialGradient(
                left + width * 0.68f, top + AndroidUtilities.dp(258),
                width * 0.38f, new int[]{ColorUtils.setAlphaComponent(colors[2], (blobAlpha / 2) * alpha / 255), clear},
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
