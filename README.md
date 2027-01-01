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

Windows 11 gets only the dual-boot clock fix and an SSH server with key login.
In PowerShell as administrator:

```powershell
irm https://raw.githubusercontent.com/dsonyy/dotfiles/main/setup-windows.ps1 -OutFile $env:TEMP\setup-windows.ps1
powershell -ExecutionPolicy Bypass -File $env:TEMP\setup-windows.ps1
```

## What's inside

- **shell, editor and CLI config**, symlinked into place from this repo
- **my Claude Code setup** - agents, skills, hooks and settings
- **app and package installs**, per OS
- **one shared `.env`** that every service reads (kept out of git)
