import os
import re
from PIL import Image

FG_SAFE_SCALE = 0.70
ADAPTIVE_INSET = "10%"
LEGACY_SCALE = 0.82

# Only touch launcher / app-icon assets, never random drawables (ayu_filter, github_logo, …)
ICON_NAME_WHITELIST = {
    "exteraless": (
        "ic_launcher",
        "ic_launcher_round",
        "ic_launcher_foreground",
        "ic_launcher_background",
        "exteraless_icon",
        "icon_exteraless",
    ),
    "blueprint": ("blueprint_icon", "icon_blueprint", "ic_launcher_blueprint"),
    "red": ("red_icon", "icon_red", "ic_launcher_red"),
    "nya": ("nya_icon", "icon_nya", "ic_launcher_nya"),
    "ayu": ("ayu_icon", "icon_ayu", "ic_launcher_ayu"),
    "quack": ("quack_icon", "icon_quack", "ic_launcher_quack"),
    "go": ("go_icon", "icon_go", "ic_launcher_go"),
    "hand": ("hand_icon", "icon_hand", "ic_launcher_hand"),
    "mono": ("mono_icon", "icon_mono", "ic_launcher_mono"),
    "nothing": ("nothing_icon", "icon_nothing", "ic_launcher_nothing"),
    "plus": ("plus_icon", "icon_plus", "ic_launcher_plus"),
}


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


def make_legacy_icon(im, size, bg_rgb, scale=LEGACY_SCALE):
    base = Image.new("RGB", (size, size), bg_rgb)
    content = max(1, int(size * scale))
    scaled = im.resize((content, content), Image.LANCZOS).convert("RGB")
    off = (size - content) // 2
    base.paste(scaled, (off, off))
    return base


def matches_icon(filename: str, key_tag: str) -> bool:
    """True only for dedicated launcher icon resources."""
    fl = filename.lower()
    # hard ban system / unrelated assets
    for ban in (
        "google", "telegram", "classic", "ocean", "premium", "turbo", "night",
        "filter", "ghost", "monochrome", "solar", "remix", "github", "apple",
        "dailymotion", "ordered", "calls", "media", "input", "baseline",
        "dialog_", "iv_", "logo_", "filled_",
    ):
        if ban in fl:
            return False
    tokens = ICON_NAME_WHITELIST.get(key_tag, ())
    # strip extension for comparison
    stem = fl.rsplit(".", 1)[0]
    for t in tokens:
        if stem == t or stem.startswith(t + "_") or stem.endswith("_" + t):
            return True
        # allow exact contains only for *_icon / icon_* patterns
        if t in stem and ("icon" in stem or "launcher" in stem):
            return True
    return False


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

        bg_name, fg_name = f"zg_bg_{key_tag}", f"zg_fg_{key_tag}"

        fg = make_fg_layer(raw_512, 512, FG_SAFE_SCALE)
        fg.save(os.path.join(nodpi_dir, fg_name + ".png"), "PNG")

        bg_xml = (
            f'<?xml version="1.0" encoding="utf-8"?>\n'
            f'<shape xmlns:android="{ns_android}" android:shape="rectangle">\n'
            f'    <solid android:color="{bg_hex}"/>\n'
            f'</shape>\n'
        )
        with open(os.path.join(nodpi_dir, bg_name + ".xml"), "w", encoding="utf-8") as f:
            f.write(bg_xml)

        adaptive_xml = (
            f'<?xml version="1.0" encoding="utf-8"?>\n'
            f'<adaptive-icon xmlns:android="{ns_android}">\n'
            f'    <background android:drawable="@drawable/{bg_name}"/>\n'
            f'    <foreground>\n'
            f'        <inset android:drawable="@drawable/{fg_name}" '
            f'android:inset="{ADAPTIVE_INSET}"/>\n'
            f'    </foreground>\n'
            f'</adaptive-icon>\n'
        )
        fg_xml = (
            f'<?xml version="1.0" encoding="utf-8"?>\n'
            f'<bitmap xmlns:android="{ns_android}" '
            f'android:src="@drawable/{fg_name}" '
            f'android:gravity="center"/>\n'
        )

        for d in os.listdir(res_dir):
            d_path = os.path.join(res_dir, d)
            if not os.path.isdir(d_path):
                continue
            # Only mipmap-* for adaptive launcher icons; drawable only for explicit *icon* names
            if not (d.startswith("mipmap") or d.startswith("drawable")):
                continue
            for fn in os.listdir(d_path):
                if not matches_icon(fn, key_tag):
                    continue
                # adaptive-icon XML only belongs in mipmap (API 26+)
                fp = os.path.join(d_path, fn)
                fl = fn.lower()
                if fl.endswith(".xml"):
                    if d.startswith("mipmap"):
                        if "foreground" in fl:
                            with open(fp, "w", encoding="utf-8") as f:
                                f.write(fg_xml)
                        elif "background" in fl:
                            with open(fp, "w", encoding="utf-8") as f:
                                f.write(bg_xml)
                        else:
                            with open(fp, "w", encoding="utf-8") as f:
                                f.write(adaptive_xml)
                    else:
                        # drawable XML: never write adaptive-icon (needs SDK 26)
                        # only replace explicit icon layer XMLs with bitmap ref if safe
                        if "foreground" in fl or fl.endswith("_icon.xml") or "launcher" in fl:
                            with open(fp, "w", encoding="utf-8") as f:
                                f.write(fg_xml)
                elif fl.endswith(".png") or fl.endswith(".webp"):
                    try:
                        sz = Image.open(fp).size
                    except Exception:
                        sz = (512, 512)
                    side = max(sz[0], sz[1], 48)
                    out = make_legacy_icon(raw_512, side, bg_rgb, LEGACY_SCALE).resize(
                        sz, Image.LANCZOS
                    )
                    out.save(fp)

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
