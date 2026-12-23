"""
Safe icon patch for ZetraGram.
- NEVER writes <adaptive-icon> (breaks AAPT outside mipmap-anydpi-v26)
- NEVER overwrites existing mipmap/drawable launcher files
- Only creates plain PNG + color shape under drawable-nodpi
- Renames AppIcon* labels in strings
"""
import os
import re
from PIL import Image

FG_SAFE_SCALE = 0.70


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


def make_fg_layer(im, size=512, scale=FG_SAFE_SCALE):
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    content = max(1, int(size * scale))
    src = im.convert("RGBA").resize((content, content), Image.LANCZOS)
    off = (size - content) // 2
    canvas.paste(src, (off, off), src)
    return canvas


def apply():
    icons_dir = "TMessagesProj/src/main/assets/zg_icons"
    res_dir = "TMessagesProj/src/main/res"
    nodpi_dir = os.path.join(res_dir, "drawable-nodpi")
    os.makedirs(nodpi_dir, exist_ok=True)
    ns = "http://schemas.android.com/apk/res/android"

    # Delete any previously generated adaptive-icons that break the build
    if os.path.isdir(nodpi_dir):
        for fn in os.listdir(nodpi_dir):
            if fn.startswith("zg_adaptive_") and fn.endswith(".xml"):
                try:
                    os.remove(os.path.join(nodpi_dir, fn))
                    print("[icons] removed broken", fn)
                except OSError:
                    pass

    icon_files = [
        ("exteraless", "1.png"),
        ("blueprint", "2.png"),
        ("red", "3.png"),
        ("nya", "4.png"),
        ("ayu", "5.png"),
        ("quack", "6.png"),
        ("go", "7.png"),
        ("hand", "8.png"),
        ("mono", "9.png"),
        ("nothing", "10.png"),
        ("plus", "11.png"),
    ]

    for key_tag, fname in icon_files:
        src = os.path.join(icons_dir, fname)
        if not os.path.exists(src):
            continue
        try:
            raw = Image.open(src).convert("RGB").resize((512, 512), Image.LANCZOS)
            bg_rgb = sample_bg(raw)
            bg_hex = "#{:02X}{:02X}{:02X}".format(*bg_rgb)
            fg_name = "zg_fg_" + key_tag
            bg_name = "zg_bg_" + key_tag

            make_fg_layer(raw, 512, FG_SAFE_SCALE).save(
                os.path.join(nodpi_dir, fg_name + ".png"), "PNG"
            )
            # plain shape only — NOT adaptive-icon
            with open(os.path.join(nodpi_dir, bg_name + ".xml"), "w", encoding="utf-8") as f:
                f.write(
                    '<?xml version="1.0" encoding="utf-8"?>\n'
                    '<shape xmlns:android="%s" android:shape="rectangle">\n'
                    '    <solid android:color="%s"/>\n'
                    '</shape>\n' % (ns, bg_hex)
                )
        except Exception as e:
            print("[icons] skip", key_tag, e)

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
    print("[icons] OK: no adaptive-icon, no overwrite of launcher assets")
