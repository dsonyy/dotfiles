<div align="center">

<img src="banner.png" alt="dotfiles" width="100%">

</div>

My portable environment: shell, editor, CLI tools, app installs, and my Claude
agent setup. One script turns a fresh machine - Ubuntu or macOS - into one that
feels like mine.

## Run

```sh
./setup.sh      # detects the OS and runs the right installer
```

`setup.sh` dispatches to `setup-ubuntu.sh` or `setup-macbook.sh`. Run it again
after moving a tool; it is safe to re-run.

## What's inside

- **shell, editor and CLI config**, symlinked into place from this repo
- **my Claude Code setup** - agents, skills, hooks and settings
- **app and package installs**, per OS
- **one shared `.env`** that every service reads (kept out of git)
