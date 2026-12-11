#!/usr/bin/env bash
input=$(cat)

cwd=$(echo "$input" | jq -r '.cwd // empty')
model=$(echo "$input" | jq -r '.model.display_name // empty')
branch=$(echo "$input" | jq -r '.worktree.branch // empty')
repo=$(echo "$input" | jq -r '.workspace.repo | if . then .owner + "/" + .name else empty end')
ctx=$(echo "$input" | jq -r '.context_window | if . and .context_window_size then
  ((.current_usage // {}) | (.input_tokens // 0) + (.cache_creation_input_tokens // 0) + (.cache_read_input_tokens // 0)) as $used
  | "\(($used / 1000) | round)k/\(if .context_window_size >= 1000000 then "\((.context_window_size / 1000000) | round)M" else "\((.context_window_size / 1000) | round)k" end) \(($used * 100 / .context_window_size) | round)%"
else empty end')

user=$(whoami)
host=$(hostname -s)
dir=$(basename "$cwd")

parts=""

printf "\033[32m%s\033[0m" "$user@$host"
printf " \033[34m %s\033[0m" "$dir"

if [ -n "$repo" ]; then
  printf " \033[33m %s\033[0m" "$repo"
elif [ -n "$branch" ]; then
  printf " \033[33m %s\033[0m" "$branch"
else
  git_branch=$(git -C "$cwd" branch --show-current 2>/dev/null)
  [ -n "$git_branch" ] && printf " \033[33m %s\033[0m" "$git_branch"
fi

if [ -n "$model" ]; then
  printf " \033[35m%s\033[0m" "$model"
fi

if [ -n "$ctx" ]; then
  printf " \033[36mctx:%s\033[0m" "$ctx"
fi

printf "\n"
