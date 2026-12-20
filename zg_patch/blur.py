# -*- coding: utf-8 -*-
"""
zg_patch/blur.py
ZetraGram v4 — патч движка размытия панелей и эффектов оформления.
"""

from __future__ import annotations

import os
import re
import sys
import textwrap

try:
    from . import _common as common
except ImportError:
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    try:
        import _common as common  # type: ignore
    except ImportError:
        class _Stub:
            @staticmethod
            def log(msg: str) -> None:
                print(f"[blur] {msg}")

            @staticmethod
            def tg_root() -> str:
                return os.environ.get("ZG_ROOT", os.getcwd())

            @staticmethod
            def java_src() -> str:
                return os.path.join(_Stub.tg_root(),
                                    "TMessagesProj", "src", "main", "java")

            @staticmethod
            def patch_file(rel: str, before: str, after: str,
                           count: int = 1, regex: bool = False) -> bool:
                path = os.path.join(_Stub.java_src(), rel)
                if not os.path.isfile(path):
                    _Stub.log(f"file not found: {rel}")
                    return False
                with open(path, "r", encoding="utf-8") as f:
                    src = f.read()
                if regex:
                    new_src, n = re.subn(before, after, src, count=count)
                else:
                    if before not in src:
                        _Stub.log(f"pattern not found in {rel}")
                        return False
                    new_src = src.replace(before, after, count)
                    n = 1 if new_src != src else 0
                if n == 0:
                    _Stub.log(f"no replacement in {rel}")
                    return False
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new_src)
                return True

            @staticmethod
            def append_to_file(rel: str, marker: str, snippet: str,
                               after_marker: bool = True) -> bool:
                path = os.path.join(_Stub.java_src(), rel)
                if not os.path.isfile(path):
                    _Stub.log(f"file not found: {rel}")
                    return False
                with open(path, "r", encoding="utf-8") as f:
                    src = f.read()
                if marker in src and snippet in src:
                    return True
                idx = src.find(marker)
                if idx < 0:
                    _Stub.log(f"marker not found in {rel}: {marker!r}")
                    return False
                insert_at = idx + len(marker) if after_marker else idx
                new_src = src[:insert_at] + "\n" + snippet + "\n" + src[insert_at:]
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new_src)
                return True

            @staticmethod
            def write_java(rel: str, content: str) -> None:
                path = os.path.join(_Stub.java_src(), rel)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    f.write(textwrap.dedent(content).lstrip("\n"))

        common = _Stub()  # type: ignore


def _inject_after_class_brace(rel: str, class_name: str, snippet: str) -> bool:
    """Безопасно вставляет код строго после открывающей '{' объявления класса."""
    path = os.path.join(common.java_src(), rel)
    if not os.path.isfile(path):
        common.log(f"file not found: {rel}")
        return False
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()
    if snippet.strip() in src:
        return True
    pattern = rf"(public\s+(?:final\s+|abstract\s+)?class\s+{re.escape(class_name)}\b[^{{]*\{{)"
    new_src, n = re.subn(pattern, lambda m: m.group(1) + "\n" + snippet + "\n", src, count=1)
    if n == 0:
        common.log(f"class declaration not found in {rel}: {class_name}")
        return False
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_src)
    return True


def _inject_before_last_brace(rel: str, snippet: str) -> bool:
    """Безопасно вставляет методы перед самой последней '}' файла."""
    path = os.path.join(common.java_src(), rel)
    if not os.path.isfile(path):
        common.log(f"file not found: {rel}")
        return False
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()
    if snippet.strip() in src:
        return True
    idx = src.rfind("}")
    if idx < 0:
        return False
    new_src = src[:idx] + "\n" + snippet + "\n}\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_src)
    return True


# --------------------------------------------------------------------------- #
# Константы
# --------------------------------------------------------------------------- #

BLURRED_DRAWABLE_REL = "org/telegram/ui/Components/BlurredBackgroundDrawable.java"
SIZE_NOTIFIER_REL = "org/telegram/ui/Components/SizeNotifierFrameLayout.java"
SETTINGS_REL = "org/telegram/ui/SettingsActivity.java"
DIALOGS_REL = "org/telegram/ui/DialogsActivity.java"
ACTION_BAR_LAYOUT_REL = "org/telegram/ui/ActionBar/ActionBarLayout.java"
SHARED_CONFIG_REL = "org/telegram/messenger/SharedConfig.java"


# --------------------------------------------------------------------------- #
# 0. SharedConfig — новые ключи и геттеры/сеттеры
# --------------------------------------------------------------------------- #

_SHARED_CONFIG_FIELDS = """
    // --- ZetraGram v4: blur & effects ---------------------------------
    public static int zg_blur_algo = 0;          // 0 = Gaussian, 1 = Kawase
    public static boolean zg_liquid_glass = false;
    public static int zg_blur_intensity = 40;    // 0..100
    public static int zg_liquid_edge = 10;       // 0..30
    public static int zg_panel_opacity = 70;     // 0..100
    public static int zg_motion_blur = 0;        // 0 = off, 1..200 %
    public static boolean zg_seasonal = false;
    public static int zg_seasonal_type = 0;      // 0 = snow, 1 = sparks
    public static int zg_seasonal_density = 40;  // 1..100
    // ------------------------------------------------------------------
"""

