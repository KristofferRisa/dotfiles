# AGENTS.md

Guidance for AI coding agents (Claude Code, OpenCode, and others) working in this repository.

**Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing anything.** It has the rules for commits, PRs, testing, and what CI checks. This file describes how the repo is put together.

## Repository Overview

Personal dotfiles. GNU Stow symlinks `.config` into `~/.config`, `.claude` into `~/.claude`, `.grok` into `~/.grok`, and `.agy` into `~/.gemini/antigravity-cli`, so the files here are the live config on every machine that ran the installer. A broken file here breaks a real shell.

## Installation

`install.sh` is the only setup entry point. Piped (`curl | bash`), it clones this repo to `~/dotfiles` and re-runs the on-disk script. From a checkout, it:

- Installs dependencies. macOS: Homebrew if needed, then `BREW_PACKAGES` (stow, jq, lazygit, tmux, neovim, sky). Linux: `LINUX_PACKAGES` (git, stow, zsh, tmux) via apt, pacman, or dnf.
- Installs Oh My Zsh (to `~/.oh-my-zsh`) and Powerlevel10k when missing. The Oh My Zsh installer must be called with `ZDOTDIR` empty and `--keep-zshrc`, or it overwrites the symlinked `.zshrc`.
- Links `.config`, `.claude`, `.grok`, and `.agy` with Stow. Files in the way are moved to `~/.dotfiles-backup/<timestamp>/`, never deleted. `.grok` only carries `config.toml` (`[cli]` and `[ui]`) and the status line. Sessions, auth, and logs stay in `~/.grok` and are not part of this package. `.agy` carries only the status line scripts; `configure_agy` merges `statusLine` into `~/.gemini/antigravity-cli/settings.json` (mode `0600`) when unset so machine-local keys (`trustedWorkspaces`, `permissions`) never enter this public repo.
- On Linux, links `bin/tmp-cache-cleanup` into `~/.local/bin` and adds a daily crontab line for it (`$HOME` written literally, so a throwaway-home run matches the same line). It deletes stale agent build caches in `/tmp`, which on Linux is on the system disk.
- Merges `.codex/tui.toml` into `~/.codex/config.toml` (`configure_codex`), only when `~/.codex` exists. Not a Stow link: Codex writes trusted project paths and hook trust hashes into that file, and this repo is public. A key already under `[tui]` is left alone, so a second run and `/statusline` choices are safe.
- Adds `ZDOTDIR` to `~/.zshenv`. `ZDOTDIR` makes zsh skip `~/.zprofile`, so `.zshrc` puts Homebrew on `PATH` itself.
- Links `~/.zshrc` to `~/.config/zsh/.zshrc` (backing up whatever was there). zsh never reads it while `ZDOTDIR` is set, but Claude Code's shell snapshot and tool installers (nvm, rustup, grok) hardcode `~/.zshrc`; a stale copy there gives them a different shell than the terminal. Lines those installers append land in the repo `.zshrc`, so they show up in `git status`.

Flags: `--dry-run` (change nothing), `--link-only` (skip installs), `--update` (`git pull --ff-only` first, then install and link).

### Managing Configurations with Stow

`.config` is one Stow package. Its children (`zsh`, `tmux`, `nvim`, …) are what land in `~/.config`:

```bash
# Link, unlink, restow. Run from the repo root.
stow -t ~/.config .config
stow -D -t ~/.config .config
stow -R -t ~/.config .config
```

## Architecture & Structure

