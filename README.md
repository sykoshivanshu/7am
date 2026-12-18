# 7am — Daily GitHub Trending Digest

This repository publishes a daily list of GitHub's trending repositories at
**7:00 AM India Standard Time (IST, UTC+05:30)**. The collector uses only the
Python standard library; it requires no API token, LLM, or other secret.

## Daily digest

Each run saves a Markdown file at `daily/YYYY-MM-DD.md`. The date is determined
in the `Asia/Kolkata` timezone. The source is
[GitHub's daily trending page](https://github.com/trending?since=daily); the
digest preserves GitHub's displayed order and selection, rather than inventing
an independent ranking. Each entry includes its repository link, description,
language when available, and stars gained today when shown by GitHub.

The public `daily/` directory can be browsed or downloaded from this repository.
For example, use the repository's **Code → Download ZIP** option to get the
program and published digests, or fork this repository to run your own copy.

## Run locally

Requires Python 3.10 or newer. From the repository root:

```sh
python scripts/trending_digest.py
```

This fetches the public GitHub trending page and creates today's digest under
`daily/`. To write a digest with a chosen date, use:

```sh
python scripts/trending_digest.py --date 2026-12-18
```

## Schedule and workflow

GitHub Actions runs `.github/workflows/daily-trending.yml` with the cron
expression `30 1 * * *` (01:30 UTC, corresponding to 07:00 IST). It has no
configured end date and keeps running until you disable it. GitHub requires a
scheduled workflow to be on the repository's default branch before the
schedule runs. You can also start a run manually from the Actions tab. Runs use
UTC and are not guaranteed to start at the exact minute; high load can delay
them.

**To stop or resume it:** open the repository's **Actions** tab, select **Daily
GitHub Trending Digest** in the workflow list, then open the **⋯** menu and
choose **Disable workflow**. To resume, select that workflow and click
**Enable workflow**. The equivalent GitHub CLI commands are
`gh workflow disable daily-trending.yml` and
`gh workflow enable daily-trending.yml`.

GitHub automatically disables scheduled workflows in public repositories
after 60 days without repository activity. Successful runs publish a dated
digest commit; if runs stop producing activity and GitHub disables the schedule,
re-enable the workflow using the steps above. GitHub also disables scheduled
workflows by default in forks. These are platform behaviors, so this setup
cannot promise uninterrupted or literally forever operation. The workflow
needs repository Actions permissions that allow its `GITHUB_TOKEN` to push
digest updates (`contents: write`). No personal token or repository secret is
required.

## Tests

Run the standard-library tests with:

```sh
python -m unittest discover -s tests
```
