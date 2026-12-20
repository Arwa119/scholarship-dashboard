# Record schema (research agents MUST follow exactly)

Today is 2026-12-20. Output = a JSON array written with the Write tool (UTF-8) to the path given in your task.

```json
{
  "id": "kebab-case-unique-slug",
  "name": "Official programme/scholarship name",
  "provider": "Awarding body or coordinating university",
  "category": "erasmus | masters | research | internship | other",   // internship = summer/visiting research internship (non-degree)
  "country": "Host country or 'Multiple (EU)'",
  "levels": ["Masters"],            // any of: Masters, PhD, Research, Bachelor, Non-degree
  "funding": "Full | Partial | Fee waiver | Varies",
  "funding_details": "1-2 sentences: what is covered, amounts",
  "deadline": "YYYY-MM-DD or null", // the NEXT deadline relevant to the applicant from today (2026-12-19)
  "deadline_precision": "exact | month | estimated | rolling | unknown",
  "opens": "YYYY-MM-DD or null",    // application opening date if known
  "deadline_note": "short context: round 1 vs 2, time zone, 'current cycle closed 6 Oct 2026; next expected ~Oct 2027', etc.",
  "eligibility": "2-3 sentences, concrete (degree, GPA, nationality, age, experience)",
  "documents": ["CV", "Transcript", "Motivation letter", "2 reference letters", "IELTS/TOEFL", "..."],
  "english_test": "e.g. IELTS 6.5 (min 6.0 each) / TOEFL iBT 90; or 'Not required'",
  "official_url": "the official programme page (not an aggregator)",
  "source_urls": ["official pages you actually read"],
  "verified": true,                 // true ONLY if you read the deadline on an official page during this task
  "fit": "high | medium | low",     // for the applicant profile below
  "fit_note": "one sentence why",
  "pakistan_eligible": true,
  "tags": ["AI", "Data Science", "..."],
  "language": {                     // REQUIRED on every record - read the official language/admissions page
    "required": "yes | no | waivable | unknown", // waivable = test can be replaced by English-medium (MOI) letter/transcript
    "when": "at_application | after_selection | not_required | unknown",
                                    // at_application = score must be uploaded by the deadline;
                                    // after_selection = conditional offer / submit before enrolment or visa
    "tests": ["IELTS", "TOEFL", "Duolingo", "PTE", "Cambridge", "MOI"],  // every accepted proof, MOI = English-medium letter
    "ielts": "6.5 overall (6.0 each) or null",
    "toefl": "90 iBT or null",
    "duolingo": "120 or null",      // ONLY if Duolingo English Test is explicitly accepted; give the minimum score
    "moi_accepted": true,           // true / false / null (unknown). True only if the official page says an English-medium degree or MOI letter is accepted / waives the test, AND Pakistan qualifies (some list only native-English countries -> false)
    "note": "one sentence, e.g. 'IELTS may be submitted until 30 June after a conditional offer'",
    "source": "official URL where the language rule was read"
  },
  "application_fee": {              // REQUIRED on every record - read the official application/fees page
    "required": true,               // true = applicant must pay to apply; false = free to apply; null = not stated
    "amount": "CAD 168.25 or null", // currency + amount as stated
    "waiver": "waivers and fee notes in one line: who can get it waived (e.g. 'waived for scholarship applicants', 'fee waiver for low-income countries incl. Pakistan') or null",
    "source": "official URL where the fee was read"
  }
}
```

Rules
- Language: read the actual official language-requirement page (programme page, graduate school English requirements, or call PDF). Never assume Duolingo or MOI is accepted. If the programme page defers to a university-wide page, follow it. Unknown = "unknown"/null.
- `deadline`: if month is known but day is not, use the LAST day of the month and precision "month". If the current cycle already closed, give the expected next-cycle date with precision "estimated" (based on past pattern) and say so in deadline_note. Rolling/program-specific → precision "rolling" with the earliest realistic date for a Fall-2027 CS applicant if one exists, else null.
- For Erasmus Mundus: the deadline is the one for SCHOLARSHIP applicants (non-EU). Note self-funded later rounds in deadline_note.
- Only official sites count as verification (programme site, university, government, EACEA). Aggregators (mastersportal, opportunitiesforyouth, scholarship blogs) may be used for leads only, never as the verification source.
- If a site blocks fetching, try another official page (FAQ, call PDF, admissions page) or a search snippet of the official domain; if still unverified set verified=false and explain in deadline_note.
- Never invent dates or requirements. Unknown = say unknown.
- Keep strings concise; no markdown inside fields.

# Applicant profile (for `fit`)
Pakistani female, BSc Computer Science, UET Lahore (Sep 2023 – expected mid 2027), CGPA 3.93/4.00, top 1% of cohort.
Experience: Software developer (LLM chatbots, React/Next.js frontends, FastAPI) Jan–Dec 2026; Mitacs Globalink research intern (ML / transfer learning for agriculture, Univ. of Guelph) Jul–Oct 2026; web/automation dev 2025; TA 2024–25.
Interests: ML, deep learning, LLMs/AI agents, applied AI (health, agriculture), HCI/software. Target: fully funded Master's starting Fall 2027. No IELTS taken yet. UET Lahore teaches in English (MOI letter obtainable). Final-year undergrad during 2026-27; graduates ~June-July 2027.
Internship fit: high if CS/AI research, funded (stipend or travel+housing), open to Pakistani undergrads/fresh grads in summer 2027 (watch for 'must be enrolled during the internship' rules - say so in fit_note). Fit = high if the programme is CS/AI/data/software-centred and she is clearly eligible; medium if CS grads are accepted but the field is adjacent (geo, imaging, photonics, bio, law+AI, mechatronics) or eligibility has a catch; low if barely relevant or a blocker exists (needs work experience, PhD only, not open to Pakistanis, humanities-only).