```
.config/
├── ghostty/           # Ghostty terminal config
├── git/               # Global git config + allowed_signers (GPG commit signing)
├── lazygit/           # lazygit config
├── nvim/              # LazyVim config
├── tmux/              # tmux config
└── zsh/               # .zshrc, .p10k.zsh, completions, mouse fixes

.claude/
├── settings.json      # Claude Code settings (status line, plugins, no AI attribution, no error reports or feedback)
└── statusline/        # Status line: bash + jq, no npm packages

.grok/
├── config.toml        # [cli] and [ui], including [ui.status_line]
├── statusline.sh      # Entry point Grok runs
└── statusline/        # render.jq

.codex/
└── tui.toml           # [tui] keys merged into ~/.codex/config.toml, never linked

.agy/
├── statusline.sh      # Entry point Antigravity CLI runs
└── statusline/        # render.jq (full + --compact panel, quotas, Synapse)

.github/
├── workflows/         # CI, PR labeler
└── ISSUE_TEMPLATE/    # Bug, new-machine setup, config change

bin/
└── tmp-cache-cleanup  # Linux: daily /tmp build-cache cleanup, linked into ~/.local/bin

tests/statusline/      # Fixture tests for the Claude status line cost math
tests/grok-statusline/ # Grok status line rows, including Synapse
tests/codex-config/    # configure_codex merge: keeps Codex's own keys and trusted paths
tests/agy-statusline/  # Antigravity status line rows and configure_agy merge tests
```

### Shell Environment

**Zsh** (`.config/zsh/.zshrc`):

- Powerlevel10k instant prompt must stay at the very top of `.zshrc`, and nothing above it may print or read from the terminal
- Oh My Zsh with the Powerlevel10k theme and the git plugin
- `.p10k.zsh` lives in `.config/zsh/` (ZDOTDIR) and is tracked, so a new machine gets the prompt without the wizard
- Machine-specific settings go in `.config/zsh/.zshrc.local` (gitignored)
- Sources `tmux.zsh` (`tmx`), `powerctl.zsh` and `sky.zsh` (generated completions), and `mouse.zsh` (stops stray mouse reports after sleep)
- Exports `CLAUDE_CODE_ENABLE_TELEMETRY=1`; the OTel exporter and endpoint go in `.zshrc.local`
- Aliases: `n`, `ll`, `o`, `gaa`, `gcm`, `gpsh`, `gss`, `cc` (claude), `oc` (opencode), `dtable`, `dstart`

**Tmux** (`.config/tmux/tmux.conf`):

- Prefix `Ctrl+a`; splits `|` and `-`; navigate `h/j/k/l`; resize `H/J/K/L` (repeatable)
- Vi copy mode, mouse on, 10,000 lines of history, OSC 52 clipboard

### Git (`.config/git/`)

- git reads `~/.config/git/config` natively. It signs every commit and tag with GPG (`gpg.format = openpgp`, key in `user.signingKey`)
- `allowed_signers` keeps the SSH public keys of commits signed before the switch to GPG, so they still verify locally
- Machine-specific overrides go in `config.local` (gitignored, included last)

### Claude Code status line (`.claude/statusline/`)

- `statusline.sh` reads Claude Code's JSON on stdin and draws a panel: a header (location, weather, time, Claude Code version), then labelled rows in aligned columns: PROJECT (folder, git, model, effort) and CONTEXT; 5 HOUR and 7 DAY rate limits with a pace marker, reset time, and projected time to 100%; SESSION and TODAY cost, burn rate, and cache hit rate. `render.jq` pads plain text before coloring it, since escape codes have length but no width. `--compact` (or `CLAUDE_STATUSLINE_COMPACT=1`) folds the same data into four lines
- Weather comes from the `sky` CLI (`kristofferrisa/sky/sky`, in `BREW_PACKAGES`). It is optional at runtime, fetched in the background into `~/.cache/claude-statusline/weather.json` at most every 10 minutes, and never blocks a render. Tests set `CLAUDE_STATUSLINE_WEATHER=0` so they never touch the network
- `usage.jq` sums every transcript under `~/.claude/projects` (subagent files too). It counts each API response once (`message.id` + `requestId`) and prices 5-minute and 1-hour cache writes and fast mode separately
- `pricing.json` is the only place prices live. A model is priced by the longest key it starts with. An unknown model shows `~` and "unknown price"; never guess a price. Update it when a model launches, from Anthropic's pricing docs
- `render.jq` draws the output (Catppuccin Mocha colours; honours `NO_COLOR`)
- `statusline.sh --report` prints today's cost by model. `CLAUDE_STATUSLINE_DEBUG=1` saves the raw input to `~/.cache/claude-statusline/last-input.json`
- Change the pricing math only together with `tests/statusline/`, whose expected dollar amounts were worked out by hand

### Grok Build status line (`.grok/`)

