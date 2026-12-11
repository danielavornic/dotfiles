use std/util "path add"

path add ~/.local/bin ~/Library/pnpm ~/.bun/bin ~/go/bin /usr/local/go/bin /usr/local/bin /opt/homebrew/sbin /opt/homebrew/bin

$env.EDITOR = '/opt/homebrew/bin/nvim'
$env.VISUAL = $env.EDITOR
$env.BUN_INSTALL = ($env.HOME | path join .bun)
$env.PNPM_HOME = ($env.HOME | path join Library/pnpm)
$env.STARSHIP_CONFIG = ($env.HOME | path join .config/starship/starship.toml)

let autoload = ($nu.data-dir | path join vendor/autoload)
mkdir $autoload
starship init nu | save -f ($autoload | path join starship.nu)
zoxide init nushell --cmd cd | save -f ($autoload | path join zoxide.nu)

fnm env --json | from json | load-env
path add ($env.FNM_MULTISHELL_PATH | path join bin)
