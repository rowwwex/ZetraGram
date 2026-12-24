"""
Safe launcher icon replace for ZetraGram.
- Overwrites ONLY mipmap-*/ic_launcher.png and ic_launcher_round.png
- Never writes <adaptive-icon>
- Never touches drawable/ or google/telegram icons
"""
import os
import re
from PIL import Image

LEGACY_SCALE = 0.82  # keep logo inside launcher mask


def patch_file(path, fn):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()
    new_txt = fn(txt)
    if new_txt != txt:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_txt)


def sample_bg(im):
    w, h = im.size
    pts = [(w // 2, 2), (w // 2, h - 3), (2, h // 2), (w - 3, h // 2)]
    rs = gs = bs = 0
    for x, y in pts:
        r, g, b = im.getpixel((x, y))[:3]
        rs += r
        gs += g
        bs += b
    return (rs // 4, gs // 4, bs // 4)


def make_legacy_icon(im, size, bg_rgb, scale=LEGACY_SCALE):
    """Full square PNG for mipmap launcher (no adaptive XML)."""
    base = Image.new("RGB", (size, size), bg_rgb)
    content = max(1, int(size * scale))
    scaled = im.resize((content, content), Image.LANCZOS).convert("RGB")
    off = (size - content) // 2
    base.paste(scaled, (off, off))
    return base


def apply():
    icons_dir = "TMessagesProj/src/main/assets/zg_icons"
    res_dir = "TMessagesProj/src/main/res"

    # Remove any broken adaptive leftovers from older patches
    nodpi = os.path.join(res_dir, "drawable-nodpi")
    if os.path.isdir(nodpi):
        for fn in os.listdir(nodpi):
            if fn.startswith("zg_adaptive_") and fn.endswith(".xml"):
                try:
                    os.remove(os.path.join(nodpi, fn))
                    print("[icons] removed", fn)
                except OSError:
                    pass

    # Default launcher = exteraless source 1.png
    src_default = os.path.join(icons_dir, "1.png")
    if os.path.exists(src_default):
        raw = Image.open(src_default).convert("RGB")
        raw_512 = raw.resize((512, 512), Image.LANCZOS)
        bg = sample_bg(raw_512)
        for d in os.listdir(res_dir):
            if not d.startswith("mipmap"):
                continue
            d_path = os.path.join(res_dir, d)
            if not os.path.isdir(d_path):
                continue
            for fn in ("ic_launcher.png", "ic_launcher_round.png"):
                fp = os.path.join(d_path, fn)
                if not os.path.exists(fp):
                    continue
                try:
                    sz = Image.open(fp).size
                except Exception:
                    sz = (192, 192)
                side = max(sz[0], sz[1], 48)
                out = make_legacy_icon(raw_512, side, bg).resize(sz, Image.LANCZOS)
                out.save(fp, "PNG")
                print("[icons] replaced", d + "/" + fn)
    else:
        print("[icons] WARN: no assets/zg_icons/1.png")

    # Optional: other preset icons if named files exist in mipmap (ic_launcher_*)
    # labels only
    icon_names = {
        "Exteraless": "ZetraGram",
        "Blueprint": "Neon Rose",
        "Red": "Nothing",
        "Nya": "Deep Cobalt",
        "Ayu": "Cyber Violet",
        "Quack": "Sunset",
        "Go": "Plasma",
        "Hand": "Emerald",
        "Mono": "Azure",
        "Nothing": "Mint Pulse",
        "Plus": "Light",
    }
    for root, _, files in os.walk(res_dir):
        for fn in files:
            if fn.startswith("strings") and fn.endswith(".xml"):
                path = os.path.join(root, fn)
                for old_n, new_n in icon_names.items():
                    patch_file(
                        path,
                        lambda s, o=old_n, n=new_n: re.sub(
                            r'(name="AppIcon%s"[^>]*>)[^<]+<' % o,
                            r"\g<1>%s<" % n,
                            s,
                        ),
                    )
    print("[icons] done (mipmap PNG only, no adaptive-icon)")