- `config.toml` is only `[cli]` and `[ui]`, including `[ui.status_line]`. Grok may append other tables (marketplace, privacy) into this file on launch, because the live path is this symlink. `refresh_interval` is 30 seconds
- `statusline.sh` reads Grok's JSON on stdin and prints at most five lines: a header (weather, time, version), PROJECT (directory, git, model, context window), COST (session, today, cache), then SYNAPSE and IMPACT when the Synapse cache has something to say. Grok drops anything past five lines. The context window stays on PROJECT and the session cost on COST; they are not repeated
- SYNAPSE is read from `~/.cache/synapse/context/<session>.json`, which `synapse context status` writes. The script refreshes that cache itself. Only a `refresh_interval` run may use the network; other runs stay offline. The cache is reused for `SYNAPSE_STATUSLINE_TTL` seconds (20). `SYNAPSE_STATUSLINE=0` skips the refresh. With no cache and no `synapse` binary, the row stays the original three lines
- IMPACT is the area's last 7 days: sessions, how many wrote back, and average size. It appears only when that cache carries an impact. A directory with no area still gets a SYNAPSE row
- Weather uses the same `sky` CLI, and only on a `refresh_interval` run. A background fetch would be killed when the script exits. The weather stamp lasts 10 minutes
- Today's cost sums `usage.json` turns ended after local midnight. `costUsdTicks` is 10¹⁰ per USD

### Codex CLI (`.codex/`, `.config/zsh/codex.zsh`)

- Codex's `[tui].status_line` and `terminal_title` take built-in item ids only (`codex doctor` flags unknown title items). A command-driven status line exists only behind the unfinished `tui_extensions_statusline` feature
- `tui.toml` is one `key = value` per line; `.codex/merge-tui.py` reads it line by line, so keep each value on one line
- `cx` puts `synapse context --harness codex --watch 5` in a 14-row tmux pane under Codex and closes it when Codex exits
- Synapse's SessionStart/SessionEnd hooks live in `~/.codex/hooks.json`, written by `synapse context install --only codex`, not by this repo

### Antigravity CLI status line (`.agy/`)

- `statusline.sh` reads `agy`'s JSON on stdin and draws the same Catppuccin Mocha framed panel as Claude Code: header (weather via `sky`, date/time, `AGY <version>`, mode/sandbox/vim), PROJECT (folder, git, model + effort, active agent), CONTEXT (24-cell gauge + tokens), quota rows (`7 DAY`, `5 HOUR`, etc., with pace bars and reset countdowns), SESSION (estimated cost, output tokens, cache hit rate, subagents/tasks/artifacts), and optional SYNAPSE / AGENTS / IMPACT rows when `synapse` is installed
- `--compact` (or `AGY_STATUSLINE_COMPACT=1`) folds context onto PROJECT, quotas onto one QUOTA row, session onto COST, and keeps only the SYNAPSE summary row
- Weather (`~/.cache/agy-statusline/weather.json`) and Synapse context (`~/.cache/synapse/context/<session>.json`) refresh asynchronously in the background (with a lock dir for Synapse and 10-minute stamp for weather), so redraws stay fast and never block on the network. `refresh_synapse` tries `--harness agy` and falls back to `--harness grok` on older `synapse` checkouts
- `install.sh` merges only `statusLine` into `~/.gemini/antigravity-cli/settings.json` when unset, preserving existing settings and `0600` permissions

## Notes for Future Modifications

- `.config/.stow-local-ignore` keeps zsh state (history, `.zcompdump`) and machine-local files from being linked. It replaces Stow's defaults, so keep those listed
- `~/.config/zsh` is a link into this repo, so zsh writes its history and `.zcompdump` here. They are gitignored. Keep it that way; history can contain secrets
- Tmux config lives at `~/.config/tmux/tmux.conf`, not the default location
- The status line needs `jq`. It ships with macOS 15+, and the installer adds it everywhere else
- When the setup itself needs a new Homebrew package, add it to `BREW_PACKAGES` in `install.sh` (and `LINUX_PACKAGES` if it applies)
- Don't add shell aliases that bypass safety prompts (for example `--dangerously-skip-permissions`)
