# Kelvin Home Appliances: support-inbox triage

The client asked for AI that auto-replies to every support email by Monday. Having read the data, I think the first thing to put in front of their team is **triage plus grounded drafts, with nothing sent automatically**. This repo holds that tool, its output for all 24 sample emails, tests, and the note to the client.

## Run it

Python 3.10+ and the standard library only. No packages, no API keys.

```bash
python triage.py          # reads client-inbox.json, writes out/review.md and out/results.json
python -m unittest -v     # 9 tests
```

## What's here

| File | What |
|---|---|
| [triage.py](triage.py) | The tool. Sorts each email into `escalate` / `needs_human` / `draft_ready` / `no_reply`, redacts personal data, and drafts replies only from ticket-export fields |
| [out/review.md](out/review.md) | **The thing the support team sees.** All 24 emails, grouped by pile, with reasons and drafts |
| [out/results.json](out/results.json) | The same, as data |
| [test_triage.py](test_triage.py) | Tests |
| [NOTE_TO_CLIENT.md](NOTE_TO_CLIENT.md) | The note to the client |
| [client-inbox.json](client-inbox.json) | The client's sample data (invented) |

Result on the sample: **6 escalate, 9 needs an agent, 7 draft ready, 2 not a customer.**

## Approach

1. Read all 24 emails and labelled each one by hand *before* writing code (the labels are `EXPECTED_ROUTES` in the tests). The data is full of traps: a burning microwave, a consumer-forum threat, a cash demand by a technician, an Aadhaar number, a supplier invoice, a sales pitch, a truncated ticket number (`SR-4011`, which is one digit short of two real tickets), a ticket missing from the export, Hinglish, and one customer chasing three times about a no-show the 07:00 export still calls "scheduled."
2. Built a rules engine rather than calling a model. There are 24 emails and the risky cases are keyword-obvious. Rules are deterministic, cost nothing, and every decision carries a written reason the client's team can read. The priority order is *not a customer → escalate → needs a person → answer from ticket data*, so a risk signal always beats a friendly template.
3. Drafts are built **only** from fields in the ticket export (product, status, date, slot). The tool never guesses at ticket numbers. I also removed a promise from my own first template ("the technician will call before arriving") because nothing in the client's data supports it.

## How I checked it

- **Hand labels as a golden test.** All 24 routes must match what I decided by reading. Any rule change that moves an email fails the test.
- **The three things I'd least want to get wrong**, each with its own test: (a) safety, legal or misconduct emails never get a draft, even when they mention a valid ticket; (b) no draft names a date that isn't its own ticket's, and mistyped or unknown tickets get no date; (c) Aadhaar and phone numbers appear nowhere in the output.
- **The tests catch real bugs.** Deleting `"burning"` from the safety keywords makes 2 tests fail. Writing the redaction test also exposed a real bug: a dashed Aadhaar (`4521-8890-1234`) wasn't masked. A loose assertion had let it pass, so I fixed both the regex and the test.
- Checked weekday names by hand (12 Dec 2026 is a Saturday), and confirmed the relative "tomorrow" wording on m17, which asks "is it confirmed for tomorrow?"

## What I'd change / do differently

- **Thread by sender, not by ticket number.** The sample has no sender addresses, so I group chasers by ticket. That misses a follow-up that doesn't repeat the number, and it would wrongly merge two customers on one ticket. With real mail headers, I'd thread on `From` plus `In-Reply-To`.
- **Keyword rules won't hold up at 1,800 a week.** The next step is a model classifier running *behind* redaction, with these rules kept as a hard override for safety, legal and misconduct. It should be evaluated against a few hundred hand-labelled emails, not 24.
- I'd have liked a time-aware check: a "scheduled today" ticket whose slot has already passed is a likely no-show and should escalate on its own.

## Stretch: 1,800 emails a week

- **Compute cost** of the rules engine is effectively zero. Adding a model for classification and drafting means roughly 1–1.5k tokens per email, so about 2–3M tokens a week. At current mid-tier API prices that comes to single- or low-double-digit dollars a week (check the provider's price sheet). Either way, it's a rounding error.
- **The real costs** are (1) a read-only integration with the field-service system so dates are live, (2) mailbox or helpdesk integration (Gmail, Outlook or Freshdesk API) to pull mail and push drafts, and (3) agent time reviewing drafts. On Thursday's mix, only ~30% of mail is draftable from ticket data, so the saving comes from faster replies on that 30% and from routing, not from removing the team.
- **Trust and review:** agents mark each draft *sent as is / edited / wrong pile*. Auto-send turns on per category only after ≥95% *sent as is* over two weeks, and turns off again if that rate drops. Every decision keeps its written reason, so a wrong pile can be traced to a rule.

## Notes

- **Tooling:** the brief asked for Codex. This was built with Claude Code (Anthropic) instead, because that's the agent I was working in.
- No model API is used, so there are no keys. No secrets or employer code are included.
- Time: about an hour. Not done: the screen recording, and live-system integration (out of scope).
