import os
import re
from PIL import Image

# SAFE icons patch: only CREATE new files under drawable-nodpi.
# Never overwrite existing mipmap/drawable (that broke AAPT repeatedly).

FG_SAFE_SCALE = 0.70


def patch_file(path, fn):
    if os.path.exists(path):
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
    ns_android = "http://schemas." + "android" + ".com/apk/res/android"

    # source png -> (fg drawable name, bg shape name)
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
            raw = Image.open(src).convert("RGB")
            raw_512 = raw.resize((512, 512), Image.LANCZOS)
            bg_rgb = sample_bg(raw_512)
            bg_hex = "#{:02X}{:02X}{:02X}".format(*bg_rgb)
            fg_name, bg_name = f"zg_fg_{key_tag}", f"zg_bg_{key_tag}"

            make_fg_layer(raw_512, 512, FG_SAFE_SCALE).save(
                os.path.join(nodpi_dir, fg_name + ".png"), "PNG"
            )
            with open(os.path.join(nodpi_dir, bg_name + ".xml"), "w", encoding="utf-8") as f:
                f.write(
                    f'<?xml version="1.0" encoding="utf-8"?>\n'
                    f'<shape xmlns:android="{ns_android}" android:shape="rectangle">\n'
                    f'    <solid android:color="{bg_hex}"/>\n'
                    f'</shape>\n'
                )
            # optional adaptive in nodpi only (not linked unless referenced)
            with open(os.path.join(nodpi_dir, f"zg_adaptive_{key_tag}.xml"), "w", encoding="utf-8") as f:
                f.write(
                    f'<?xml version="1.0" encoding="utf-8"?>\n'
                    f'<adaptive-icon xmlns:android="{ns_android}">\n'
                    f'    <background android:drawable="@drawable/{bg_name}"/>\n'
                    f'    <foreground>\n'
                    f'        <inset android:drawable="@drawable/{fg_name}" android:inset="10%"/>\n'
                    f'    </foreground>\n'
                    f'</adaptive-icon>\n'
                )
        except Exception as e:
            print("[icons] skip", key_tag, e)

    # rename labels only (strings) — safe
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
                p = os.path.join(root, fn)
                for old_n, new_n in icon_names.items():
                    patch_file(
                        p,
                        lambda s, o=old_n, n=new_n: re.sub(
                            rf'(name="AppIcon{o}"[^>]*>)[^<]+<', rf"\g<1>{n}<", s
                        ),
                    )
    print("[icons] safe: only drawable-nodpi assets + string labels")
