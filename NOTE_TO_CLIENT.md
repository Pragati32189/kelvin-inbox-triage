# Your support inbox: what we built and what we suggest

**To:** Head of Customer Operations, Kelvin Home Appliances
**Re:** AI replies for the support inbox

Thank you for sending Thursday's inbox and the ticket export. We read all 24 emails before building anything. Here is where we've landed.

## What we built

The tool reads every email and puts it in one of four piles. Where your ticket data supports a reply, it writes one. **It sends nothing.** Your team gets one review sheet ([out/review.md](out/review.md)):

| Pile | Thursday | What your team does |
|---|---|---|
| **Draft ready** | 7 | Check the drafted reply (visit date and slot taken from the ticket) and click send |
| **Needs an agent** | 9 | Refunds, a cancellation, an unassigned ticket, a mistyped or unknown ticket number, an installation request, emailed ID documents, a Hinglish email |
| **Escalate today** | 6 | A senior person calls the customer |
| **Not a customer** | 2 | A supplier invoice (forward it to Accounts) and a sales pitch |

14 of the 24 emails ask some version of "when is my technician coming?" Those are the emails the tool handles well.

## Where we'd push back

**1. Replying automatically to *every* email.** Six of Thursday's emails should never get an automatic reply. One customer reports a burning smell from a microwave (a safety issue). One threatens the consumer forum after a third failed repair. One says a technician demanded ₹500 in cash. One customer wrote three times about a technician who didn't show up. A polite template sent to any of them would do more damage than three agents' time is worth.

**2. "Just send it all to the model."** The inbox contains an Aadhaar number and personal phone numbers. Our tool masks these before anything is stored or drafted. We recommend a firm rule: identity documents never go to an outside AI service. Separately, one customer says your technician asked them to email their Aadhaar. That request is worth stopping at source.

**3. The ticket export is a snapshot from 7:00 am.** By 12:22 the customer on SR-40112 had written three times saying nobody came, while the export still showed "scheduled, 10 am–1 pm." An automatic reply built on that snapshot would have told them, confidently, the wrong thing. Before replies can go out on their own, they need to read your field-service system live.

**4. "Live by Monday."** Monday is realistic for the tool to run in *assist mode*: it sorts and drafts, and your team sends. Automatic sending should come later, and only for the narrowest category, once the numbers show it's safe.

## What we'd do next

1. **Week 1 (from Monday):** Your team works from the review sheet. For each draft they mark *sent as is*, *edited*, or *wrong pile*. That gives us a real accuracy figure instead of a guess.
2. **Week 1–2:** Connect read-only to the field-service system, so dates are always current.
3. **Week 3+:** If at least 95% of drafted "visit date" replies go out unedited for two weeks, turn on automatic sending for that category only. Everything else stays with your team.
4. **In parallel:** Fewer "when is my technician coming?" emails would save more time than replying to them faster. An SMS with the visit slot the day before, and another when the technician is on the way, would prevent most of them.

## What we need from you

- Who owns escalations (safety, legal, staff conduct), and how fast should they respond?
- Should replies match the customer's language (Hindi or Hinglish), or go out in English?
- Sign-off on the wording of the two reply templates in the review sheet.
- Where refund and order data lives. It wasn't in the export, so refund questions go to an agent for now.
