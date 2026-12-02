# Dotfiles

[![CI](https://github.com/KristofferRisa/dotfiles/actions/workflows/ci.yml/badge.svg)](https://github.com/KristofferRisa/dotfiles/actions/workflows/ci.yml)

Personal config for zsh, tmux, neovim, ghostty, and a few other tools. [GNU Stow](https://www.gnu.org/software/stow/) symlinks this repo into your home directory, so editing a file here edits the live config.

## Install

```bash
curl -fsSL https://kristoffer.dev/dotfiles/install | bash
```

Or straight from GitHub:

```bash
curl -fsSL https://raw.githubusercontent.com/KristofferRisa/dotfiles/main/install.sh | bash
```

Look first, change nothing:

```bash
curl -fsSL https://kristoffer.dev/dotfiles/install | bash -s -- --dry-run
```

Both commands clone this repo to `~/dotfiles` and run `install.sh`. The script:

1. Installs what the configs need. On macOS: Homebrew (if missing), Stow, jq, lazygit, tmux, neovim, and [sky](https://github.com/KristofferRisa/sky-cli) (weather for the status line). On Linux: `git`, `stow`, `zsh`, and `tmux` with apt, pacman, or dnf.
2. Installs Oh My Zsh and Powerlevel10k when they are not already there.
3. Links `.config` into `~/.config`, `.claude` into `~/.claude`, `.grok` into `~/.grok`, and `.agy` into `~/.gemini/antigravity-cli` (merging only `statusLine` into `~/.gemini/antigravity-cli/settings.json` when unset). Anything already in the way is moved to `~/.dotfiles-backup/<timestamp>/`. Nothing is deleted.
4. Merges the Codex CLI status line (`.codex/tui.toml`) into `~/.codex/config.toml` when Codex is installed. That file is not linked: Codex keeps trusted project paths in it.
5. Adds `export ZDOTDIR="$HOME/.config/zsh"` to `~/.zshenv`, so zsh reads its config from this repo, and links `~/.zshrc` to the same file for tools that read `~/.zshrc` directly (Claude Code's shell, nvm and rustup installers). An existing `~/.zshrc` is backed up first.

Open a new terminal when it finishes. Run it again whenever you like; a second run changes nothing.

| Flag | Effect |
| --- | --- |
| `--dry-run` | Print what would be installed, linked, and moved |
| `--link-only` | Skip installs, only link (needs git, stow, and zsh already) |
| `--update` | Pull the latest changes into this checkout first, then install and link |

From a checkout: `./install.sh`. Clone somewhere else with `DOTFILES_DEST=/path/to/dotfiles`.

Not installed for you: Ghostty (`brew install --cask ghostty`), and neovim on Linux, where distro packages are usually older than LazyVim supports.

## Update

```bash
cd ~/dotfiles && ./install.sh --update
```

Same as `git pull && ./install.sh`, or re-run the one-liner, which does both.

## What's included

```
.config/
├── ghostty/     # Terminal: Catppuccin Mocha, OSC 52 clipboard
├── git/         # Global git config, GPG commit signing
├── lazygit/     # lazygit: Nerd Font v3 icons
├── nvim/        # LazyVim with .NET, Go, Vue, Tailwind, DAP and Claude Code extras
├── tmux/        # Ctrl+a prefix, vim-style panes
└── zsh/         # Oh My Zsh + Powerlevel10k, aliases, completions
.claude/
├── settings.json  # Claude Code settings
└── statusline/    # Claude Code status line (bash + jq)
.grok/
├── config.toml    # Grok Build [cli] and [ui], including the status line
├── statusline.sh
└── statusline/    # Grok Build status line (bash + jq): project, cost, Synapse
.codex/
└── tui.toml       # Codex CLI status line and terminal title, merged by install.sh

.agy/
├── statusline.sh  # Antigravity CLI status line (bash + jq)
└── statusline/    # Catppuccin Mocha panel: weather, project, context, quota, cost, Synapse
bin/
└── tmp-cache-cleanup  # Linux: daily cron that deletes stale build caches in /tmp
```

On Linux the installer links `bin/tmp-cache-cleanup` into `~/.local/bin` and adds it to your crontab (04:15 daily). It deletes your own top-level `/tmp` folders whose names look like a cache or build target (Go, Cargo, npm, uv, Playwright) and that have not changed in 3 days, and never Claude Code's `claude-*` folders. On Linux, `/tmp` sits on the system disk and is only emptied on reboot. `DRY_RUN=1 tmp-cache-cleanup` lists what it would delete, `DAYS=7` changes the age, and `~/.cache/tmp-cache-cleanup.log` records each run.

The first `nvim` launch installs every plugin. Give it a minute.

## Daily commands

Zsh aliases:

| Alias | Action |
| --- | --- |
| `n` | `nvim .` |
| `ll` | `ls -al` |
| `o` | Open the current directory (Finder / `xdg-open`) |
| `gaa` | `git add .` |
| `gcm` | `git commit -m` |
| `gpsh` | `git push` |
| `gss` | `git status -s` |
| `cc` | `claude` |
| `oc` | `opencode` |
| `dtable` | `docker ps` as a readable table |
| `dstart` | `docker compose up -d`, then tail the logs |
| `tmx NAME` | Attach to a tmux session, or offer to create it |

`.zshrc` sets `CLAUDE_CODE_ENABLE_TELEMETRY=1`. The OpenTelemetry exporter and endpoint are per machine, so set them in `.zshrc.local`.

Machine-specific settings (proxies, tokens, extra `PATH` entries) go in `~/.config/zsh/.zshrc.local`. It is sourced if present and ignored by git.

Tmux, prefix `Ctrl+a`:

| Keys | Action |
| --- | --- |
| `\|` | Split left/right |
| `-` | Split top/bottom |
| `h` `j` `k` `l` | Move between panes |
| `H` `J` `K` `L` | Resize panes (repeatable) |
| `[` | Copy mode (vi keys) |
| `r` | Reload config |

## Claude Code status line

`.claude/statusline/` is a status line written in bash and `jq`. It needs no Node or npm package, and it takes about 50 ms per refresh.

```
╭─  Stavern   🌤️ 15°  ↗ 2 m/s  💧 82%   ·   Sun 27 Sep  11:52   ·   CC 2.1.283  ──────────
│
│  PROJECT     dotfiles   main ●2  Opus 5.5 · xhigh
│  CONTEXT   ▰▰▰▰▰▰▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱   26%   256k of 1M
│
│  5 HOUR    ▰▰▰▰▰▰▰┃▰▰▰▱▱▱▱▱▱▱▱▱▱   48%   ⇡ 11%     resets 15:02      in 3h10m    ⚠ full by 13:52
│  7 DAY     ▰▰▰▰▱▱▱▱▱▱┃▱▱▱▱▱▱▱▱▱▱   20%   ⇣ 31%     resets Wed 22:59  in 3d11h
│
│  SESSION   $6.84     $4.56/h     61.8k out    +412 −87    1h30m
╰─ TODAY     $16.82    cache 98%   saved $143
```

It is a panel: a header, then labelled rows in aligned columns, grouped into sections. The right edge stays open because Claude Code doesn't pass the terminal width. Sections with nothing to show are left out.

For a shorter panel, add `--compact` to the command in `.claude/settings.json` (or set `CLAUDE_STATUSLINE_COMPACT=1`). Context moves onto the project row, both limits share a row, and session and today share one:

```
╭─  Stavern   🌤️ 15°  ↗ 2 m/s   ·   Sun 27 Sep  11:54   ·   CC 2.1.283
│  PROJECT     dotfiles   main ●3  Opus 5.5 · xhigh    ▰▰▰▱▱▱▱▱▱▱ 26%
│  LIMITS    5h ▰▰▰▰┃▰▱▱▱▱▱ 48% ⇡11% ↻15:02 ⚠13:56   ·   7d ▰▰▱▱▱┃▱▱▱▱▱ 20% ⇣31% ↻Wed 22:59
╰─ COST      $6.84 session   ·   $4.56/h   ·   $17.24 today   ·   cache 98%
```

`↻` is the reset time and `⚠` the time the limit runs out at the current pace.

Pick the layout in `.claude/settings.json`. The full panel is the default:

```json
"statusLine": {
  "type": "command",
  "command": "bash ~/.claude/statusline/statusline.sh --compact",
  "padding": 0
}
```

Other settings are environment variables, set in `~/.config/zsh/.zshrc.local` or in the command itself:

```bash
CLAUDE_STATUSLINE_COMPACT=1        # same as --compact
CLAUDE_STATUSLINE_LOCATION=oslo    # a location saved with `sky locations add`
CLAUDE_STATUSLINE_WEATHER=0        # no weather, and sky is never called
CLAUDE_STATUSLINE_DEBUG=1          # save Claude Code's raw input to ~/.cache/claude-statusline/last-input.json
```

Try it without Claude Code by piping in a sample:

```bash
echo '{"model":{"display_name":"Opus 5.5"},"context_window":{"context_window_size":1000000,"used_percentage":26},"rate_limits":{"five_hour":{"used_percentage":48,"resets_at":'"$(($(date +%s) + 11400))"'}}}' \
  | bash ~/.claude/statusline/statusline.sh
```

- **header**: weather from [sky](https://github.com/KristofferRisa/sky-cli) (MET Norway) for sky's default location, the date and time, and the Claude Code version. Weather is fetched in the background at most every 10 minutes and hidden when sky is missing or the last fetch is over two hours old
- **git**: `●` uncommitted files, `⇡`/`⇣` commits not yet pushed or pulled
- **context**: a gauge that shifts from green to red as it fills
- **5h / 7d**: subscription rate limits, when Claude Code reports them. `┃` marks where usage would be if spread evenly over the window; `⇡` is how far ahead of that you are, `⇣` how much headroom. Then the clock time it resets, the countdown, and, if you're on track to hit 100% first, when
- **session**: Claude Code's own cost figure, cost per hour, fresh output tokens, lines changed, and time
- **today**: every transcript since local midnight (subagents included), priced from `pricing.json`. A `~` means a model had no known price
- **cache**: share of input served from cache, and what that saved against full input price

The installer adds sky on macOS; elsewhere, `brew install kristofferrisa/sky/sky` or a [release binary](https://github.com/KristofferRisa/sky-cli/releases). `CLAUDE_STATUSLINE_LOCATION=oslo` picks a saved sky location; `CLAUDE_STATUSLINE_WEATHER=0` turns weather off.

`bash ~/.claude/statusline/statusline.sh --report` prints today's cost by model.

It replaces `@owloops/claude-powerline`, which priced models it didn't know by falling back to a family match. `claude-opus-5-5` matched plain `opus` and was billed at Opus 4's $15/$75 per million tokens, so a real $7.13 day showed as $38.63. Here, each model id uses the longest matching key in `pricing.json`, and an unknown model is flagged rather than guessed. When a new model launches, add its row.

## Codex status line

Codex's status line shows only its own items; it cannot run a script like the Claude Code and Grok ones. `.codex/tui.toml` picks the closest set: project, branch, model and reasoning, context used, the 5-hour and weekly limits, and tokens used. The installer adds those keys under `[tui]` in `~/.codex/config.toml` and leaves keys you already have there, including a status line chosen with `/statusline`.

The config merge uses Python 3.11+ or Python 3 with `tomli`. The installer skips this step for symlinked configs and reports when a config needs a manual edit.

The SYNAPSE and IMPACT rows come from `cx`, which starts Codex with `synapse context --harness codex --watch 5` in a pane below it. That needs tmux and synapse; otherwise `cx` is plain `codex`. Arguments go through: `cx resume --last`.

The Synapse session hooks are not part of this repo. `synapse context install --only codex` writes them to `~/.codex/hooks.json`, and Codex asks you to trust them once (`/hooks`).

## Antigravity CLI (`agy`) status line

`.agy/` provides the same Catppuccin Mocha panel for `agy` (weather from `sky`, project/git, model + effort, context gauge, quota pace bars, estimated cost/output/cache/subagents/tasks/artifacts, and optional `SYNAPSE`/`AGENTS`/`IMPACT` rows when `synapse` is installed).

`install.sh` links `.agy/` into `~/.gemini/antigravity-cli/` and merges only `statusLine` into `~/.gemini/antigravity-cli/settings.json` when unset, leaving machine-local keys (`trustedWorkspaces`, `permissions`, model selection) untouched.

```bash
AGY_STATUSLINE_COMPACT=1           # shorter panel (or pass --compact)
AGY_STATUSLINE_LOCATION=oslo       # a location saved with `sky locations add`
AGY_STATUSLINE_WEATHER=0           # no weather, and sky is never called
AGY_STATUSLINE_DEBUG=1             # save raw input to ~/.cache/agy-statusline/last-input.json
SYNAPSE_STATUSLINE=0               # skip Synapse context refresh
```

## Signed commits

`.config/git/config` signs every commit and tag with a GPG key (`gpg.format = openpgp`, `user.signingKey`). The installer warns if that key is not in the machine's keyring, because commits fail without it. It only warns; it never creates or imports a key.

On a new machine, import the secret key from your backup:

```bash
gpg --import <path-to-your-secret-key>
gpg --list-secret-keys --keyid-format long      # should list the key in .config/git/config
```

GitHub shows commits as **Verified** once the public key is added under Settings -> SSH and GPG keys (`gpg --armor --export <key id>`).

To use a different key or email on one machine, put the override in `~/.config/git/config.local`; it is gitignored. A machine can also sign with SSH there (`gpg.format = ssh`, `user.signingKey`); the installer then checks that key instead. `.config/git/allowed_signers` stays for commits made earlier with SSH signing, so `git log --show-signature` can still verify them.

If `~/.gitconfig` exists, git reads it after `~/.config/git/config`, and its settings win. Delete it once the tracked config covers everything you need.

## Edit

The files in `~/.config` are symlinks. This edits the repo copy:

```bash
nvim ~/.config/zsh/.zshrc
```

Commit from `~/dotfiles`. zsh keeps its history and completion cache in `~/.config/zsh/` too, which is inside this repo; `.gitignore` keeps them out of commits.

See [CONTRIBUTING.md](CONTRIBUTING.md) for how changes are tested and reviewed.

## Troubleshooting

**A file I had before is gone.** It is in `~/.dotfiles-backup/<timestamp>/`, at the same path relative to your home directory.

**Stow could not link a package.** The script prints Stow's own message. Anything other than a file in the way (for example, a link into a different checkout) is left for you to fix.

**Homebrew installed, but it is not on PATH.** Open a new terminal and run `./install.sh` again.

## Unlink

```bash
cd ~/dotfiles
stow -D -t ~/.config .config
stow -D -t ~/.claude .claude
stow -D -t ~/.grok .grok
stow -D -t ~/.gemini/antigravity-cli .agy
```

## Installer URL

The short address is `https://kristoffer.dev/dotfiles/install`. It is a small shim served by the [kristoffer.dev](https://github.com/KristofferRisa/kristoffer.dev) site (`static/dotfiles/install`) that fetches this repo's `install.sh` and runs it with the same arguments — no DNS or redirect rule to keep working, since it deploys with the rest of that site.

`install.kristoffer.dev/dotfiles` was a Cloudflare redirect rule to the raw GitHub file. It is not part of either repo and has been unreliable, so the site address above is what's documented now. The old `kristoffer.dev/dotfiles/install.sh` (with the extension) still works too, for links made before this change.

Either way, `curl -fsSL` prints the real script first, straight from GitHub:

`https://raw.githubusercontent.com/KristofferRisa/dotfiles/main/install.sh`

## License

[MIT](LICENSE)
