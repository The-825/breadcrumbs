#!/bin/sh
# Install the CI-mirror pre-push hook into git repos. Idempotent. Never fails the caller: a setup
# script that dies here would leave a session with its other setup undone, so every problem is
# printed and the script exits 0.
#
#   sh install.sh [repo_root ...]     default: every ./*/ that is a git repo
#
# What it does:
#   1. Copies ci_mirror.py, review_gate.py and pre-push to $PREPUSH_CI_HOME (default ~/.local/share/prepush-ci).
#   2. Writes a one-line shim at <repo>/.git/hooks/pre-push for each repo, unless the repo has its
#      own core.hooksPath (it keeps its hook) or an unrelated pre-push hook (left alone, reported).
#   3. Puts the same shim in a git template directory (init.templateDir) so repos cloned later get
#      it too. An existing init.templateDir is left alone.
#   4. Installs any Node major a repo's PR workflows need that is newer than the installed one,
#      under ~/.local/node<major>, the layout ci_mirror.py looks for.
# Assumes: POSIX sh, git, Python 3.9+. Installing Node needs npm and network.
set -u

here=$(cd "$(dirname "$0")" && pwd)
dest="${PREPUSH_CI_HOME:-$HOME/.local/share/prepush-ci}"
marker='# prepush-ci shim (managed by ci-kit/prepush/install.sh)'

mkdir -p "$dest" || { echo "prepush-ci install: cannot create $dest" >&2; exit 0; }
cp "$here/ci_mirror.py" "$here/review_gate.py" "$here/pre-push" "$dest/" && chmod +x "$dest/pre-push" "$dest/ci_mirror.py" "$dest/review_gate.py" \
  || { echo "prepush-ci install: copy failed" >&2; exit 0; }

write_shim() {
  hooks_dir=$1
  mkdir -p "$hooks_dir"
  existing="$hooks_dir/pre-push"
  if [ -e "$existing" ] && ! grep -qF "$marker" "$existing"; then
    echo "prepush-ci install: $existing is not ours, left alone" >&2
    return 1
  fi
  printf '#!/bin/sh\n%s\nexec "%s/pre-push" "$@"\n' "$marker" "$dest" >"$existing" && chmod +x "$existing"
}

template="$(git config --global --get init.templateDir 2>/dev/null || true)"
if [ -z "$template" ]; then
  template="$dest/git-template"
  git config --global init.templateDir "$template"
fi
write_shim "$template/hooks" || true

if [ "$#" -eq 0 ]; then
  set -- ./*/
fi
covered=0
for repo in "$@"; do
  [ -e "$repo/.git" ] || continue
  if [ -n "$(git -C "$repo" config --local --get core.hooksPath 2>/dev/null || true)" ]; then
    echo "prepush-ci install: $repo has its own core.hooksPath, using its hook"
    continue
  fi
  hooks_dir=$(git -C "$repo" rev-parse --path-format=absolute --git-common-dir)/hooks
  write_shim "$hooks_dir" && covered=$((covered + 1))
  for major in $(cd "$repo" && python3 "$dest/ci_mirror.py" --needed-node 2>/dev/null); do
    if [ ! -x "$HOME/.local/node$major/node_modules/.bin/node" ]; then
      echo "prepush-ci install: installing Node $major for $repo"
      npm install --silent --prefix "$HOME/.local/node$major" "node@$major" >/dev/null 2>&1 \
        || echo "prepush-ci install: Node $major install failed; Node steps for $repo will be SKIPPED" >&2
    fi
  done
done
echo "prepush-ci install: hook files in $dest, shim written in $covered repo(s)"
exit 0