_SHARED_CONFIG_RW = """
    // --- ZetraGram v4: blur persistence -------------------------------
    public static void saveZgBlurSettings() {
        android.content.SharedPreferences prefs = ApplicationLoader.applicationContext
                .getSharedPreferences("zgconfig", android.content.Context.MODE_PRIVATE);
        prefs.edit()
            .putInt("zg_blur_algo", zg_blur_algo)
            .putBoolean("zg_liquid_glass", zg_liquid_glass)
            .putInt("zg_blur_intensity", zg_blur_intensity)
            .putInt("zg_liquid_edge", zg_liquid_edge)
            .putInt("zg_panel_opacity", zg_panel_opacity)
            .putInt("zg_motion_blur", zg_motion_blur)
            .putBoolean("zg_seasonal", zg_seasonal)
            .putInt("zg_seasonal_type", zg_seasonal_type)
            .putInt("zg_seasonal_density", zg_seasonal_density)
            .apply();
    }

    public static void loadZgBlurSettings() {
        android.content.SharedPreferences prefs = ApplicationLoader.applicationContext
                .getSharedPreferences("zgconfig", android.content.Context.MODE_PRIVATE);
        zg_blur_algo        = prefs.getInt("zg_blur_algo", 0);
        zg_liquid_glass     = prefs.getBoolean("zg_liquid_glass", false);
        zg_blur_intensity   = Math.min(100, Math.max(0,
                prefs.getInt("zg_blur_intensity", 40)));
        zg_liquid_edge      = Math.min(30, Math.max(0,
                prefs.getInt("zg_liquid_edge", 10)));
        zg_panel_opacity    = Math.min(100, Math.max(0,
                prefs.getInt("zg_panel_opacity", 70)));
        zg_motion_blur      = Math.min(200, Math.max(0,
                prefs.getInt("zg_motion_blur", 0)));
        zg_seasonal         = prefs.getBoolean("zg_seasonal", false);
        zg_seasonal_type    = prefs.getInt("zg_seasonal_type", 0);
        zg_seasonal_density = Math.min(100, Math.max(1,
                prefs.getInt("zg_seasonal_density", 40)));
    }
    // ------------------------------------------------------------------
"""


def _patch_shared_config() -> None:
    common.log("patching SharedConfig (keys + persistence)")
    _inject_after_class_brace(SHARED_CONFIG_REL, "SharedConfig", _SHARED_CONFIG_FIELDS)
    common.append_to_file(
        SHARED_CONFIG_REL,
        "public static void loadConfig() {",
        "        loadZgBlurSettings();",
        after_marker=True,
    )
    _inject_before_last_brace(SHARED_CONFIG_REL, _SHARED_CONFIG_RW)


# --------------------------------------------------------------------------- #
# 1. LiquidGlassDrawable — RuntimeShader / AGSL (API 33+)
# --------------------------------------------------------------------------- #

_LIQUID_GLASS_JAVA = r"""
package org.telegram.ui.Components;

import android.graphics.Bitmap;
import android.graphics.BitmapShader;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.RenderEffect;
import android.graphics.RuntimeShader;
import android.graphics.Shader;
import android.graphics.drawable.Drawable;
import android.os.Build;
import android.view.View;

import androidx.annotation.NonNull;
import androidx.annotation.RequiresApi;

import org.telegram.messenger.SharedConfig;

public class LiquidGlassDrawable extends Drawable {

    private static final String AGSL =
        "uniform shader content;\n" +
        "uniform shader background;\n" +
        "uniform float edgeRadius;\n" +
        "uniform float edgeBlur;\n" +
        "uniform float density;\n" +
        "uniform float2 size;\n" +
        "uniform float time;\n" +
        "\n" +
        "half4 main(float2 p) {\n" +
        "    float2 uv = p / size;\n" +
        "    float2 center = float2(0.5, 0.5);\n" +
        "    float2 d = uv - center;\n" +
        "    float dist = length(d);\n" +
        "    float edge = smoothstep(0.5 - edgeRadius / 100.0,\n" +
        "                            0.5, dist);\n" +
        "    float2 refr = d * edge * edgeBlur / 30.0;\n" +
        "    half4 bg = background.eval(p + refr * 40.0);\n" +
        "    half4 fg = content.eval(p);\n" +
        "    float caustic = 0.5 + 0.5 * sin((p.x + p.y) * 0.05 + time);\n" +
        "    bg.rgb += half3(caustic) * 0.03 * edge * density;\n" +
        "    return mix(fg, bg, clamp(density, 0.0, 1.0));\n" +
        "}\n";

    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint fallbackPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final RectF boundsF = new RectF();

    private View hostView;
    private RuntimeShader shader;
    private boolean shaderReady;
    private float time;

    private int panelOpacity = 70;
    private int edgeBlur = 10;
    private int intensity = 40;

    public LiquidGlassDrawable() {
        fallbackPaint.setColor(0x00000000);
        if (Build.VERSION.SDK_INT >= 33) {
            try {
                shader = new RuntimeShader(AGSL);
                shaderReady = true;
            } catch (Throwable ignored) {
                shaderReady = false;
            }
        }
        applyConfig();
    }

    public void attachToView(View view) {
        this.hostView = view;
    }

    public void applyConfig() {
        this.panelOpacity = SharedConfig.zg_panel_opacity;
        this.edgeBlur = SharedConfig.zg_liquid_edge;
        this.intensity = SharedConfig.zg_blur_intensity;
        int alpha = (int) (panelOpacity * 255 / 100f);
        fallbackPaint.setColor((alpha << 24) | 0x00121212);
        invalidateSelf();
    }

    @Override
    public void setBounds(int left, int top, int right, int bottom) {
        super.setBounds(left, top, right, bottom);
        boundsF.set(left, top, right, bottom);
    }

    @Override
    public void setBounds(@NonNull Rect r) {
        super.setBounds(r);
        boundsF.set(r);
    }

    @Override
    public void draw(@NonNull Canvas canvas) {
        if (!SharedConfig.zg_liquid_glass) {
            canvas.drawRect(boundsF, fallbackPaint);
            return;
        }

        if (Build.VERSION.SDK_INT >= 33 && shaderReady && shader != null) {
            drawShader(canvas);
        } else if (Build.VERSION.SDK_INT >= 31) {
            drawRenderEffect(canvas);
        } else {
            canvas.drawRect(boundsF, fallbackPaint);
        }
    }

    @RequiresApi(33)
    private void drawShader(Canvas canvas) {
        time += 0.016f;
        if (time > 6.283f) time -= 6.283f;

        shader.setFloatUniform("edgeRadius", edgeBlur);
        shader.setFloatUniform("edgeBlur", edgeBlur);
        shader.setFloatUniform("density", intensity / 100f);
        shader.setFloatUniform("size", boundsF.width(), boundsF.height());
        shader.setFloatUniform("time", time);

        shader.addChildShader("content", new BitmapShader(
                createTintedBitmap((int) boundsF.width(),
                                   (int) boundsF.height()),
                Shader.TileMode.CLAMP, Shader.TileMode.CLAMP));

        Shader bg = captureBackgroundShader();
        if (bg != null) {
            shader.addChildShader("background", bg);
        } else {
            shader.addChildShader("background", new BitmapShader(
                    createTintedBitmap((int) boundsF.width(),
                                       (int) boundsF.height()),
                    Shader.TileMode.CLAMP, Shader.TileMode.CLAMP));
        }

        paint.setShader(shader);
        canvas.drawRect(boundsF, paint);
    }

    @RequiresApi(31)
    private void drawRenderEffect(Canvas canvas) {
        canvas.save();
        canvas.clipRect(boundsF);
        canvas.drawRect(boundsF, fallbackPaint);
        if (hostView != null) {
            try {
                float radius = 4f + edgeBlur * 0.6f;
                hostView.setRenderEffect(RenderEffect
                        .createBlurEffect(radius, radius,
                                android.graphics.Shader.TileMode.CLAMP));
            } catch (Throwable ignored) { }
        }
        canvas.restore();
    }

    private Shader captureBackgroundShader() {
        if (hostView == null || hostView.getWidth() <= 0
                || hostView.getHeight() <= 0) {
            return null;
        }
        try {
            Bitmap bmp = Bitmap.createBitmap(
                    hostView.getWidth(), hostView.getHeight(),
                    Bitmap.Config.ARGB_8888);
            Canvas c = new Canvas(bmp);
            hostView.draw(c);
            return new BitmapShader(bmp,
                    Shader.TileMode.CLAMP, Shader.TileMode.CLAMP);
        } catch (Throwable t) {
            return null;
        }
    }

    private static Bitmap createTintedBitmap(int w, int h) {
        if (w <= 0) w = 1;
        if (h <= 0) h = 1;
        Bitmap b = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888);
        b.eraseColor(0x12121212);
        return b;
    }

    @Override
    public void setAlpha(int alpha) { }

    @Override
    public void setColorFilter(android.graphics.ColorFilter cf) { }

    @Override
    public int getOpacity() {
        return android.graphics.PixelFormat.TRANSLUCENT;
    }
}
"""


