# Contributing to git-wrapped

Thanks for helping improve local Year-in-Code reports.

## Before opening an issue

- Search existing issues first.
- Include Python, Git, and operating-system versions.
- Share only redacted command output and synthetic repository details.

## Development constraints

- Support Python 3.8+.
- Use only the Python standard library.
- Keep generation fully local; do not add GitHub OAuth, telemetry, or network requests.
- Preserve HTML escaping for repository names, authors, subjects, and file paths.

## Validation

```bash
python test_git_wrapped.py
```

For CLI or report changes, test with a temporary Git repository and inspect the generated HTML at desktop and narrow-screen widths.

## Pull requests

- Keep each PR focused and explain the user-visible change.
- Add or update tests for behavior changes.
- Do not commit generated reports, demo repositories, or private Git data.
