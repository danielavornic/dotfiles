# dotfiles

Personal development environment managed with **GNU Stow** and **Homebrew**, supporting both **macOS** and **Linux / WSL**.

## Stack

- **Package manager:** [Homebrew](https://brew.sh) via [Brewfile](Brewfile) (`if OS.mac?` guards macOS-only casks and fonts)
- **Window manager (macOS):** [AeroSpace](https://github.com/nikitabobko/AeroSpace)
- **Terminals:** [Ghostty](https://ghostty.org/), [Kitty](https://sw.kovidgoyal.net/kitty/)
- **Multiplexers:** [Herdr](https://herdr.dev), [tmux](https://github.com/tmux/tmux)
- **Shells & prompt:** [Nushell](https://www.nushell.sh/), Zsh, [Starship](https://starship.rs/)
- **Editor:** [Neovim](https://neovim.io)
- **File & Git tools:** [Yazi](https://yazi-rs.github.io/), [Lazygit](https://github.com/jesseduffield/lazygit), [Zathura](https://pwmt.org/projects/zathura/), custom scripts in [bin/](bin/bin)
- **AI agents:** [Claude Code](https://claude.ai/code), [Pi](https://pi.dev), [OpenCode](https://opencode.ai)
  - [agents/.agents/skills](agents/.agents/skills) is the single source of truth for shared skills, synced into `~/.claude/skills`, `~/.pi/agent/skills`, and `~/.config/opencode/skills` by [install.sh](install.sh)
  - Agent packages are stowed with `--no-folding` so local runtime state (`sessions/`, `history.jsonl`, `auth.json`, `opencode.json`) stays untracked

## Install

```bash
git clone https://github.com/<your-username>/dotfiles.git ~/dotfiles
cd ~/dotfiles
./install.sh
```

### Useful flags

```bash
# Re-stow configs and re-sync agent skills without running Homebrew
./install.sh --no-brew

# Preview Stow changes without modifying the filesystem
./install.sh --no-brew --dry-run
```

## Notes

- **Secrets:** `~/.config/opencode/opencode.json` contains private MCP tokens and is intentionally excluded. Copy [opencode/.config/opencode/opencode.json.example](opencode/.config/opencode/opencode.json.example) to `~/.config/opencode/opencode.json` and fill in your credentials.
- **WSL / Linux:** `./install.sh` skips macOS-only packages (`aerospace`, `ghostty`, `kitty`) and links Nushell configs into `~/.config/nushell/`.
