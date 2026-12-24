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

## Round 3 (2026-12-20): gaps + application fees
| # | Job | Output | Status |
|---|-----|--------|--------|
| 12-15 | Application fee backfill, 4 batches (221 records) | fee_1..4.json | done (221: ~92 fee, ~41 free, ~88 not stated) |
| 16 | Internships gap: Japan, Korea, China/HK/Taiwan/SG, Middle East, Aus/NZ, N. America | intern_asia2.json | done (7; NUS SoC + Taiwan IIPP strong) |
| 17 | Government gap: Middle East, Africa, Americas, Central Asia | gov_mea.json | done (11; Qatar Univ MSc best) |
| 18 | Government gap: Europe | gov_europe.json | done (4; most European govt schemes exclude Pakistan) |
| 19 | Government gap: Asia-Pacific | gov_apac.json | done (14; overlaps uni_world2 on POSTECH, GIST, DGIST, UNIST, NTHU, UQ, Melbourne) |
| 20 | University gap: UK + Ireland | uni_uk_ie.json | done (21; mostly partial tuition awards) |
| 21 | University gap: continental Europe | uni_europe2.json | done (22; Paris-Saclay overlaps gov_europe) |
| 22 | University gap: Asia, Middle East, USA, Oceania | uni_world2.json | done (16; conflicts with gov_mea on Qatar Univ; Turkish/Khalifa duplicates) |
| 23 | Master review + tester | overrides.json | done: 12 duplicates dropped; tester 3 P1 + 3 P2 fixed (IIPP enrolment, Sabanci estimate, POSTECH fee, tick clipping, email docs list, fit rule) |
| 24 | Daily cloud research routine (RESEARCH_ROUTINE.md) | scheduled task | blocked: GitHub not connected to Claude; repo not pushed |

## Round 4 (2026-12-23): UAE/Saudi, Turkey, Europe internships pass 2, conferences & fellowships
| # | Job | Output | Status |
|---|-----|--------|--------|
| 25 | UAE + Saudi deep sweep | gulf2.json | done (3 new; most funded UAE/Saudi routes already listed or nationals-only) |
| 26 | Turkey deep sweep (TUBITAK 2215, METU, ITU...) | turkey2.json | done (7; ITU-DeepMind + Ozyegin best; TUBITAK 2215 discontinued) |
| 27 | Europe internships pass 2 | intern_europe2.json | done (3: IMDEA Software, EPFL E3, BSC; most others partner/home-only) |
| 28 | Conference travel grants + fellowships | conf_fellow.json | done (13; GSoC, Outreachy, SIGCHI Marsden, EACL, WiML...) |

## Round 5 (2026-12-24): re-verify + Turkey/Italy internships + Nordic/Swiss + China + cold-email countries page
| # | Job | Output | Status |
|---|-----|--------|--------|
| 29-30 | Re-verify 115 records closing within 70 days | _verify_1/2_out.json | done (82 confirmed, 16 changed, 17 unverifiable) |
| 31 | Turkey + Italy internships & fellowships | tr_it_intern.json | done (2 UN Rome internships; + Koç KUSRP added by master as low fit) |
| 32 | Finland / Norway / Switzerland (+DK/AT) master's | nordic_swiss.json | done (5; Norway none, Swiss none new, Finland mostly discounts) |
| 33 | China master's | china2.json | done (20; 16 verified; MOI routes: Tianjin, HIT, HUST, DUT, CUG, WHU, Nankai) |
| 34 | Cold-email countries guide | data/countries.json | done (34 countries; top picks Japan, Canada, Taiwan, Korea, Hong Kong) |

## Round 6 (2026-12-24): full tester pass
| # | Job | Output | Status |
|---|-----|--------|--------|
| 35-38 | Fact-check the 243 records not re-verified today (4 x ~61) | _test_1..4_out.json | done (161 confirmed, 65 changed, 17 unverifiable) |
| 39 | Fact-check countries guide (34) | _countries_test_out.json | done (15 confirmed, 15 changed, 4 unverifiable; all GPI ranks correct) |
| 40 | UI + email user test (live site) | report | done (1 P1 + 7 P2 fixed in code; data items fixed) |
