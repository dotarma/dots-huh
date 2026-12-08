# Custom interactive Bash setup (sourced automatically by ~/.bashrc)
[[ $- != *i* ]] && return

# Ensure ~/.local/bin is on PATH
case ":$PATH:" in
  *":$HOME/.local/bin:"*) ;;
  *) export PATH="$HOME/.local/bin:$PATH" ;;
esac

# Richer history & clean deduplication
export HISTSIZE=10000
export HISTFILESIZE=20000
export HISTCONTROL=ignoreboth:erasedups
shopt -s histappend checkwinsize autocd cdspell

# Smart readline: case-insensitive tab completion & Up/Down history prefix search
bind 'set completion-ignore-case on' 2>/dev/null
bind 'set show-all-if-ambiguous on' 2>/dev/null
bind 'set colored-stats on' 2>/dev/null
bind 'set colored-completion-prefix on' 2>/dev/null
bind '"\e[A": history-search-backward' 2>/dev/null
bind '"\e[B": history-search-forward' 2>/dev/null

# Modern ls via eza (with Nerd Font icons + git status), fallback to standard ls
if command -v eza >/dev/null 2>&1; then
  alias ls='eza --icons=auto --group-directories-first'
  alias ll='eza -alh --icons=auto --git --group-directories-first'
  alias la='eza -a --icons=auto --group-directories-first'
  alias lt='eza --tree --level=2 --icons=auto --group-directories-first'
else
  alias ls='ls --color=auto --group-directories-first'
  alias ll='ls -alFh --color=auto --group-directories-first'
  alias la='ls -AF --color=auto --group-directories-first'
fi

# Handy aliases
alias grep='grep --color=auto'
alias ..='cd ..'
alias ...='cd ../..'
alias c='clear'
alias ff='fastfetch'
command -v bat >/dev/null 2>&1 && alias bcat='bat --style=plain --paging=never'

# Git shortcuts
alias gs='git status -sb'
alias gl='git log --oneline --graph --decorate -15'
alias gd='git diff'

# Quick KDE theme/KWin helpers
alias reload-kwin='qdbus-qt6 org.kde.KWin /KWin reconfigure'
alias reload-material='systemctl --user restart kde-material-you-colors.service'

# fzf fuzzy search (Ctrl+R history, Ctrl+T files, Alt+C cd) — ANSI colors follow Material You
if command -v fzf >/dev/null 2>&1; then
  export FZF_DEFAULT_OPTS='--height 45% --layout=reverse --border=rounded --color=16'
  eval "$(fzf --bash)"
fi

# zoxide smart cd (`z <dir>`, `zi` interactive fuzzy jump)
if command -v zoxide >/dev/null 2>&1; then
  eval "$(zoxide init bash)"
fi

# Rounded Material You Starship prompt
if command -v starship >/dev/null 2>&1; then
  eval "$(starship init bash)"
fi

# Show compact Fastfetch banner on fresh Konsole windows only
if [[ -n "$KONSOLE_VERSION" && "$SHLVL" -eq 1 ]] && command -v fastfetch >/dev/null 2>&1; then
  fastfetch
fi
