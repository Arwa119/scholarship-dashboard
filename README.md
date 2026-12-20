# Scholarship Desk

A dashboard of funded master's programmes, Erasmus Mundus Joint Masters, government scholarships, summer research internships and other funding open to Pakistani CS students (Fall 2027 intake), with deadlines checked on official pages. A daily email lists the next 5 deadlines to work on.

- **Live site:** GitHub Pages (built by `.github/workflows/deploy.yml` on every push to `main`)
- **Daily email:** `.github/workflows/reminder.yml`, 08:00 Pakistan time

## Layout

| Path | What |
|---|---|
| `data/raw/*.json` | Research output, one file per batch (schema in `data/raw/SCHEMA.md`) |
| `data/raw/lang_*.json` | English-language requirements per id (test needed?, when, IELTS/TOEFL/Duolingo minimums, MOI letter) |
| `data/overrides.json` | Master review decisions on top of the raw data, each with a `_why` |
| `data/raw/QUEUE.md` | Research queue: which batch covered what, and known gaps |
| `data/scholarships.json` | Merged dataset the site and the email both read |
| `backend/core.py` | Status rules and the "next 5" picker |
| `backend/main.py` | FastAPI: `/api/scholarships?category=&status=&fit=&lang=&sort=deadline|fit|name&order=`, `/api/scholarships/{id}`, `/api/digest` |
| `backend/remind.py` | Builds and sends the email |
| `frontend/` | React + Vite dashboard |

## Run locally

```bash
python -m backend.merge                 # rebuild data/scholarships.json from data/raw
cd frontend && npm install && npm run build && cd ..
uvicorn backend.main:app --reload       # http://127.0.0.1:8000 (site + API)
```

Frontend-only dev: `cd frontend && npm run dev` (run `python -m backend.merge` first so `public/scholarships.json` exists).

Preview the email without sending it: `python -m backend.remind --dry-run`

Tests: `python -m backend.test_core` and `cd frontend && npm test`

## English test filter

`lang` (API) and the "English test" dropdown (site) take: `none` (no English test; French-taught programmes excluded), `moi` (English-medium letter from a Pakistani university accepted), `duolingo`, `later` (score can follow the offer), `strict` (only IELTS/TOEFL), `unknown`.

## Update a deadline

Edit the entry in `data/raw/<file>.json`, run `python -m backend.merge`, commit and push. The site redeploys and the next email uses the new date.

## Email setup (one time)

The workflow needs three repository secrets (Settings → Secrets and variables → Actions):

- `GMAIL_USER`: the Gmail address that sends the email
- `GMAIL_APP_PASSWORD`: a Gmail **app password** for that account (Google Account → Security → 2-Step Verification → App passwords). Your normal password won't work.
- `REMINDER_TO`: where the reminders go

Test it with Actions → "Daily deadline email" → Run workflow.

Note: GitHub pauses scheduled workflows after 60 days with no commits to the repo. If the emails stop, push any change or re-enable the workflow in the Actions tab.
