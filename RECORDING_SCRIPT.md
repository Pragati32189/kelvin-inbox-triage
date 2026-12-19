# Screen recording script (about 2½ minutes)

The goal is to show it running, show the decisions it makes, and show that the tests catch real bugs. Read the **Say** lines roughly as written.

## Before you record

- Open a **new** terminal in the repo folder and run `python --version`. If Python isn't found, use `py` in place of `python` in every command below.
- In VS Code, open `README.md`, `NOTE_TO_CLIENT.md` and `out/review.md`, and close everything else.
- Increase the terminal font size, and clear the terminal (`cls`).
- Record with Windows Snipping Tool (Win + Shift + R) or Loom, with the microphone on.

---

## 1. The ask (0:00–0:20)

**Show:** `client-inbox.json`, scrolled to `client_brief.message`.

**Say:** "The client wants AI to auto-reply to every support email, live by Monday, and to 'just send it all to the model.' Before building anything I read all 24 emails. Several of them should never get an automatic reply, so I built triage with grounded drafts, and nothing is sent automatically."

## 2. Run it (0:20–0:50)

**Run:** `python triage.py`

**Say:** "It runs with one command, using only the standard library, with no API keys. Every email gets one of four routes and a written reason: escalate, needs a human, draft ready, or no reply. On Thursday's inbox that's 6 escalations, 9 for an agent, 7 drafts and 2 non-customers."

**Point at:** m11 (escalate, burning smell), m14 (`SR-4011`, needs_human), m06 and m16 (no_reply).

## 3. What the team sees (0:50–1:35)

**Show:** `out/review.md` in Markdown preview (Ctrl + Shift + V).

**Say, while scrolling:**
- Escalate section, **m11**: "A burning smell from a microwave is a safety issue. It goes to a person, with no template."
- **m01/m07/m15**: "The same customer wrote three times about a technician who didn't show up. The 7 am export still says 'scheduled', so an auto-reply would have told them the wrong thing."
- Needs-agent section, **m08**: "The Aadhaar number has been redacted. It never appears in the output."
- **m14**: "`SR-4011` is one digit short of two real tickets. The tool doesn't guess; it asks the customer for the right number."
- Draft-ready section, **m17**: "Drafts only use fields from the ticket export. The customer asked 'is it confirmed for tomorrow?', and the draft says tomorrow, Saturday 12 December, 2 to 5 pm."

## 4. Tests (1:35–2:15)

**Run:** `python -m unittest -v`

**Say:** "There are nine tests covering the things I'd least want to get wrong. Risky emails never get a draft, no draft quotes the wrong date, and personal data never leaks. There's also a golden test of all 24 routes, which I labelled by hand before writing any code."

**Optional (+20 s), show that the tests can fail:**
1. In `triage.py`, delete `"burning", ` from `SAFETY_WORDS` and save.
2. Run `python -m unittest` and show **FAILED (failures=2)**.
3. Undo with Ctrl + Z, save, and run again to show **OK**.

**Say:** "If I remove one safety keyword, the tests fail. Writing these tests also caught a real bug: an Aadhaar number written with dashes wasn't being redacted."

## 5. The note (2:15–2:35)

**Show:** `NOTE_TO_CLIENT.md`, the "Where we'd push back" section.

**Say:** "The note tells the client what's realistic for Monday: assist mode, where the team checks every reply. Auto-send comes later, one category at a time, once at least 95% of drafts are going out unedited. It also makes the case that sending the visit slot by SMS would prevent most of these emails in the first place."

## End

Stop the recording. Upload it to Loom or as an unlisted YouTube video, then replace the placeholder link under **Demo** in `README.md`.