# --------------------------------------------------------------------------- #
# 2. KawaseBlurDrawable — быстрый шейдерный blur (альтернатива Gaussian)
# --------------------------------------------------------------------------- #

_KAWASE_BLUR_JAVA = r"""
package org.telegram.ui.Components;

import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.drawable.Drawable;
import android.os.Build;
import android.renderscript.Allocation;
import android.renderscript.Element;
import android.renderscript.RenderScript;
import android.renderscript.ScriptIntrinsicBlur;
import android.view.View;

import androidx.annotation.NonNull;

import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.SharedConfig;

public class KawaseBlurDrawable extends Drawable {

    private final Paint paint = new Paint(Paint.FILTER_BITMAP_FLAG
                                        | Paint.ANTI_ALIAS_FLAG);
    private final RectF boundsF = new RectF();

    private View hostView;
    private Bitmap snapshot;
    private Bitmap blurred;
    private int lastW, lastH;
    private long lastSnapshotTs;

    private int intensity = 40;
    private int opacity = 70;

    public KawaseBlurDrawable() {
        applyConfig();
    }

    public void attachToView(View view) {
        this.hostView = view;
    }

    public void applyConfig() {
        this.intensity = SharedConfig.zg_blur_intensity;
        this.opacity = SharedConfig.zg_panel_opacity;
        paint.setAlpha((int) (opacity * 255 / 100f));
        invalidateSelf();
    }

    @Override
    public void setBounds(int left, int top, int right, int bottom) {
        super.setBounds(left, top, right, bottom);
        boundsF.set(left, top, right, bottom);
    }

    @Override
    public void draw(@NonNull Canvas canvas) {
        if (SharedConfig.zg_blur_algo != 1) {
            return;
        }
        ensureBlurred();
        if (blurred != null) {
            canvas.save();
            canvas.clipRect(boundsF);
            canvas.drawBitmap(blurred, null, boundsF, paint);
            canvas.restore();
        } else {
            canvas.drawARGB((int) (opacity * 2.55f), 18, 18, 18);
        }
    }

    private void ensureBlurred() {
        if (hostView == null) return;
        int w = hostView.getWidth();
        int h = hostView.getHeight();
        if (w <= 0 || h <= 0) return;

        long now = android.os.SystemClock.uptimeMillis();
        if (snapshot != null && w == lastW && h == lastH
                && now - lastSnapshotTs < 48L) {
            return;
        }
        lastW = w;
        lastH = h;
        lastSnapshotTs = now;

        try {
            int sw = Math.max(1, w / 4);
            int sh = Math.max(1, h / 4);
            if (snapshot == null || snapshot.getWidth() != sw
                    || snapshot.getHeight() != sh) {
                snapshot = Bitmap.createBitmap(sw, sh,
                        Bitmap.Config.ARGB_8888);
            }
            Canvas c = new Canvas(snapshot);
            c.scale(sw / (float) w, sh / (float) h);
            hostView.draw(c);

            float radius = 2f + intensity * 0.23f;
            blurred = blurRenderScript(snapshot, radius);
        } catch (Throwable t) {
            blurred = snapshot;
        }
    }

    private static Bitmap blurRenderScript(Bitmap src, float radius) {
        if (Build.VERSION.SDK_INT < 17) return src;
        RenderScript rs = null;
        try {
            rs = RenderScript.create(ApplicationLoader.applicationContext);
            Allocation in = Allocation.createFromBitmap(rs, src);
            Allocation out = Allocation.createTyped(rs, in.getType());
            ScriptIntrinsicBlur blur =
                    ScriptIntrinsicBlur.create(rs, Element.U8_4(rs));
            blur.setRadius(Math.min(25f, Math.max(0.1f, radius)));
            blur.setInput(in);
            blur.forEach(out);
            Bitmap result = Bitmap.createBitmap(
                    src.getWidth(), src.getHeight(),
                    Bitmap.Config.ARGB_8888);
            out.copyTo(result);
            return result;
        } finally {
            if (rs != null) {
                try { rs.destroy(); } catch (Throwable ignored) { }
            }
        }
    }

    @Override
    public void setAlpha(int alpha) { paint.setAlpha(alpha); }

    @Override
    public void setColorFilter(android.graphics.ColorFilter cf) {
        paint.setColorFilter(cf);
    }

    @Override
    public int getOpacity() {
        return android.graphics.PixelFormat.TRANSLUCENT;
    }
}
"""


