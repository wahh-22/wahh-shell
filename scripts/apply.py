#!/usr/bin/env python3
"""Turns a checkout of gentle-shell-gpui into wahh-shell.

    scripts/apply.py <upstream checkout>

Every edit names the exact text it expects. If upstream changed it, this stops
with the file and the text, so a release is never built half customized.
"""
import json
import re
import shutil
import sys
from pathlib import Path

NAME = "wahh-shell"
BUNDLE_ID = "io.github.wahh-22.wahh-shell"
REPO = "wahh-22/wahh-shell"
OFFICIAL = "Gentle Shell"
OFFICIAL_REPO = "Gentleman-Programming/gentle-shell-gpui"

HERE = Path(__file__).resolve().parent.parent
errors = []


def edit(root, path, *changes):
    """Each change is (pattern, replacement, times); a str pattern is literal,
    and times None means one or more."""
    file = root / path
    if not file.is_file():
        errors.append(f"{path}: the file is gone")
        return
    text = file.read_text(encoding="utf-8")
    for pattern, new, times in changes:
        if isinstance(pattern, str):
            found = text.count(pattern)
            changed = text.replace(pattern, new)
            shown = pattern
        else:
            changed, found = pattern.subn(new, text)
            shown = pattern.pattern
        if found != times if times is not None else found == 0:
            errors.append(f"{path}: expected {times or 'some'} of {shown!r}, found {found}")
            continue
        text = changed
    file.write_text(text, encoding="utf-8")


def one_more(match):
    return f"{match[1]}{int(match[2]) + 1}{match[3]}"


def scene(root):
    """Blue Glitch among the app's own scenes: the phone only runs those."""
    shutil.copy(HERE / "theme/blue-glitch.js", root / "crates/app/themes/scenes")
    shutil.copy(HERE / "theme/blue-glitch.json", root / "crates/core/themes/examples")
    app = "const SCENES: &[(&str, &str)] = &[\n"
    edit(root, "crates/app/src/shared/backdrop/mod.rs",
         (app, app + '    ("blue-glitch", include_str!("../../../themes/scenes/blue-glitch.js")),\n', 1))
    # Upstream's tests want this list in alphabetical order.
    aurora = '    ("aurora", include_str!("../../app/themes/scenes/aurora.js")),\n'
    edit(root, "crates/server/src/scene.rs",
         (aurora, aurora + aurora.replace("aurora", "blue-glitch"), 1),
         (re.compile(r"(const SCENES: \[\(&str, &str\); )(\d+)(\])"), one_more, 1))
    # Last of the examples, and one more of them for the tests that count.
    last = re.compile(r"(pub const EXAMPLES: &\[&str\] = &\[\n(?:    include_str!.*\n)+)(\];)")
    edit(root, "crates/core/src/theme.rs",
         (last, r'\1    include_str!("../themes/examples/blue-glitch.json"),' + "\n" + r"\2", 1),
         (re.compile(r"(assert_eq!\(examples\.len\(\), )(\d+)(\))"), one_more, 1))
    edit(root, "crates/server/web/tests/sky.test.mjs",
         (re.compile(r"(assert\.equal\(NAMES\.length, )(\d+)(\))"), one_more, 1))
    edit(root, "crates/server/src/theme.rs",
         (re.compile(r"(assert_eq!\(names\.len\(\), )(\d+)(\))"), one_more, 1))


def name(root):
    """What people see. The data folder and the programs keep their names:
    the app, its server and Gentle Shell find each other by them."""
    edit(root, "packaging/macos/Info.plist",
         (OFFICIAL, NAME, None),
         (re.compile(r"(<key>CFBundleIdentifier</key>\s*<string>)[^<]+"), rf"\g<1>{BUNDLE_ID}", 1))
    edit(root, "packaging/macos/bundle.sh", (OFFICIAL, NAME, None))
    edit(root, "crates/app/src/app/mod.rs",
         (f'title: Some("{OFFICIAL}".into())', f'title: Some("{NAME}".into())', 1),
         (f'name: "{OFFICIAL}".into()', f'name: "{NAME}".into()', 1))
    edit(root, "crates/app/src/features/settings/pages/about.rs",
         (f'section(IconName::Info, "{OFFICIAL}")', f'section(IconName::Info, "{NAME}")', 1))
    for language in ("en", "es"):
        edit(root, f"crates/core/locales/{language}.json",
             (re.compile(rf'("menu\.quit": ".*){OFFICIAL}'), rf"\g<1>{NAME}", 1),
             (f'"settings.nav.about.app": "{OFFICIAL} GPUI"', f'"settings.nav.about.app": "{NAME}"', 1))
    web = "crates/server/web"
    edit(root, f"{web}/index.html",
         (f'content="{OFFICIAL}"', f'content="{NAME}"', 1),
         (f"<title>{OFFICIAL}</title>", f"<title>{NAME}</title>", 1))
    edit(root, f"{web}/manifest.webmanifest", (f'name": "{OFFICIAL}"', f'name": "{NAME}"', 2))
    edit(root, f"{web}/app.js",
         (f"'{OFFICIAL}'", f"'{NAME}'", None),
         (f"· {OFFICIAL}`", f"· {NAME}`", None))
    # Its own cache name, so a phone that had the official page drops its icons.
    edit(root, f"{web}/sw.js",
         (f"'{OFFICIAL}'", f"'{NAME}'", None),
         ("const CACHE = 'gentle-shell-", "const CACHE = 'wahh-shell-", 1))


