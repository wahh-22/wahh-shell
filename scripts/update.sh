#!/usr/bin/env bash
# Is there an official release wahh-shell hasn't been built from? Then asks
# GitHub to build it. For whoever checks from outside GitHub's own schedule.
#
#   scripts/update.sh          check, and start the build when one is due
#   scripts/update.sh --quiet  the same for the app's bot: with nothing new, it
#                          closes the bot's session instead of answering
#   scripts/update.sh --wait   wait for the build under way, up to 90 minutes
#
# The first word of the last line is the outcome: CURRENT, STARTED, RUNNING,
# BLOCKED, PUBLISHED or FAILED.
set -euo pipefail

mine=wahh-22/wahh-shell
official=Gentleman-Programming/gentle-shell-gpui

# The owner's sign-in, whichever account gh has active.
GH_TOKEN="$(gh auth token --user "${mine%%/*}")"
export GH_TOKEN

latest() { gh api "repos/$1/releases/latest" --jq .tag_name; }
active() {
  gh run list -R "$mine" --workflow release.yml --limit 10 --json databaseId,status \
    --jq '[.[] | select(.status != "completed")][0].databaseId // empty'
}

if [[ "${1:-}" == --wait ]]; then
  # One just started takes some seconds to be listed.
  for _ in $(seq 1 12); do
    run="$(active)"
    [[ -n "$run" || "$(latest "$official")" == "$(latest "$mine")" ]] && break
    sleep 5
  done
  if [[ -n "$run" ]]; then
    for _ in $(seq 1 180); do
      [[ "$(gh run view "$run" -R "$mine" --json status --jq .status)" == completed ]] && break
      sleep 30
    done
  fi
  theirs="$(latest "$official")" ours="$(latest "$mine")"
  if [[ "$theirs" == "$ours" ]]; then
    echo "PUBLISHED $ours: wahh-shell shows its Update button within 6 hours, or at Configuration > App > Check for updates"
    exit 0
  fi
  echo "FAILED $theirs: see https://github.com/$mine/issues and https://github.com/$mine/actions"
  exit 1
elif [[ $# -gt 0 && "$1" != --quiet ]]; then
  sed -n '2,11p' "$0" >&2
  exit 2
fi

theirs="$(latest "$official")" ours="$(latest "$mine")"
if [[ "$theirs" == "$ours" ]]; then
  echo "CURRENT $ours"
  if [[ "${1:-}" == --quiet ]]; then
    "$(dirname "$0")/bot.py" leave
    # The server stops this session, this script with it.
    sleep 15
  fi
elif [[ -n "$(active)" ]]; then
  echo "RUNNING $theirs: a build is already under way"
elif gh issue list -R "$mine" --state open --limit 200 --json title --jq '.[].title' | grep -qxF "$theirs could not be built"; then
  echo "BLOCKED $theirs: it failed before; see https://github.com/$mine/issues"
else
  gh workflow run release.yml -R "$mine" >/dev/null
  echo "STARTED $theirs: wahh-shell is at $ours"
fi