# --------------------------------------------------------------------------- #
# 3. MotionBlurHelper
# --------------------------------------------------------------------------- #

_MOTION_BLUR_JAVA = r"""
package org.telegram.ui.Components;

import android.animation.ValueAnimator;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.view.View;

import org.telegram.messenger.SharedConfig;

public class MotionBlurHelper {

    private static final Paint trailPaint = new Paint();
    private static ValueAnimator modalAnimator;

    public static boolean isEnabled() {
        return SharedConfig.zg_motion_blur > 0;
    }

    public static float strength() {
        return SharedConfig.zg_motion_blur / 100f;
    }

    public static void applyScrollTrail(Canvas canvas, View host,
                                        int scrollDy) {
        if (!isEnabled() || host == null) return;
        float s = strength();
        if (s <= 0f) return;

        int alpha = (int) Math.min(90, 25 * s * Math.min(1f,
                Math.abs(scrollDy) / 60f));
        if (alpha <= 0) return;

        trailPaint.setColor(0xFF000000);
        trailPaint.setAlpha(alpha);
        canvas.drawRect(0, 0, host.getWidth(), host.getHeight(),
                trailPaint);
    }

    public static void playModalBurst(View root) {
        if (!isEnabled() || root == null) return;
        if (android.os.Build.VERSION.SDK_INT < 31) return;

        cancelModalBurst();
        float maxRadius = 6f * strength();
        modalAnimator = ValueAnimator.ofFloat(0f, maxRadius, 0f);
        modalAnimator.setDuration(260);
        modalAnimator.addUpdateListener(a -> {
            float r = (float) a.getAnimatedValue();
            try {
                root.setRenderEffect(android.graphics.RenderEffect
                        .createBlurEffect(r, r,
                            android.graphics.Shader.TileMode.CLAMP));
            } catch (Throwable ignored) { }
        });
        modalAnimator.start();
    }

    public static void cancelModalBurst() {
        if (modalAnimator != null) {
            modalAnimator.cancel();
            modalAnimator = null;
        }
    }
}
"""


# --------------------------------------------------------------------------- #
# 4. Сезонные партиклы
# --------------------------------------------------------------------------- #

_SEASONAL_BASE_JAVA = r"""
package org.telegram.ui.Components.seasonal;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.os.SystemClock;
import android.view.View;

import org.telegram.messenger.SharedConfig;

import java.util.ArrayList;

public abstract class SeasonalParticlesView extends View {

    protected final ArrayList<Particle> particles = new ArrayList<>();
    protected final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    protected long lastFrame;
    protected int density = 40;

    public SeasonalParticlesView(Context ctx) {
        super(ctx);
        setLayerType(LAYER_TYPE_SOFTWARE, null);
    }

    public void setDensity(int d) {
        this.density = Math.max(1, Math.min(100, d));
        rebuild();
    }

    public void rebuild() {
        particles.clear();
        int count = 20 + density * 3;
        int w = Math.max(1, getWidth());
        int h = Math.max(1, getHeight());
        for (int i = 0; i < count; i++) {
            particles.add(newParticle(w, h));
        }
    }

    protected abstract Particle newParticle(int w, int h);
    protected abstract void drawParticle(Canvas c, Particle p);
    protected abstract void updateParticle(Particle p, float dt, int w, int h);

    @Override
    protected void onSizeChanged(int w, int h, int oldw, int oldh) {
        super.onSizeChanged(w, h, oldw, oldh);
        rebuild();
    }

    @Override
    protected void onDraw(Canvas c) {
        if (!SharedConfig.zg_seasonal) return;
        long now = SystemClock.uptimeMillis();
        float dt = (lastFrame == 0) ? 16f : (now - lastFrame);
        lastFrame = now;
        int w = getWidth();
        int h = getHeight();
        for (int i = 0; i < particles.size(); i++) {
            Particle p = particles.get(i);
            updateParticle(p, dt, w, h);
            drawParticle(c, p);
        }
        if (SharedConfig.zg_seasonal) {
            invalidate();
        }
    }

    protected static class Particle {
        public float x, y, vx, vy, size, alpha, phase;
    }
}
"""

