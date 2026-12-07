# $HOME/.config/zsh/.zshrc

set -o vi

setopt prompt_subst
autoload -Uz vcs_info
zstyle ':vcs_info:git:*' formats ' (%b)'
precmd() { vcs_info }
PROMPT='%~%F{magenta}${vcs_info_msg_0_}%f $ '

export PATH="$HOME/.local/bin:$PATH"
export W3M_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/w3m"

# aliases
alias '?=noglob $HOME/.local/bin/w3m_search.sh' # w3m search
alias '??=noglob $HOME/.local/bin/opencode_question.sh' # AI prompt

alias dotfiles='git --git-dir=$HOME/.local/.dotfiles --work-tree=$HOME'
alias w3m='w3m -B' # sin URL: abrir bookmarks