def pictures(root):
    """The dragon where the app draws the rose, the name in pixel letters
    beside it, and blue where the banner is pink by default."""
    art = json.loads((HERE / "theme/banner.json").read_text(encoding="utf-8"))
    dragon = (HERE / "theme/dragon.rs").read_text(encoding="utf-8")
    changes = []
    for const, lines in art.items():
        quoted = "".join(f"    {json.dumps(line, ensure_ascii=False)},\n" for line in lines)
        block = re.compile(rf'(const {const}: &\[&str\] = &\[\n)(?:    ".*",\n)+(\];)')
        changes.append((block, lambda m, quoted=quoted: m[1] + quoted + m[2], 1))
    pink = "Self::Pink => (c(255, 118, 195), c(255, 118, 195), c(120, 45, 80))"
    blue = "Self::Pink => (c(52, 122, 255), c(52, 122, 255), c(18, 44, 100))"
    edit(root, "crates/app/src/shared/banner.rs", *changes, (pink, blue, 1),
         # Half again the rose's height, from art with three times its rows.
         ("let dot = scale / 2.0;", "let dot = scale / 4.0;", 1),
         # Smooth lines instead of the art's dots, which only give the size.
         (re.compile(r"            let \(sin, cos\) = sway\.sin_cos\(\);\n.*?\n            \}\);\n(?=        \},\n    \)\n    \.w\(rose_size\.width\))", re.S),
          """            let _ = sway;
            let color = Hsla { a: smoothstep(reveal / BLOOM_UNTIL), ..rose_base };
            let (left, top) = (f32::from(bounds.origin.x), f32::from(bounds.origin.y) + bob);
            paint_dragon(window, left, top, ART.rose_size.1 as f32 * dot, color);
""", 1),
         (re.compile(r"            let side = px\(\(dot \* 0\.55\)\.max\(1\.0\)\);\n.*?\n            \}\);\n(?=        \},\n    \)\n    \.w\(px\(width as f32 \* dot\)\))", re.S),
          """            let _ = dots;
            let (left, top) = (f32::from(bounds.origin.x), f32::from(bounds.origin.y));
            paint_dragon(window, left, top, height, color);
""", 1),
         ("use gpui_kit::prelude::FluentBuilder as _;\n", dragon + "use gpui_kit::prelude::FluentBuilder as _;\n", 1))
    edit(root, "crates/app/src/shared/surge.rs",
         (re.compile(r"        for &\(x, y\) in dots \{\n.*?\n        \}\n", re.S),
          "        let _ = (dots, side);\n        banner::paint_dragon(window, left, top, height, ink);\n", 1))
    # A new session always shows the dragon alone, whatever banner.json says:
    # that file is the terminal's too. What it grows, it takes from above.
    edit(root, "crates/app/src/features/session/mod.rs",
         ("banner: crate::shared::banner::read_config(&pi_rpc::resolve_homes().config),",
          "banner: crate::shared::banner::BannerConfig { show_text_logo: false, ..Default::default() },", 1))
    edit(root, "crates/app/src/features/session/view.rs",
         (re.compile(r"\.pt\(rems\(80\. / 16\.\)\)(?=\s*\.child\(crate::shared::banner::banner\()"),
          ".pt(rems((80. - 17. * scale) / 16.))", 1))
    # The phone's small mark, in single strokes.
    mark = (HERE / "icons/mark.svg").read_text(encoding="utf-8").strip()
    edit(root, "crates/server/web/index.html",
         (re.compile(r'<symbol id="i-mark".*?</symbol>'), lambda _: mark, 1))


def entrance(root):
    """The dragon drawing itself, alone, instead of the kisses and the word."""
    file = root / "crates/app/src/features/welcome/finale.rs"
    text = file.read_text(encoding="utf-8") if file.is_file() else ""
    # What the rest of the app uses of it.
    for used in ("pub(super) const FINALE: Duration", "pub(super) const DISSOLVE: f32",
                 "pub(super) fn render(config: BannerConfig) -> impl IntoElement"):
        if used not in text:
            errors.append(f"features/welcome/finale.rs: no {used!r} any more")
    shutil.copy(HERE / "theme/finale.rs", file)