_SNOW_JAVA = r"""
package org.telegram.ui.Components.seasonal;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;

import java.util.Random;

public class SnowfallView extends SeasonalParticlesView {

    private static final Random rnd = new Random();

    public SnowfallView(Context ctx) { super(ctx); }

    @Override
    protected Particle newParticle(int w, int h) {
        Particle p = new Particle();
        p.x = rnd.nextInt(w);
        p.y = rnd.nextInt(h);
        p.vx = (rnd.nextFloat() - 0.5f) * 0.3f;
        p.vy = 0.4f + rnd.nextFloat() * 0.9f;
        p.size = 2f + rnd.nextFloat() * 4f;
        p.alpha = 0.3f + rnd.nextFloat() * 0.6f;
        p.phase = rnd.nextFloat() * 6.28f;
        return p;
    }

    @Override
    protected void updateParticle(Particle p, float dt, int w, int h) {
        float k = dt / 16f;
        p.phase += 0.03f * k;
        p.x += (p.vx + (float) Math.sin(p.phase) * 0.6f) * k;
        p.y += p.vy * k;
        if (p.y > h) { p.y = -p.size; p.x = rnd.nextInt(w); }
        if (p.x < -p.size) p.x = w;
        if (p.x > w + p.size) p.x = 0;
    }

    @Override
    protected void drawParticle(Canvas c, Particle p) {
        paint.setColor(Color.WHITE);
        paint.setAlpha((int) (p.alpha * 255));
        c.drawCircle(p.x, p.y, p.size, paint);
    }
}
"""

_SPARKS_JAVA = r"""
package org.telegram.ui.Components.seasonal;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;

import java.util.Random;

public class SparksView extends SeasonalParticlesView {

    private static final Random rnd = new Random();

    public SparksView(Context ctx) { super(ctx); }

    @Override
    protected Particle newParticle(int w, int h) {
        Particle p = new Particle();
        p.x = rnd.nextInt(w);
        p.y = rnd.nextInt(h);
        p.vx = (rnd.nextFloat() - 0.5f) * 1.2f;
        p.vy = -0.6f - rnd.nextFloat() * 1.4f;
        p.size = 1.5f + rnd.nextFloat() * 2.5f;
        p.alpha = 0.5f + rnd.nextFloat() * 0.5f;
        p.phase = rnd.nextFloat() * 6.28f;
        return p;
    }

    @Override
    protected void updateParticle(Particle p, float dt, int w, int h) {
        float k = dt / 16f;
        p.phase += 0.08f * k;
        p.x += p.vx * k;
        p.y += p.vy * k;
        p.vy += 0.02f * k;
        p.alpha -= 0.004f * k;
        if (p.alpha <= 0f || p.y > h || p.x < 0 || p.x > w) {
            p.x = rnd.nextInt(w);
            p.y = h + 5;
            p.vx = (rnd.nextFloat() - 0.5f) * 1.2f;
            p.vy = -0.6f - rnd.nextFloat() * 1.4f;
            p.alpha = 0.5f + rnd.nextFloat() * 0.5f;
        }
    }

    @Override
    protected void drawParticle(Canvas c, Particle p) {
        float flicker = 0.7f + 0.3f * (float) Math.sin(p.phase);
        int a = (int) (p.alpha * flicker * 255);
        paint.setColor(Color.argb(a, 255, 200, 120));
        c.drawCircle(p.x, p.y, p.size, paint);
        paint.setColor(Color.argb(a / 2, 255, 240, 180));
        c.drawCircle(p.x, p.y, p.size * 0.5f, paint);
    }
}
"""

_SEASONAL_OVERLAY_JAVA = r"""
package org.telegram.ui.Components.seasonal;

import android.content.Context;
import android.widget.FrameLayout;

import org.telegram.messenger.SharedConfig;

public class SeasonalOverlay {

    private FrameLayout root;
    private SeasonalParticlesView current;

    public SeasonalOverlay(FrameLayout root) {
        this.root = root;
        rebuild();
    }

    public void rebuild() {
        remove();
        if (!SharedConfig.zg_seasonal || root == null) return;
        Context ctx = root.getContext();
        if (SharedConfig.zg_seasonal_type == 1) {
            current = new SparksView(ctx);
        } else {
            current = new SnowfallView(ctx);
        }
        current.setDensity(SharedConfig.zg_seasonal_density);
        FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT);
        current.setLayoutParams(lp);
        current.setClickable(false);
        current.setFocusable(false);
        root.addView(current);
    }
    
    public void remove() {
        if (current != null && root != null) {
            root.removeView(current);
            current = null;
        }
    }

    public void onConfigChanged() {
        rebuild();
    }
}
"""


# --------------------------------------------------------------------------- #
# 5. Патч BlurredBackgroundDrawable — переключатель Gaussian / Kawase
# --------------------------------------------------------------------------- #

_BLURRED_DRAWABLE_PATCH_BEFORE = """
    public void setBlurEnabled(boolean enabled) {
"""

_BLURRED_DRAWABLE_PATCH_AFTER = """
    public void setBlurEnabled(boolean enabled) {
        if (org.telegram.messenger.SharedConfig.zg_blur_algo == 1) {
            if (!(this instanceof org.telegram.ui.Components.KawaseBlurDrawable)
                    && kawaseDelegate == null) {
                kawaseDelegate = new org.telegram.ui.Components.KawaseBlurDrawable();
            }
            if (kawaseDelegate != null) {
                kawaseDelegate.applyConfig();
            }
        } else {
            kawaseDelegate = null;
        }
"""

_BLURRED_DRAWABLE_FIELDS = """
    private org.telegram.ui.Components.KawaseBlurDrawable kawaseDelegate;
    private org.telegram.ui.Components.LiquidGlassDrawable liquidDelegate;

    public void attachHostView(android.view.View v) {
        if (kawaseDelegate != null) kawaseDelegate.attachToView(v);
        if (liquidDelegate != null) liquidDelegate.attachToView(v);
    }

    public void zgReconfigure() {
        if (kawaseDelegate != null) kawaseDelegate.applyConfig();
        if (liquidDelegate != null) liquidDelegate.applyConfig();
        invalidateSelf();
    }
"""

