#!/usr/bin/env bash
set -euo pipefail

DOTFILES_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OS="$(uname -s)"
RUN_BREW=true
STOW_FLAGS=(--ignore='\.DS_Store$' --ignore='\.example$')

for arg in "$@"; do
  case "$arg" in
    --no-brew) RUN_BREW=false ;;
    --dry-run) STOW_FLAGS+=("-n" "-v") ;;
    -h|--help)
      echo "Usage: ./install.sh [--no-brew] [--dry-run]"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 1
      ;;
  esac
done

# 1. Homebrew packages
if $RUN_BREW; then
  "$DOTFILES_DIR/brew.sh"
fi

# Ensure brew binaries are on PATH
if [[ -x /opt/homebrew/bin/brew ]]; then
  eval "$(/opt/homebrew/bin/brew shellenv)"
elif [[ -x /home/linuxbrew/.linuxbrew/bin/brew ]]; then
  eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"
fi

if ! command -v stow >/dev/null 2>&1; then
  echo "Error: GNU Stow is not installed. Run without --no-brew or install stow first." >&2
  exit 1
fi

# 2. Stow shared packages (macOS + Linux/WSL)
COMMON_PACKAGES=(
  bin
  herdr
  lazygit
  nvim
  starship
  tmux
  yazi
  zshrc
)

# Agent packages use --no-folding so runtime state (sessions, history, auth) stays local
AGENT_PACKAGES=(
  agents
  claude
  pi
  opencode
)

echo ">>>> Stowing common packages"
stow -R "${STOW_FLAGS[@]}" -d "$DOTFILES_DIR" -t "$HOME" "${COMMON_PACKAGES[@]}"

echo ">>>> Stowing agent packages"
stow -R --no-folding "${STOW_FLAGS[@]}" -d "$DOTFILES_DIR" -t "$HOME" "${AGENT_PACKAGES[@]}"

# 3. OS-specific packages
if [[ "$OS" == "Darwin" ]]; then
  MACOS_PACKAGES=(
    aerospace
    ghostty
    kitty
    nushell
    zathura
  )
  echo ">>>> Stowing macOS packages"
  stow -R "${STOW_FLAGS[@]}" -d "$DOTFILES_DIR" -t "$HOME" "${MACOS_PACKAGES[@]}"
elif [[ "$OS" == "Linux" ]]; then
  echo ">>>> Linking Linux/WSL Nushell config"
  mkdir -p "$HOME/.config/nushell"
  for f in config.nu env.nu; do
    ln -sfn "$DOTFILES_DIR/nushell/Library/Application Support/nushell/$f" "$HOME/.config/nushell/$f"
  done
fi

# 4. Sync canonical ~/.agents/skills into Claude, Pi, and OpenCode
link_agent_skills() {
  local src_root="$HOME/.agents/skills"
  [[ -d "$src_root" ]] || return 0

  local targets=(
    "$HOME/.claude/skills:../../.agents/skills"
    "$HOME/.pi/agent/skills:../../../.agents/skills"
    "$HOME/.config/opencode/skills:../../../.agents/skills"
  )

  for entry in "${targets[@]}"; do
    local tdir="${entry%%:*}"
    local rel="${entry##*:}"
    mkdir -p "$tdir"

    # Remove broken symlinks
    find "$tdir" -maxdepth 1 -type l ! -exec test -e {} \; -delete

    # Link every skill from ~/.agents/skills
    for skill_path in "$src_root"/*; do
      [[ -d "$skill_path" ]] || continue
      local name
      name="$(basename "$skill_path")"
      if [[ ! -e "$tdir/$name" && ! -L "$tdir/$name" ]]; then
        ln -s "$rel/$name" "$tdir/$name"
      fi
    done
  done
}

echo ">>>> Syncing agent skills"
link_agent_skills

# 5. Remind about local-only secret configs
if [[ ! -f "$HOME/.config/opencode/opencode.json" && -f "$DOTFILES_DIR/opencode/.config/opencode/opencode.json.example" ]]; then
  echo "Note: Copy opencode/.config/opencode/opencode.json.example to ~/.config/opencode/opencode.json and add your tokens."
fi

echo ">>>> Done!"
