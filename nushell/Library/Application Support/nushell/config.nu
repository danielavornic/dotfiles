$env.config.show_banner = false
$env.config.edit_mode = 'vi'
$env.config.cursor_shape.vi_insert = 'line'
$env.config.cursor_shape.vi_normal = 'block'
$env.config.buffer_editor = 'nvim'

alias y = yazi
alias tt = timetrace
alias oc = opencode
alias cat = bat
alias ll = eza -l --icons --group-directories-first --color=always
alias snu = exec nu

alias g = git
alias gst = git status
alias ga = git add
alias gc = git commit
alias gco = git checkout
alias gd = git diff
alias gl = git pull
alias gp = git push
alias glog = git log --oneline --graph --decorate

def --env oo [] {
  cd '~/Library/Mobile Documents/iCloud~md~obsidian/Documents/DanaGardens'
}

def --wrapped pish [...args] {
  ^bun ~/Projects/pish/src/cli.ts ...$args
}

$env.config.hooks.env_change.PWD = (
  $env.config.hooks.env_change.PWD? | default [] | append {||
    if (['.nvmrc' '.node-version' 'package.json'] | any {|f| $f | path exists }) {
      fnm use --install-if-missing --silent-if-unchanged
    }
  }
)

$env.PROMPT_INDICATOR_VI_INSERT = ""
$env.PROMPT_INDICATOR_VI_NORMAL = ""