_BLURRED_DRAWABLE_DRAW_HOOK = """
        if (org.telegram.messenger.SharedConfig.zg_blur_algo == 1
                && kawaseDelegate != null) {
            kawaseDelegate.setBounds(getBounds());
            kawaseDelegate.draw(canvas);
            return;
        }
        if (org.telegram.messenger.SharedConfig.zg_liquid_glass
                && liquidDelegate != null) {
            liquidDelegate.setBounds(getBounds());
            liquidDelegate.draw(canvas);
            return;
        }
"""


def _patch_blurred_drawable() -> None:
    common.log("patching BlurredBackgroundDrawable")
    if not _inject_after_class_brace(BLURRED_DRAWABLE_REL, "BlurredBackgroundDrawable", _BLURRED_DRAWABLE_FIELDS):
        return

    ok = common.patch_file(
        BLURRED_DRAWABLE_REL,
        _BLURRED_DRAWABLE_PATCH_BEFORE,
        _BLURRED_DRAWABLE_PATCH_AFTER,
    )
    if not ok:
        common.patch_file(
            BLURRED_DRAWABLE_REL,
            r"public void setBlurEnabled\(boolean enabled\)\s*\{",
            _BLURRED_DRAWABLE_PATCH_AFTER.lstrip(),
            regex=True,
        )

    common.append_to_file(
        BLURRED_DRAWABLE_REL,
        "public void draw(@NonNull Canvas canvas) {",
        _BLURRED_DRAWABLE_DRAW_HOOK,
        after_marker=True,
    )


# --------------------------------------------------------------------------- #
# 6. Патч SizeNotifierFrameLayout — применение Liquid Glass к панелям
# --------------------------------------------------------------------------- #

_SNFL_HOOK = """
        if (org.telegram.messenger.SharedConfig.zg_liquid_glass) {
            if (zgLiquidActionBar == null) {
                zgLiquidActionBar =
                    new org.telegram.ui.Components.LiquidGlassDrawable();
                zgLiquidActionBar.attachToView(this);
            }
            if (zgLiquidBottomBar == null) {
                zgLiquidBottomBar =
                    new org.telegram.ui.Components.LiquidGlassDrawable();
                zgLiquidBottomBar.attachToView(this);
            }
            android.view.View ab = findActionBar(this);
            if (ab != null) {
                int l = ab.getLeft(), t = ab.getTop();
                zgLiquidActionBar.setBounds(l, t,
                        l + ab.getWidth(), t + ab.getHeight());
                zgLiquidActionBar.draw(canvas);
            }
            android.view.View bb = findBottomBar(this);
            if (bb != null) {
                int l = bb.getLeft(), t = bb.getTop();
                zgLiquidBottomBar.setBounds(l, t,
                        l + bb.getWidth(), t + bb.getHeight());
                zgLiquidBottomBar.draw(canvas);
            }
        }
"""

_SNFL_FIELDS = """
    private org.telegram.ui.Components.LiquidGlassDrawable zgLiquidActionBar;
    private org.telegram.ui.Components.LiquidGlassDrawable zgLiquidBottomBar;
    private org.telegram.ui.Components.seasonal.SeasonalOverlay zgSeasonal;

    public void zgAttachSeasonal() {
        if (zgSeasonal == null) {
            zgSeasonal =
                new org.telegram.ui.Components.seasonal.SeasonalOverlay(this);
        } else {
            zgSeasonal.onConfigChanged();
        }
    }

    private static android.view.View findActionBar(android.view.View root) {
        if (root instanceof org.telegram.ui.ActionBar.ActionBar) return root;
        if (root instanceof android.view.ViewGroup) {
            android.view.ViewGroup g = (android.view.ViewGroup) root;
            for (int i = 0; i < g.getChildCount(); i++) {
                android.view.View r = findActionBar(g.getChildAt(i));
                if (r != null) return r;
            }
        }
        return null;
    }

    private static android.view.View findBottomBar(android.view.View root) {
        if (root instanceof android.view.ViewGroup) {
            android.view.ViewGroup g = (android.view.ViewGroup) root;
            for (int i = 0; i < g.getChildCount(); i++) {
                android.view.View c = g.getChildAt(i);
                String cls = c.getClass().getName();
                if (cls.contains("BottomBar")
                        || cls.contains("NavigationBar")
                        || cls.endsWith("TabBar")) {
                    return c;
                }
                android.view.View r = findBottomBar(c);
                if (r != null) return r;
            }
        }
        return null;
    }
"""


def _patch_size_notifier() -> None:
    common.log("patching SizeNotifierFrameLayout")
    _inject_after_class_brace(SIZE_NOTIFIER_REL, "SizeNotifierFrameLayout", _SNFL_FIELDS)
    common.append_to_file(
        SIZE_NOTIFIER_REL,
        "protected void dispatchDraw(Canvas canvas) {",
        _SNFL_HOOK,
        after_marker=True,
    )


# --------------------------------------------------------------------------- #
# 7. Motion Blur — хуки в ActionBarLayout и DialogsActivity
# --------------------------------------------------------------------------- #

_ACTION_BAR_LAYOUT_HOOK = """
        org.telegram.ui.Components.MotionBlurHelper.playModalBurst(this);
"""

_DIALOGS_FIELDS = """
    private int zgLastScrollY;
    private org.telegram.ui.Components.seasonal.SeasonalOverlay zgSeasonal;

    private void zgInitSeasonal() {
        if (zgSeasonal == null && fragmentView instanceof android.widget.FrameLayout) {
            zgSeasonal = new org.telegram.ui.Components.seasonal.SeasonalOverlay(
                    (android.widget.FrameLayout) fragmentView);
        }
    }
"""


