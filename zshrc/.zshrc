# Initialize Homebrew (macOS Apple Silicon or Linux/WSL)
if [[ -x /opt/homebrew/bin/brew ]]; then
  eval "$(/opt/homebrew/bin/brew shellenv)"
elif [[ -x /home/linuxbrew/.linuxbrew/bin/brew ]]; then
  eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"
fi

# .NET SDK and global tools (Power Platform CLI)
if [[ -d "$HOME/.dotnet" ]]; then
  export DOTNET_ROOT="$HOME/.dotnet"
  export PATH="$HOME/.dotnet:$HOME/.dotnet/tools:$PATH"
  export DOTNET_CLI_TELEMETRY_OPTOUT=1
fi

if [[ -o interactive && -t 0 && -z $CLAUDECODE && -z $NO_NU && -z $ZSH_EXECUTION_STRING ]] && command -v nu >/dev/null 2>&1; then
  exec "$(command -v nu)"
fi

export PATH="$HOME/.local/bin:$HOME/bin:$PATH"

export ZSH="$HOME/.oh-my-zsh"

plugins=(git zsh-autosuggestions zsh-syntax-highlighting vi-mode)
VI_MODE_RESET_PROMPT_ON_MODE_CHANGE=true
VI_MODE_SET_CURSOR=true

[[ -f "$ZSH/oh-my-zsh.sh" ]] && source "$ZSH/oh-my-zsh.sh"

command -v fnm >/dev/null 2>&1 && eval "$(fnm env --use-on-cd --shell zsh)"

export PATH="$PATH:/usr/local/bin:/opt/nvim/"

export STARSHIP_CONFIG="$HOME/.config/starship/starship.toml"
command -v starship >/dev/null 2>&1 && eval "$(starship init zsh)"

alias y='yazi'

# bun completions
[ -s "$HOME/.bun/_bun" ] && source "$HOME/.bun/_bun"
# bun
export BUN_INSTALL="$HOME/.bun"
export PATH="$BUN_INSTALL/bin:$PATH"

alias tt='timetrace'

[ -f ~/.fzf.zsh ] && source ~/.fzf.zsh

export PATH="$PATH:$HOME/go/bin:/usr/local/go/bin"

alias oo="cd ~/Library/Mobile\ Documents/iCloud~md~obsidian/Documents/DanaGardens"

alias ls='eza -l --icons --group-directories-first --color=always'

[[ $(uname) == "Linux" ]] && alias fd="fdfind" && alias cat="batcat"
[[ $(uname) == "Darwin" ]] && alias cat="bat"

alias szsh="source ~/.zshrc"
alias oc="opencode"

# for my linux setup
alias telegram='~/Downloads/Telegram/Telegram'

# pnpm
if [[ "$OSTYPE" == darwin* ]]; then
  export PNPM_HOME="$HOME/Library/pnpm"
else
  export PNPM_HOME="$HOME/.local/share/pnpm"
fi
case ":$PATH:" in
  *":$PNPM_HOME:"*) ;;
  *) export PATH="$PNPM_HOME:$PATH" ;;
esac
# pnpm end

# >>> conda initialize >>>
# !! Contents within this block are managed by 'conda init' !!
__conda_setup="$('/opt/miniconda3/bin/conda' 'shell.zsh' 'hook' 2> /dev/null)"
if [ $? -eq 0 ]; then
    eval "$__conda_setup"
else
    if [ -f "/opt/miniconda3/etc/profile.d/conda.sh" ]; then
        . "/opt/miniconda3/etc/profile.d/conda.sh"
    else
        export PATH="/opt/miniconda3/bin:$PATH"
    fi
fi
unset __conda_setup
# <<< conda initialize <<<

pish() {
  ~/.bun/bin/bun ~/Projects/pish/src/cli.ts "$@"
}

if command -v nvim >/dev/null 2>&1; then
  export VISUAL="$(command -v nvim)"
  export EDITOR="$(command -v nvim)"
fi

# Dev containers for the current folder: dc-up, dc-run claude, dc-sh, dc-down, ...
[[ -r "$HOME/dotfiles/zshrc/devcontainer.zsh" ]] && source "$HOME/dotfiles/zshrc/devcontainer.zsh"

# Railpen harness: the dc-* functions pinned to harness-agent, from any folder
export RAILPEN_HA="$HOME/railpen_dev1/harness-agent"
alias rp-up='DC_WORKSPACE=$RAILPEN_HA dc-up'
alias rp-claude='DC_WORKSPACE=$RAILPEN_HA dc-exec claude'
alias rp-sh='DC_WORKSPACE=$RAILPEN_HA dc-sh'
alias rp-rebuild='DC_WORKSPACE=$RAILPEN_HA dc-rebuild'
alias rp-down='DC_WORKSPACE=$RAILPEN_HA dc-down'
alias rp-forward='DC_WORKSPACE=$RAILPEN_HA dc-forward'
# Credential proxy (rp-up starts it; reload after editing ~/.config/railpen/cred-proxy.env)
alias rp-proxy-reload='docker compose -f "$RAILPEN_HA/proxy/compose.yaml" up --detach --force-recreate --wait'
alias rp-proxy-status='docker ps --filter name=railpen-cred-proxy --format "{{.Names}} {{.Status}}"'
alias rp-proxy-logs='docker logs --tail 50 -f railpen-cred-proxy'
export RAILPEN_KB_PATH="/mnt/c/Users/DanVor/OneDrive - Softwire Technology Limited/Consulting - Low Code Citizen Developer Accelerator Programme"
[[ -r ~/.config/railpen/secrets.env ]] && source ~/.config/railpen/secrets.env   # RAILPEN_GITLAB_TOKEN

# Linux-only: Hunk (https://hunk.dev)
if [[ "$OSTYPE" == linux* ]]; then
  export PATH="$HOME/.hunk/bin:$PATH"
fi

# herdr-automatic-rename: live tab naming hook
for _f in $HOME/.config/herdr/plugins/github-installations/herdr-automatic-rename-*/*/checkout/shell/hook.zsh(N) \
          $HOME/.config/herdr/plugins/github/herdr-automatic-rename-*/shell/hook.zsh(N); do
  source $_f; break
done

# zoxide must be initialised last (its doctor checks this)
command -v zoxide >/dev/null 2>&1 && eval "$(zoxide init zsh)" && alias cd='z'
