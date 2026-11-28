# git-wrapped

**Turn any local Git repository into a gorgeous, shareable Year-in-Code HTML report in 1 second. Zero dependencies. 100% offline.**

[English](./README.md) | [简体中文](./README_ZH.md)

[![CI](https://github.com/chanceline-max/git-wrapped/actions/workflows/ci.yml/badge.svg)](https://github.com/chanceline-max/git-wrapped/actions/workflows/ci.yml)
![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)
![Offline](https://img.shields.io/badge/privacy-100%25%20offline-purple)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

![git-wrapped 2026 annual report preview with 66 demo commits](./assets/preview.png)

## Why git-wrapped?

Most "Year in Code" sites require GitHub OAuth and miss your private or work repositories. **git-wrapped** is a single zero-dependency Python script that analyzes your local `git log` offline and outputs a screenshot-ready dark-mode HTML dashboard.

## Features

- **Developer Archetype**: Automatically classifies your coding rhythm (Night Owl Architect, Weekend Warrior, Early Bird Builder, or Steady Shipper).
- **Rich Metrics**: Total commits, lines added/deleted, active days, longest coding streak, and Friday 5PM+ commits.
- **Visual Charts**: Monthly momentum bar chart + 24-hour coding clock + top file types, hotspots, and contributors.
- **100% Private**: Runs completely offline using only the Python standard library.

## Quick Start

Run directly from any local Git repository—no clone required:

```bash
# macOS / Linux
curl -fsSLo git_wrapped.py https://raw.githubusercontent.com/chanceline-max/git-wrapped/main/git_wrapped.py && python3 git_wrapped.py --year 2026
```

```powershell
# Windows PowerShell
curl.exe -fsSLo git_wrapped.py https://raw.githubusercontent.com/chanceline-max/git-wrapped/main/git_wrapped.py; if ($LASTEXITCODE -eq 0) { python git_wrapped.py --year 2026 }
```

Or clone the repository:

```bash
git clone https://github.com/chanceline-max/git-wrapped.git
cd git-wrapped

# Analyze any local repository
python3 git_wrapped.py /path/to/repo --year 2026 -o wrapped.html

# Or run the script from inside a repository
python3 /path/to/git-wrapped/git_wrapped.py --year 2026 -o wrapped.html

# Optional author filter
python3 git_wrapped.py /path/to/repo --author "Your Name"
```

Open the generated `git-wrapped-2026.html` in any browser (or press `Cmd/Ctrl + P` to save as PDF).

## Local verification

```bash
python test_git_wrapped.py
```

The standard-library test suite covers Git history parsing, year filtering, streaks, personas, HTML escaping, empty reports, and CLI options.

## License

[MIT](./LICENSE)

## Related Projects

- [TokenTrim](https://github.com/chanceline-max/tokentrim) — Redact secrets, compress noisy logs, and pack files into clean LLM prompts, fully offline.
