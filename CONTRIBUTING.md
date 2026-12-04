# Contributing

## Setup

```bash
uv sync --all-groups
uv run pre-commit install
```

## Workflow

1. Create a branch and make your changes.
2. Run checks locally before opening a PR:

    ```bash
    uv run poe format
    uv run poe test
    ```

3. Use [Conventional Commits](https://www.conventionalcommits.org/) for commit subjects and the PR title.
4. Open a pull request against `main`. CI must pass before merging.

## CI commits

Set the repository's Actions secret `GH_TOKEN` to a token with write access to contents so formatting and hook updates pushed by CI trigger another run. CI falls back to `GITHUB_TOKEN` when the secret is absent. If GitHub leaves a bot commit without checks, push a new commit to trigger CI.

## Releases

Python Semantic Release updates the version and changelog on main based on Conventional Commits.