def _patch_motion_blur() -> None:
    common.log("patching ActionBarLayout + DialogsActivity (motion blur)")

    common.append_to_file(
        ACTION_BAR_LAYOUT_REL,
        "public boolean presentFragment(",
        _ACTION_BAR_LAYOUT_HOOK,
        after_marker=True,
    )

    _inject_after_class_brace(DIALOGS_REL, "DialogsActivity", _DIALOGS_FIELDS)

    common.append_to_file(
        DIALOGS_REL,
        "public boolean onFragmentCreate() {",
        "        zgInitSeasonal();",
        after_marker=True,
    )


# --------------------------------------------------------------------------- #
# 8. UI — секция «Панели и эффекты» в SettingsActivity
# --------------------------------------------------------------------------- #

_SETTINGS_SECTION = r"""
    private static final int ZG_ROW_BLUR_ALGO        = 5001;
    private static final int ZG_ROW_LIQUID_GLASS     = 5002;
    private static final int ZG_ROW_BLUR_INTENSITY   = 5003;
    private static final int ZG_ROW_LIQUID_EDGE      = 5004;
    private static final int ZG_ROW_PANEL_OPACITY    = 5005;
    private static final int ZG_ROW_MOTION_BLUR      = 5006;
    private static final int ZG_ROW_SEASONAL_TOGGLE  = 5007;
    private static final int ZG_ROW_SEASONAL_TYPE    = 5008;
    private static final int ZG_ROW_SEASONAL_DENSITY = 5009;
    private static final int ZG_ROW_HEADER_PANELS    = 5010;

    private void zgAddRows(java.util.ArrayList<Object> rows) {
        rows.add(ZG_ROW_HEADER_PANELS);
        rows.add(ZG_ROW_BLUR_ALGO);
        rows.add(ZG_ROW_LIQUID_GLASS);
        rows.add(ZG_ROW_BLUR_INTENSITY);
        rows.add(ZG_ROW_LIQUID_EDGE);
        rows.add(ZG_ROW_PANEL_OPACITY);
        rows.add(ZG_ROW_MOTION_BLUR);
        rows.add(ZG_ROW_SEASONAL_TOGGLE);
        rows.add(ZG_ROW_SEASONAL_TYPE);
        rows.add(ZG_ROW_SEASONAL_DENSITY);
    }

    private android.view.View zgCreateView(int type,
            android.content.Context context) {
        switch (type) {
            case ZG_ROW_HEADER_PANELS: {
                org.telegram.ui.Cells.HeaderCell h =
                    new org.telegram.ui.Cells.HeaderCell(context);
                h.setText("Панели и эффекты");
                return h;
            }
            case ZG_ROW_BLUR_ALGO: {
                org.telegram.ui.Cells.TextCheckCell c =
                    new org.telegram.ui.Cells.TextCheckCell(context);
                c.setTextAndCheck(
                    "Быстрый Kawase blur",
                    org.telegram.messenger.SharedConfig.zg_blur_algo == 1,
                    false);
                c.setOnClickListener(v -> {
                    boolean on = !c.isChecked();
                    c.setChecked(on);
                    org.telegram.messenger.SharedConfig.zg_blur_algo = on ? 1 : 0;
                    org.telegram.messenger.SharedConfig.saveZgBlurSettings();
                    zgNotifyChanged();
                });
                return c;
            }
            case ZG_ROW_LIQUID_GLASS: {
                org.telegram.ui.Cells.TextCheckCell c =
                    new org.telegram.ui.Cells.TextCheckCell(context);
                c.setTextAndCheck(
                    "Жидкое стекло (Android 13+)",
                    org.telegram.messenger.SharedConfig.zg_liquid_glass,
                    false);
                c.setOnClickListener(v -> {
                    boolean on = !c.isChecked();
                    c.setChecked(on);
                    org.telegram.messenger.SharedConfig.zg_liquid_glass = on;
                    org.telegram.messenger.SharedConfig.saveZgBlurSettings();
                    zgNotifyChanged();
                });
                return c;
            }
            case ZG_ROW_BLUR_INTENSITY:
                return zgSlider(context,
                        "Интенсивность размытия",
                        org.telegram.messenger.SharedConfig.zg_blur_intensity,
                        0, 100,
                        v -> {
                            org.telegram.messenger.SharedConfig.zg_blur_intensity = v;
                            org.telegram.messenger.SharedConfig.saveZgBlurSettings();
                            zgNotifyChanged();
                        });
            case ZG_ROW_LIQUID_EDGE:
                return zgSlider(context,
                        "Преломление краёв",
                        org.telegram.messenger.SharedConfig.zg_liquid_edge,
                        0, 30,
                        v -> {
                            org.telegram.messenger.SharedConfig.zg_liquid_edge = v;
                            org.telegram.messenger.SharedConfig.saveZgBlurSettings();
                            zgNotifyChanged();
                        });
            case ZG_ROW_PANEL_OPACITY:
                return zgSlider(context,
                        "Плотность подложек",
                        org.telegram.messenger.SharedConfig.zg_panel_opacity,
                        0, 100,
                        v -> {
                            org.telegram.messenger.SharedConfig.zg_panel_opacity = v;
                            org.telegram.messenger.SharedConfig.saveZgBlurSettings();
                            zgNotifyChanged();
                        });
            case ZG_ROW_MOTION_BLUR:
                return zgSlider(context,
                        "Motion Blur (0 = выкл)",
                        org.telegram.messenger.SharedConfig.zg_motion_blur,
                        0, 200,
                        v -> {
                            org.telegram.messenger.SharedConfig.zg_motion_blur = v;
                            org.telegram.messenger.SharedConfig.saveZgBlurSettings();
                            zgNotifyChanged();
                        });
            case ZG_ROW_SEASONAL_TOGGLE: {
                org.telegram.ui.Cells.TextCheckCell c =
                    new org.telegram.ui.Cells.TextCheckCell(context);
                c.setTextAndCheck(
                    "Оформление под ивенты",
                    org.telegram.messenger.SharedConfig.zg_seasonal,
                    false);
                c.setOnClickListener(v -> {
                    boolean on = !c.isChecked();
                    c.setChecked(on);
                    org.telegram.messenger.SharedConfig.zg_seasonal = on;
                    org.telegram.messenger.SharedConfig.saveZgBlurSettings();
                    zgNotifyChanged();
                });
                return c;
            }
            case ZG_ROW_SEASONAL_TYPE: {
                org.telegram.ui.Cells.TextCheckCell c =
                    new org.telegram.ui.Cells.TextCheckCell(context);
                c.setTextAndCheck(
                    "Искры вместо снега",
                    org.telegram.messenger.SharedConfig.zg_seasonal_type == 1,
                    false);
                c.setOnClickListener(v -> {
                    boolean on = !c.isChecked();
                    c.setChecked(on);
                    org.telegram.messenger.SharedConfig.zg_seasonal_type =
                            on ? 1 : 0;
                    org.telegram.messenger.SharedConfig.saveZgBlurSettings();
                    zgNotifyChanged();
                });
                return c;
            }
            case ZG_ROW_SEASONAL_DENSITY:
                return zgSlider(context,
                        "Плотность партиклов",
                        org.telegram.messenger.SharedConfig.zg_seasonal_density,
                        1, 100,
                        v -> {
                            org.telegram.messenger.SharedConfig.zg_seasonal_density = v;
                            org.telegram.messenger.SharedConfig.saveZgBlurSettings();
                            zgNotifyChanged();
                        });
        }
        return null;
    }

    private android.view.View zgSlider(android.content.Context ctx,
            String title, int value, int min, int max,
            java.util.function.IntConsumer onChange) {
        org.telegram.ui.Cells.TextSettingsCell c =
                new org.telegram.ui.Cells.TextSettingsCell(ctx);
        c.setTextAndValue(title, String.valueOf(value), false);
        final int[] cur = { value };
        c.setOnClickListener(v -> {
            org.telegram.ui.ActionBar.AlertDialog.Builder b =
                new org.telegram.ui.ActionBar.AlertDialog.Builder(ctx);
            b.setTitle(title);
            final android.widget.SeekBar sb =
                    new android.widget.SeekBar(ctx);
            sb.setMax(max - min);
            sb.setProgress(cur[0] - min);
            sb.setOnSeekBarChangeListener(
                new android.widget.SeekBar.OnSeekBarChangeListener() {
                    @Override public void onProgressChanged(
                            android.widget.SeekBar s, int p, boolean u) {
                        int nv = p + min;
                        cur[0] = nv;
                        c.setTextAndValue(title, String.valueOf(nv), false);
                        onChange.accept(nv);
                    }
                    @Override public void onStartTrackingTouch(
                            android.widget.SeekBar s) { }
                    @Override public void onStopTrackingTouch(
                            android.widget.SeekBar s) { }
                });
            android.widget.LinearLayout wrap =
                    new android.widget.LinearLayout(ctx);
            wrap.setOrientation(
                    android.widget.LinearLayout.VERTICAL);
            int pad = org.telegram.messenger.AndroidUtilities.dp(20);
            wrap.setPadding(pad, pad / 2, pad, pad);
            wrap.addView(sb,
                new android.widget.LinearLayout.LayoutParams(
                    android.widget.LinearLayout.LayoutParams.MATCH_PARENT,
                    android.widget.LinearLayout.LayoutParams.WRAP_CONTENT));
            b.setView(wrap);
            b.setPositiveButton("Готово", (d, w) -> {});
            showDialog(b.create());
        });
        return c;
    }

    private void zgNotifyChanged() {
        if (listAdapter != null) {
            listAdapter.notifyDataSetChanged();
        }
    }
"""


