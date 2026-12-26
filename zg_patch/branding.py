import os
import re

def patch_file(path, fn):
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            txt = f.read()
        new_txt = fn(txt)
        if new_txt != txt:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_txt)

def apply():
    _patch_github_updater_repo()
    short_sha = os.environ.get("GITHUB_SHA", "")[:7]
    if short_sha:
        for gp in ("TMessagesProj/build.gradle", "build.gradle", "TMessagesProj/src/main/java/org/telegram/messenger/BuildVars.java"):
            patch_file(gp, lambda s: re.sub(r'(GIT_HASH\s*[=:]\s*)"[^"]*"', rf'\1"{short_sha}"', s)
                                       .replace('buildConfigField "String", "GIT_HASH", "\\"\\""', f'buildConfigField "String", "GIT_HASH", "\\"{short_sha}\\""'))

    patch_file("TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
               lambda s: re.sub(r'actionBar\.setTitle\([^;]+\);', 'actionBar.setTitle("ZetraGram");', s)
                          .replace('"exteraless"', '"ZetraGram"')
                          .replace('"Exteraless"', '"ZetraGram"'))

    for root, _, files in os.walk("TMessagesProj/src/main/java"):
        for fn in files:
            if fn.endswith((".java", ".kt")):
                p = os.path.join(root, fn)
                patch_file(p, lambda s: s.replace('exteraless/exteraless', 'rowwwex/ZetraGram')
                                         .replace('exteraless/ZetraGram', 'rowwwex/ZetraGram')
                                         .replace('@exteraless', '@ZetraGram')
                                         .replace('"exteraless"', '"ZetraGram"')
                                         .replace('"Exteraless"', '"ZetraGram"'))
    for root, _, files in os.walk("TMessagesProj/src/main/res"):
        for fn in files:
            if fn.endswith(".xml"):
                patch_file(os.path.join(root, fn),
                           lambda s: s.replace("@exteraless", "@ZetraGram")
                                      .replace(">exteraless<", ">ZetraGram<")
                                      .replace(">Exteraless<", ">ZetraGram<"))


def _patch_github_updater_repo():
    gu = "TMessagesProj/src/main/java/app/exteraless/updater/GitHubUpdater.java"
    if not os.path.exists(gu):
        return
    with open(gu, "r", encoding="utf-8") as f:
        g = f.read()
    g2 = g.replace(
        'private static final String REPO = "exteraless/exteraless";',
        'private static final String REPO = "rowwwex/ZetraGram";',
    )
    if g2 != g:
        with open(gu, "w", encoding="utf-8") as f:
            f.write(g2)
        print("[branding] GitHubUpdater.REPO → rowwwex/ZetraGram")
