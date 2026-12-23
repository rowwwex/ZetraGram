import os
import re
from PIL import Image

# Adaptive icon safe-zone: система может обрезать ~18% с каждой стороны.
# Контент держим в ~70% центра, плюс inset в XML.
SAFE_SCALE = 0.70
ADAPTIVE_INSET = "15%"


def patch_file(path, fn):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            txt = f.read()
        new_txt = fn(txt)
        if new_txt != txt:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new_txt)


def sample_bg(im):
    """Цвет фона по серединам краёв (углы часто с артефактами)."""
    w, h = im.size
    pts = [(w // 2, 2), (w // 2, h - 3), (2, h // 2), (w - 3, h // 2)]
    rs = gs = bs = 0
    for x, y in pts:
        r, g, b = im.getpixel((x, y))[:3]
        rs += r
        gs += g
        bs += b
    return (rs // 4, gs // 4, bs // 4)


def make_safe_icon(im, size, bg_rgb, scale=SAFE_SCALE):
    """Квадрат size×size: фон bg, картинка по центру в scale доле."""
    base = Image.new("RGB", (size, size), bg_rgb)
    content = max(1, int(size * scale))
    scaled = im.resize((content, content), Image.LANCZOS)
    if scaled.mode != "RGB":
        scaled = scaled.convert("RGB")
    off = (size - content) // 2
    base.paste(scaled, (off, off))
    return base


def apply():
    icons_dir = "TMessagesProj/src/main/assets/zg_icons"
    res_dir = "TMessagesProj/src/main/res"
    nodpi_dir = os.path.join(res_dir, "drawable-nodpi")
    os.makedirs(nodpi_dir, exist_ok=True)
    ns_android = "http://schemas." + "android" + ".com/apk/res/android"

    icon_files = [
        ("ic_launcher", "exteraless", "1.png"),
        ("blueprint_icon", "blueprint", "2.png"),
        ("red_icon", "red", "3.png"),
        ("nya_icon", "nya", "4.png"),
        ("ayu_icon", "ayu", "5.png"),
        ("quack_icon", "quack", "6.png"),
        ("go_icon", "go", "7.png"),
        ("hand_icon", "hand", "8.png"),
        ("mono_icon", "mono", "9.png"),
        ("nothing_icon", "nothing", "10.png"),
        ("plus_icon", "plus", "11.png"),
    ]

    for alias_name, key_tag, fname in icon_files:
        src = os.path.join(icons_dir, fname)
        if not os.path.exists(src):
            continue

        raw = Image.open(src).convert("RGB")
        raw_512 = raw.resize((512, 512), Image.LANCZOS)
        bg_rgb = sample_bg(raw_512)
        bg_hex = "#{:02X}{:02X}{:02X}".format(*bg_rgb)

        # Foreground для adaptive: с safe-zone, чтобы круг/сквиркл не резал логотип
        safe_512 = make_safe_icon(raw_512, 512, bg_rgb, SAFE_SCALE)

        bg_name, fg_name = f"zg_bg_{key_tag}", f"zg_fg_{key_tag}"
        safe_512.save(os.path.join(nodpi_dir, fg_name + ".png"))
        with open(os.path.join(nodpi_dir, bg_name + ".xml"), "w", encoding="utf-8") as f:
            f.write(
                f'<shape xmlns:android="{ns_android}"><solid android:color="{bg_hex}"/></shape>\n'
            )

        fg_xml = f'<bitmap xmlns:android="{ns_android}" android:src="@drawable/{fg_name}"/>\n'
        bg_xml = (
            f'<shape xmlns:android="{ns_android}"><solid android:color="{bg_hex}"/></shape>\n'
        )

        # inset дублирует safe-zone на случай лаунчеров с жёсткой маской
        adaptive_xml = (
            '<?xml version="1.0" encoding="utf-8"?>\n'
            f'<adaptive-icon xmlns:android="{ns_android}">\n'
            f'    <background android:drawable="@drawable/{bg_name}"/>\n'
            f'    <foreground>\n'
            f'        <inset android:drawable="@drawable/{fg_name}" '
            f'android:inset="{ADAPTIVE_INSET}"/>\n'
            f'    </foreground>\n'
            f'</adaptive-icon>\n'
        )

        for d in os.listdir(res_dir):
            d_path = os.path.join(res_dir, d)
            if not os.path.isdir(d_path):
                continue
            if "anydpi-v26" in d:
                for fn in os.listdir(d_path):
                    fl = fn.lower()
                    if any(
                        s in fl
                        for s in ("telegram", "classic", "ocean", "premium", "turbo", "night")
                    ):
                        continue
                    if key_tag in fl or (key_tag == "exteraless" and "ic_launcher" in fl):
                        with open(os.path.join(d_path, fn), "w", encoding="utf-8") as f:
                            f.write(adaptive_xml)
            elif d.startswith(("drawable", "mipmap")):
                for fn in os.listdir(d_path):
                    fl = fn.lower()
                    if any(
                        s in fl
                        for s in ("telegram", "classic", "ocean", "premium", "turbo", "night")
                    ):
                        continue
                    if key_tag in fl or (key_tag == "exteraless" and "ic_launcher" in fl):
                        fp = os.path.join(d_path, fn)
                        if fl.endswith(".png"):
                            try:
                                sz = Image.open(fp).size
                            except Exception:
                                sz = (512, 512)
                            make_safe_icon(raw_512, max(sz[0], sz[1]), bg_rgb, SAFE_SCALE).resize(
                                sz, Image.LANCZOS
                            ).save(fp)
                        elif fl.endswith(".xml") and "foreground" in fl:
                            with open(fp, "w", encoding="utf-8") as f:
                                f.write(fg_xml)
                        elif fl.endswith(".xml") and "background" in fl:
                            with open(fp, "w", encoding="utf-8") as f:
                                f.write(bg_xml)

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
    for root, _, files in os.walk("TMessagesProj/src/main/res"):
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
