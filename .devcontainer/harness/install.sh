#!/bin/sh
# Installs what the harness needs while the container is built, as root. The versions of just
# and gh are pinned here, each with the checksums that its publisher names:
#   just    SHA256SUMS of the release at https://github.com/casey/just/releases
#   gh      gh_<version>_checksums.txt of the release at https://github.com/cli/cli/releases
# Claude Code comes in its newest version, and then updates itself.
set -eu

stop() {
  echo "harness: $1" >&2
  exit 1
}

# As root, Claude Code refuses to work without prompts, and what is written into the project
# belongs to root on the host too.
[ "${_REMOTE_USER:-root}" != root ] || stop "the container's user is root. Set \"remoteUser\" in devcontainer.json to another user. If the image has none, the feature ghcr.io/devcontainers/features/common-utils creates one."
# Not $_REMOTE_USER_HOME: it is empty when another feature has only just created the user.
home=$(getent passwd "$_REMOTE_USER" | cut -d: -f6)
[ -n "$home" ] || stop "the image has no user $_REMOTE_USER. The feature ghcr.io/devcontainers/features/common-utils creates one."

just=1.60.0
gh=2.108.0

case "$(uname -m)" in
  x86_64)
    just_file=x86_64 just_sum=c8f0c3c43a4ad4061857a491dce23427f2828f24cff2ebb6dd8d8024ba79a131
    gh_file=amd64 gh_sum=09e70fd99387e52be0194131aafbac111d3404970ccc0a936f77654bba5f691e
    ;;
  aarch64)
    just_file=aarch64 just_sum=0f87f3faa0b6de4316e75e599543d9011476299702015191ad085870466125ca
    gh_file=arm64 gh_sum=46bb1b078dc84ce817b6a14dc1eeb3e1d7c7e6c16f61a84b73ed8a2f4466df02
    ;;
  *) stop "no tools for a $(uname -m) processor." ;;
esac

# From the distribution, only what the image doesn't have yet.
packages=
command -v curl >/dev/null || packages="$packages curl ca-certificates"
command -v git >/dev/null || packages="$packages git ca-certificates"
python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null || packages="$packages python3"
if [ -n "$packages" ]; then
  command -v apt-get >/dev/null || stop "missing:$packages. The image isn't based on Debian or Ubuntu: install them in another way."
  apt-get update
  # shellcheck disable=SC2086 # one argument per package
  DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends $packages
  rm -rf /var/lib/apt/lists/*
fi
python3 - <<'END' || stop "the image's Git or Python is too old, or an old one comes first in the PATH. The harness needs Git 2.31 and Python 3.9: take a newer image."
import re, subprocess, sys
git = re.search(r"(\d+)\.(\d+)", subprocess.run(["git", "version"], stdout=subprocess.PIPE).stdout.decode())
sys.exit(sys.version_info < (3, 9) or (int(git[1]), int(git[2])) < (2, 31))
END

temporary=$(mktemp -d)
trap 'rm -rf "$temporary"' EXIT

# download URL SHA256 NAME
download() {
  curl -fsSL --retry 5 --retry-all-errors -o "$temporary/$3" "$1"
  echo "$2  $temporary/$3" | sha256sum -c - || stop "$1 isn't what its publisher released."
}

download "https://github.com/casey/just/releases/download/$just/just-$just-$just_file-unknown-linux-musl.tar.gz" "$just_sum" just.tar.gz
tar -xzf "$temporary/just.tar.gz" -C "$temporary" just
install -m 755 "$temporary/just" /usr/local/bin/just

download "https://github.com/cli/cli/releases/download/v$gh/gh_${gh}_linux_$gh_file.tar.gz" "$gh_sum" gh.tar.gz
tar -xzf "$temporary/gh.tar.gz" -C "$temporary" --strip-components=2 "gh_${gh}_linux_$gh_file/bin/gh"
install -m 755 "$temporary/gh" /usr/local/bin/gh

# Claude Code, with Anthropic's own installer, which checks what it downloads. It belongs to
# the container's user, or it couldn't update itself. What the installer writes besides stays
# out of the volume.
curl -fsSL --retry 5 --retry-all-errors -o "$temporary/claude.sh" https://claude.ai/install.sh
chmod 755 "$temporary" "$temporary/claude.sh"
attempt=1
until su "$_REMOTE_USER" -c "unset CLAUDE_CONFIG_DIR; HOME='$home' bash '$temporary/claude.sh' latest"; do
  [ "$attempt" -lt 3 ] || stop "Claude Code couldn't be installed."
  attempt=$((attempt + 1))
done
ln -sf "$home/.local/bin/claude" /usr/local/bin/claude

# Git pushes with gh's login, also to a remote that is written for SSH. In the system's
# settings: a home folder doesn't outlast the container.
git config --system --add credential.https://github.com.helper '!gh auth git-credential'
# The last address is there against settings of the developer's own that turn HTTPS into SSH.
for address in git@github.com: ssh://git@github.com/ https://github.com/; do
  git config --system --add url.https://github.com/.insteadOf "$address"
  git config --system --add url.https://github.com/.pushInsteadOf "$address"
done

# A new volume takes over these folders with their permissions. Writable by everyone, since
# the user's number can still change after this: to the one of the developer on the host.
mkdir -p /var/lib/harness/claude /var/lib/harness/gh
chmod 1777 /var/lib/harness /var/lib/harness/claude /var/lib/harness/gh
