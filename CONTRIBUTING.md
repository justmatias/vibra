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

    Tests replay recorded HTTP cassettes and fail when one is missing. To record a new cassette, sign in through the app first, then run the test with `uv run pytest --record-mode=once <test>`.

3. Use [Conventional Commits](https://www.conventionalcommits.org/) for commit subjects and the PR title.
4. Open a pull request against `main`. CI must pass before merging.

## CI maintenance

CI reports pre-commit fixes in the lint job log. Run `uv run poe format` locally and commit the fixes to your branch.

The weekly **CI maintenance** workflow proposes updates to pre-commit hooks and Rulepack sources. Set the repository's Actions secret `GH_TOKEN` to a token with write access to contents and pull requests to open or refresh the maintenance PR and trigger its checks automatically. You can also download the `ci-maintenance` artifact from the workflow run, apply it with `git apply ci-maintenance.patch`, and open a PR.

## Releases

Python Semantic Release updates the version and changelog on main based on Conventional Commits.