def typing(root):
    """Blue Glitch's glyphs rise from the caret instead of kisses."""
    kisses = root / "crates/app/src/shared/kisses.rs"
    if kisses.is_file():
        with kisses.open("a", encoding="utf-8") as out:
            out.write((HERE / "theme/glyphs.rs").read_text(encoding="utf-8"))
    edit(root, "crates/app/src/features/session/view/composer.rs",
         ("use crate::shared::kisses::{HEART, LIPS, noise, paint_sprite};",
          "use crate::shared::kisses::{noise, paint_glyph};", 1),
         ("move |_, _, window, _| {\n                    let mut flying = false;",
          "move |_, _, window, cx| {\n                    let mut flying = false;", 1),
         (re.compile(r"                        let dot = \(1\.1 \+ .*?\n                        \);\n(?=                    \}\n                    // Only the layer)", re.S),
          """                        let tall = (11. + 4. * noise(i, 3)) * (0.5 + 0.5 * grow);
                        let alpha = if age > 0.55 { (1. - age) / 0.45 } else { 1. };
                        paint_glyph(window, cx, i, age, at, tall, ui::petal().opacity(alpha));
""", 1))
    words = {
        "en": ("Typing kisses", "Typing glyphs", "Kisses float up", "Glyphs float up",
               "No kisses while typing.", "No glyphs while typing."),
        "es": ("Besos al escribir", "Letras al escribir", "Los besos suben", "Las letras suben",
               "Sin besos al escribir.", "Sin letras al escribir."),
    }
    for language, (title, new_title, on, new_on, off, new_off) in words.items():
        edit(root, f"crates/core/locales/{language}.json",
             (f'typing_kisses": "{title}"', f'typing_kisses": "{new_title}"', 1),
             (f'summary_auto": "{on}', f'summary_auto": "{new_on}', 1),
             (f'summary_off": "{off}"', f'summary_off": "{new_off}"', 1))
    edit(root, "crates/core/src/typing_kisses.rs",
         ('"Kisses float up', '"Glyphs float up', 1),
         ('"No kisses while typing."', '"No glyphs while typing."', 1))


def window(root):
    """No close, minimize and zoom buttons on macOS: its own title bar, which
    holds them, is hidden. Only moved away, macOS puts them back at times."""
    opened = "            move |window, cx| {\n                let workspace = cx.new(|cx| Workspace::new(folder"
    edit(root, "crates/app/src/app/mod.rs",
         (opened, opened.replace("{\n", "{\n                window.set_native_titlebar_visibility(false);\n", 1), 1))
    # The title bar starts where the buttons were.
    height = ".h(rems(TITLE_BAR_HEIGHT / 16.))\n                    .bg(gpui_kit::transparent_black())\n"
    edit(root, "crates/app/src/features/workspace/render.rs",
         (height, height + "                    .pl(px(12.))\n", 1))


def updater(root):
    edit(root, "crates/app/src/features/app_update/mod.rs",
         (f"https://github.com/{OFFICIAL_REPO}/releases", f"https://github.com/{REPO}/releases", 1))
    edit(root, "crates/app/src/features/app_update/network.rs",
         (f"https://api.github.com/repos/{OFFICIAL_REPO}/releases",
          f"https://api.github.com/repos/{REPO}/releases", 1))


def icons(root):
    for folder, target in (("desktop", "packaging/icons"), ("phone", "crates/server/web")):
        for file in sorted((HERE / "icons" / folder).iterdir()):
            if not (root / target / file.name).is_file():
                errors.append(f"{target}/{file.name}: upstream has no such icon any more")
                continue
            shutil.copy(file, root / target)
    # The layered icon, for the Dock to draw in the person's icon style. The
    # .icns stays for a macOS that doesn't know it.
    shutil.copy(HERE / "icons/Assets.car", root / "packaging/icons")
    copy = 'cp packaging/icons/AppIcon.icns "$app/Contents/Resources/AppIcon.icns"\n'
    edit(root, "packaging/macos/bundle.sh",
         (copy, copy + 'cp packaging/icons/Assets.car "$app/Contents/Resources/Assets.car"\n', 1))
    icon = "\t<key>CFBundleIconFile</key>\n"
    edit(root, "packaging/macos/Info.plist",
         (icon, "\t<key>CFBundleIconName</key>\n\t<string>AppIcon</string>\n" + icon, 1))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    if not (root / "crates/app/Cargo.toml").is_file():
        sys.exit(f"{root} is not a gentle-shell-gpui checkout")
    for step in (scene, name, pictures, entrance, typing, window, updater, icons):
        step(root)
    if errors:
        sys.exit("Upstream changed what these edits rely on:\n- " + "\n- ".join(errors))
    print(f"{NAME}: applied")


main()
