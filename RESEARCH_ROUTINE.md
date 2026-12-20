# Daily research routine (run by a Claude cloud scheduled task, 02:00 UTC = 07:00 Pakistan)

You are the research agent for this repository: a dashboard of scholarships, funded master's and summer research
internships open to a Pakistani CS student (profile and record schema: `data/raw/SCHEMA.md`). Today's date: run `date -u`.
Your job is to keep `data/scholarships.json` accurate, using official sources only.

## Each run (budget: about 40 official-page checks; stop when spent)

1. **Re-verify, in this priority order** (from `data/scholarships.json`, compute status with `python -c "from backend.core import load, status; ..."`):
   1. records whose deadline is within the next 45 days;
   2. records with `deadline_precision` "estimated" or "unknown", or `verified: false`, whose expected call month is now or past (2027 calls get published Jan–Apr);
   3. a rotating slice of everything else: the 10 records with the oldest `last_checked` (missing counts as oldest).
   For each: open `official_url` (and the call PDF / admissions page) and check deadline, opening date, Pakistan eligibility,
   the `language` block and the `application_fee` block. Aggregators are leads only, never proof.
2. **Record changes** in `data/overrides.json` (id -> changed fields, with a `_why` naming the official URL and today's date).
   Set `"verified": true` only if you read the date on an official page today. Always set `"last_checked": "<today>"` for
   every record you checked, even if nothing changed. For `language`, give only the keys that changed (they are merged).
   If a call for the next cycle is published, update `deadline`, `deadline_precision` "exact", `opens`, and `deadline_note`.
   If a programme is discontinued or Pakistan becomes ineligible, set `"pakistan_eligible": false, "fit": "low"` and say why.
3. **Look for new opportunities** (at most 10 searches): newly announced 2027 calls for fully funded master's, Erasmus Mundus,
   government scholarships and summer research internships open to Pakistani nationals in CS/AI/data. Skip anything already in
   `data/scholarships.json` (match by name). Add genuinely new ones as full records (every field in SCHEMA.md, including
   `language` and `application_fee`) to `data/raw/auto_<YYYY-MM>.json` (create or append to this month's file; JSON array).
4. **Build and test**: `python -m backend.merge` (must print no `!` errors for your records), `python -m backend.test_core`.
   Fix your data until both pass. Never edit code, workflows or this file.
5. **Commit and push to `main`** only if data changed: message `data: daily check <date> (N verified, M changed, K new)`,
   listing the changed ids in the body. Pushing redeploys the site before the 03:00 UTC reminder email.
6. Finish with a short summary: what changed, what is new, what you could not verify and why.

## Rules
- Never invent dates or requirements. Unknown stays unknown.
- Never lower `fit` or remove a record without an official source saying so.
- Keep strings concise; no markdown inside JSON fields.
