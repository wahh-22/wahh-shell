#!/usr/bin/env bash
# Signs a built wahh-shell with its own certificate and packs it again. With
# the ad-hoc signature the build gives it, macOS takes every version for
# another app and forgets the permissions it had. GitHub runs this.
#
#   SIGNING_IDENTITY=... SIGNING_PASSWORD=... scripts/sign.sh <folder>
#
# <folder> has gentle-shell-gpui-<version>-macos-aarch64.zip; that zip, the
# .dmg and SHA256SUMS are written anew in it.
set -euo pipefail

folder="$(cd "$1" && pwd)"
zip="$(ls "$folder"/gentle-shell-gpui-*-macos-aarch64.zip)"
if [[ -z "${SIGNING_IDENTITY:-}" || -z "${SIGNING_PASSWORD:-}" ]]; then
  echo "::error::no certificate: a person has to run scripts/certificate.sh" >&2
  exit 1
fi

umask 077
work="$(mktemp -d)"
keychain="$work/signing.keychain-db"
trap 'security delete-keychain "$keychain" 2>/dev/null || true; rm -rf "$work"' EXIT

# A keychain of its own, gone at the end.
lock="$(/usr/bin/openssl rand -hex 24)"
security create-keychain -p "$lock" "$keychain"
security set-keychain-settings "$keychain"
security unlock-keychain -p "$lock" "$keychain"
printf '%s' "$SIGNING_IDENTITY" | base64 -D > "$work/identity.p12"
security import "$work/identity.p12" -k "$keychain" -P "$SIGNING_PASSWORD" -T /usr/bin/codesign >/dev/null
rm "$work/identity.p12"
unset SIGNING_IDENTITY SIGNING_PASSWORD
security set-key-partition-list -S apple-tool:,apple: -s -k "$lock" "$keychain" >/dev/null
# codesign looks for the certificate in the search list.
security list-keychains -d user -s "$keychain" login.keychain-db
identity="$(security find-identity -p codesigning "$keychain" | awk '/wahh-shell/ { print $2; exit }')"
[[ -n "$identity" ]] || { echo "::error::the certificate can't sign code" >&2; exit 1; }

umask 022
mkdir "$work/app"
ditto -x -k "$zip" "$work/app"
app="$work/app/wahh-shell.app"
# Known by its name and this certificate, whatever the version holds.
sign() { # <path> <identifier>
  codesign --force --sign "$identity" --keychain "$keychain" --timestamp=none --identifier "$2" \
    --requirements "=designated => identifier \"$2\" and certificate leaf = H\"$identity\"" "$1"
}
bundle_id="$(plutil -extract CFBundleIdentifier raw "$app/Contents/Info.plist")"
sign "$app/Contents/MacOS/gentle-shell-server" "$bundle_id.server"
sign "$app" "$bundle_id"
codesign --verify --deep --strict "$app"
codesign --display --requirements - "$app" 2>&1 | grep designated

# Packed as upstream's packaging/macos/bundle.sh does.
rm -f "$zip" "${zip%.zip}.dmg"
ditto -c -k --norsrc --noextattr --noacl --keepParent "$app" "$zip"
mkdir "$work/disk"
ditto --norsrc --noextattr --noacl "$app" "$work/disk/wahh-shell.app"
ln -s /Applications "$work/disk/Applications"
hdiutil create -quiet -volname wahh-shell -srcfolder "$work/disk" -ov -format UDZO "${zip%.zip}.dmg"
cd "$folder"
shasum -a 256 gentle-shell-gpui-*.zip gentle-shell-gpui-*.dmg | tee SHA256SUMS
