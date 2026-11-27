# API Health Report

A daily check of the public APIs you care about. Each run records up or down, the HTTP code, and the response time, then writes a report you can read in seconds.

No API keys. No paid services. One Python file, standard library only.

![Sample report](samples/latest.svg)

## Run it

```bash
python api_health.py
```

Results go to `reports/`:

| File | What it is |
|---|---|
| `latest.md` | Table of every API with status and response time |
| `latest.svg` | Shareable dashboard image |
| `latest.html` | Dark-theme page you can open in a browser |
| `history.csv` | One row per API per run, so you can chart trends |

Status rules: `UP` is a 2xx answer within 800 ms, `SLOW` is a 2xx answer over 800 ms, `DOWN` is any error, timeout, or non-2xx code.

## Choose your APIs

Edit `apis.json`:

```json
[
  {"name": "My API", "url": "https://api.example.com/health"}
]
```

Options: `--config`, `--out`, `--timeout 10`, `--fail-on-down` (exit code 1 if anything is down, handy for CI).

## Free daily automation

`.github/workflows/daily-report.yml` runs every day at 06:15 UTC, writes the report, and commits it to `reports/`. You can also run it by hand from the Actions tab. GitHub Actions is free for public repositories.

## Sample output

The files in `samples/` come from `python api_health.py --demo`, which uses made-up APIs and numbers so you can see all three states without any network calls.

---
Built by Khaled Dawod. MIT license.
