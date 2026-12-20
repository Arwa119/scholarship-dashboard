# Research queue (master: main session)

| # | Job | Output | Status |
|---|-----|--------|--------|
| 1 | Language backfill, batch 1 (37 existing) | lang_1.json | done (37) |
| 2 | Language backfill, batch 2 (37 existing) | lang_2.json | done (37) |
| 3 | Language backfill, batch 3 (36 existing) | lang_3.json | done (36; 5 unknown) |
| 4 | Language backfill, batch 4 (36 existing) | lang_4.json | done (36; 6 unknown: GOI-IES, JJ/WBGSP, Clarendon, GREAT, Reach Oxford, SINGA) |
| 5 | Summer research internships - Europe | intern_europe.json | done (14) |
| 6 | Summer research internships - Asia, Middle East, Americas, Oceania | intern_world.json | done (12; search cap hit - Science Tokyo, Kyoto, NAIST, UNIST, SNU unchecked) |
| 7 | Government and bilateral scholarships open to Pakistan | gov.json | done (12, 3 verified; search cap - Saudi, Greece, Cyprus, Mauritius, Austria unchecked) |
| 8 | University-funded master's scholarships (non-Canada, non-Erasmus) | uni.json | done (23) |
| 9 | Other channels: Pakistan-specific, women-in-STEM, foundations, funded summer schools | channels.json | done (15, 3 verified) |
| 10 | Master review: dedupe, eligibility, overrides | overrides.json | round 1 done (CDE, CERN openlab, MBZUAI UGRIP downgraded) |
| 11 | Tester agent: re-verify deadlines + language claims, use the UI | - | done (2 P1, 7 P2 fixed) |

Code (master, done 2026-12-20): `language` block + `internship` category in merge/check; `lang` filter in API; English-test filter, language panel and row hint in UI; English hint in daily email; tests updated.

Round 2 (2026-12-20): tester agent fact-checked 15 records + Oxford/Chevening/SH language; 13 confirmed, CSC Type B 28 Feb unverifiable, Stipendium Hungaricum timing wrong (fixed). UI/logic fixes applied (French-taught excluded from "no test", Duolingo "not listed" vs "not accepted", strict filter = required yes, API status/sort). All tester P1/P2 items resolved in overrides.json or code.

Open gaps: Science Tokyo, Kyoto, NAIST, UNIST, SNU internships; Saudi, Greece, Cyprus, Mauritius, Austria govt; Germany/Ireland/Edinburgh/Imperial/US research MS; 2027 calls not yet out for most estimated dates.
