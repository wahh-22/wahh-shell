#!/usr/bin/env bash
# For a person to run, in their own terminal. Makes the certificate wahh-shell
# is signed with and hands it to GitHub as the repository's encrypted secrets.
# No copy is kept on this Mac and nothing of it is printed. macOS knows the app
# by this certificate, so replacing it costs the permissions once more.
#
#   scripts/certificate.sh           make it, only if the repository has none
#   scripts/certificate.sh --renew   replace it
set -euo pipefail

repo=wahh-22/wahh-shell
openssl=/usr/bin/openssl # macOS's own: `security` reads what it packs

GH_TOKEN="$(gh auth token --user "${repo%%/*}")"
export GH_TOKEN
if [[ "${1:-}" != --renew ]] && gh secret list -R "$repo" --json name --jq '.[].name' | grep -qx SIGNING_IDENTITY; then
  echo "$repo has a certificate already; --renew replaces it" >&2
  exit 1
fi

umask 077
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cat > "$work/request.conf" <<'CONF'
[req]
distinguished_name = name
x509_extensions = use
prompt = no
[name]
CN = wahh-shell
[use]
basicConstraints = critical, CA:false
keyUsage = critical, digitalSignature
extendedKeyUsage = critical, codeSigning
CONF
"$openssl" req -x509 -newkey rsa:3072 -sha256 -days 7300 -nodes -config "$work/request.conf" \
  -keyout "$work/identity.key" -out "$work/identity.crt" 2>/dev/null
"$openssl" rand -hex 24 > "$work/password"
"$openssl" pkcs12 -export -name wahh-shell -inkey "$work/identity.key" -in "$work/identity.crt" \
  -out "$work/identity.p12" -passout "file:$work/password"

# The password last: a build needs both, so it never finds a new one alone.
base64 < "$work/identity.p12" | gh secret set SIGNING_IDENTITY -R "$repo"
tr -d '\n' < "$work/password" | gh secret set SIGNING_PASSWORD -R "$repo"
echo "Done. The certificate's public fingerprint:"
"$openssl" x509 -in "$work/identity.crt" -noout -fingerprint -sha1