def _patch_settings() -> None:
    common.log("patching SettingsActivity (UI section)")
    _inject_after_class_brace(SETTINGS_REL, "SettingsActivity", _SETTINGS_SECTION)


# --------------------------------------------------------------------------- #
# 9. Запись новых Java-классов
# --------------------------------------------------------------------------- #

def _write_new_classes() -> None:
    common.log("writing new Java classes")
    common.write_java(
        "org/telegram/ui/Components/LiquidGlassDrawable.java",
        _LIQUID_GLASS_JAVA,
    )
    common.write_java(
        "org/telegram/ui/Components/KawaseBlurDrawable.java",
        _KAWASE_BLUR_JAVA,
    )
    common.write_java(
        "org/telegram/ui/Components/MotionBlurHelper.java",
        _MOTION_BLUR_JAVA,
    )
    common.write_java(
        "org/telegram/ui/Components/seasonal/SeasonalParticlesView.java",
        _SEASONAL_BASE_JAVA,
    )
    common.write_java(
        "org/telegram/ui/Components/seasonal/SnowfallView.java",
        _SNOW_JAVA,
    )
    common.write_java(
        "org/telegram/ui/Components/seasonal/SparksView.java",
        _SPARKS_JAVA,
    )
    common.write_java(
        "org/telegram/ui/Components/seasonal/SeasonalOverlay.java",
        _SEASONAL_OVERLAY_JAVA,
    )


# --------------------------------------------------------------------------- #
# 10. Точка входа
# --------------------------------------------------------------------------- #

def apply() -> None:
    common.log("=== blur patch start ===")
    _patch_shared_config()
    _write_new_classes()
    _patch_blurred_drawable()
    _patch_size_notifier()
    _patch_motion_blur()
    _patch_settings()
    common.log("=== blur patch done ===")


if __name__ == "__main__":
    apply()
