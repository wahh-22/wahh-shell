# wahh-shell

A personal build of [Gentle Shell desktop](https://github.com/Gentleman-Programming/gentle-shell-gpui) for Apple silicon. It follows the official releases by itself.

> **Unofficial.** Not affiliated with or endorsed by Gentle Shell, whose name and logos are trademarks of Alan Buscaglia. Report problems with this build here, not there.

## What changes

- **Blue Glitch** is one of the app's own animated themes, so it also moves on the phone, where it is far more crowded.
- **Name and icons**, on the Mac and on the phone, with a blue dragon where the app draws its rose. A new session always shows it, even when `banner.json` hides the terminal's banner.
- **The entrance** is the dragon drawing its own outline, and Blue Glitch's glyphs rise from the caret as you type, instead of kisses. Configuration still turns those off.
- **No window buttons** on macOS (close, minimize, zoom): use the keyboard or the menu.
- **Updates** come from this repository's releases.

The data folder and the programs keep their official names, so it opens with the settings, workspaces and sessions you already have. Only one of the two apps runs at a time.

## How it follows the official app

Twice an hour, [a workflow](.github/workflows/release.yml) looks for a new official release. It downloads that code, applies [`scripts/apply.py`](scripts/apply.py), tests it, builds it and publishes it here under the same version. The app then shows its usual **Update** button.

If the official code changed something these edits rely on, nothing is published and an issue is opened. Fix `apply.py`, run the workflow by hand and close the issue.

The updater only compares versions. A change of ours alone doesn't show as an update: run the workflow with **rebuild** and install the `.dmg`.

GitHub may skip its own schedule for a long time. [`scripts/update.sh`](scripts/update.sh) does the same check from a computer signed in with `gh`: a bot of the app, made by [`scripts/bot.py`](scripts/bot.py), runs it every day and says nothing when nothing is new.

## Permissions that last

macOS ties screen recording, accessibility and the microphone to an app's signature. Every version is signed with the same self-made certificate ([`scripts/sign.sh`](scripts/sign.sh)), so they survive an update. It isn't Apple's: an app downloaded by hand still has to be allowed the first time.

The certificate lives only in this repository's encrypted secrets. [`scripts/certificate.sh`](scripts/certificate.sh) makes it, run once by a person. Replacing it costs the permissions once more.

## Change something

| What | Where |
| --- | --- |
| Name | `NAME` in `scripts/apply.py` (also the `.app` path in the workflow) |
| Icons and welcome banner | `scripts/icons.py` draws `icons/desktop`, `icons/Assets.car` (the Dock's, in your icon style; needs Xcode 26 or newer), `icons/phone`, `theme/banner.json` and `theme/dragon.rs`; the phone's small mark is `icons/mark.svg` |
| Theme | `theme/` |

Try it on this Mac (Rust, Xcode's command line tools and Node):

```sh
git clone --depth 1 --branch "$(cat LAST_BUILT)" https://github.com/Gentleman-Programming/gentle-shell-gpui upstream
python3 scripts/apply.py upstream
cd upstream && packaging/macos/bundle.sh aarch64-apple-darwin "$(sed 's/^v//' ../LAST_BUILT)"
```

## License

[MIT](LICENSE), as the original. The dragon is traced from Kali Linux's, a trademark of OffSec: it is here for personal use, isn't covered by that license and implies no affiliation.
