"""
Tests for the parts that would hurt most if wrong:
  1. a dangerous / legal / misconduct email getting a canned reply
  2. telling a customer a visit date that isn't theirs
  3. personal data (Aadhaar, phone) leaking into any output
Plus a hand-labelled route for all 24 sample emails, so any rule change that
moves an email shows up as a failing test.

Run:  python -m unittest -v
"""

import copy
import json
import re
import unittest
from dataclasses import asdict
from pathlib import Path

import triage

DATA = json.loads(Path(__file__).with_name("client-inbox.json").read_text(encoding="utf-8"))

# Labelled by hand from reading every email, before trusting the code.
EXPECTED_ROUTES = {
    "m01": "escalate",     # 3rd chaser on SR-40112, visit window running out
    "m02": "needs_human",  # refund; no order data
    "m03": "escalate",     # consumer-forum threat, repeat fault on closed ticket
    "m04": "needs_human",  # SR-40130 unassigned, Hinglish
    "m05": "draft_ready",
    "m06": "no_reply",     # supplier invoice -> accounts
    "m07": "escalate",
    "m08": "needs_human",  # Aadhaar in email
    "m09": "draft_ready",
    "m10": "draft_ready",  # awaiting part
    "m11": "escalate",     # burning smell
    "m12": "draft_ready",
    "m13": "needs_human",  # cancellation must be done in the system
    "m14": "needs_human",  # SR-4011 is not a real ticket number
    "m15": "escalate",
    "m16": "no_reply",     # sales pitch
    "m17": "draft_ready",
    "m18": "needs_human",  # refund
    "m19": "draft_ready",
    "m20": "escalate",     # rude technician + cash demand
    "m21": "needs_human",  # SR-40160 not in export
    "m22": "draft_ready",  # repeat of m12, flagged
    "m23": "needs_human",  # installation, no process data
    "m24": "needs_human",  # Hinglish
}


def run(data=DATA):
    return {r.id: r for r in triage.triage(data)}


class RoutesMatchHandLabels(unittest.TestCase):
    def test_every_email_gets_the_expected_route(self):
        results = run()
        self.assertEqual(set(results), set(EXPECTED_ROUTES), "one result per email")
        wrong = {i: (results[i].route, want) for i, want in EXPECTED_ROUTES.items()
                 if results[i].route != want}
        self.assertEqual(wrong, {}, "got vs expected")


class NeverAutoAnswerRiskyEmails(unittest.TestCase):
    def test_safety_legal_misconduct_are_escalated_without_a_draft(self):
        results = run()
        for mid in ("m03", "m11", "m20"):
            self.assertEqual(results[mid].route, "escalate", mid)
            self.assertIsNone(results[mid].draft, mid)

    def test_risk_words_win_even_when_ticket_is_answerable(self):
        # A status question about a valid scheduled ticket that also mentions
        # sparks must not get the friendly "your visit is on..." template.
        data = copy.deepcopy(DATA)
        data["inbox"] = [{"id": "x1", "received": "2026-12-11T10:00:00+05:30",
                          "subject": "Status", "body": "SR-40087 status? The AC was sparking."}]
        r = run(data)["x1"]
        self.assertEqual(r.route, "escalate")
        self.assertIsNone(r.draft)


class NeverGiveTheWrongVisitDate(unittest.TestCase):
    def test_truncated_ticket_is_not_fuzzy_matched(self):
        r = run()["m14"]  # "SR-4011" -- SR-40112 / SR-40118 exist; don't guess
        self.assertEqual(r.route, "needs_human")
        self.assertIsNone(r.ticket_status)
        self.assertNotRegex(r.draft or "", r"December|am and|pm and")

    def test_unknown_ticket_gets_no_draft(self):
        r = run()["m21"]  # SR-40160 not in export
        self.assertEqual(r.route, "needs_human")
        self.assertIsNone(r.draft)

    def test_every_draft_quotes_its_own_ticket_date_and_slot(self):
        tickets = {t["ticket"]: t for t in DATA["open_tickets_export"]["tickets"]}
        for r in run().values():
            if not (r.draft and r.ticket in tickets):
                continue
            t = tickets[r.ticket]
            self.assertIn(r.ticket, r.draft, r.id)
            if t["visit_date"]:
                day = str(int(t["visit_date"][-2:]))
                self.assertRegex(r.draft, rf"\b{day} December\b", r.id)
            # No other ticket's number appears in the draft.
            others = set(tickets) - {r.ticket}
            self.assertFalse([o for o in others if o in r.draft], r.id)

    def test_relative_day_words(self):
        # m17 asks "confirmed for tomorrow?" on 11 Dec; visit is 12 Dec.
        self.assertIn("tomorrow (Saturday, 12 December)", run()["m17"].draft)


class PersonalDataNeverLeaks(unittest.TestCase):
    def test_aadhaar_and_phone_absent_from_all_output(self):
        results = list(run().values())
        dumped = json.dumps([asdict(r) for r in results], ensure_ascii=False)
        dumped += triage.to_markdown(results, DATA)
        for secret in ("4521 8890 1234", "452188901234", "90000 11223", "9000011223"):
            self.assertNotIn(secret, dumped)

    def test_redact_formats(self):
        clean, found = triage.redact("Aadhaar 4521-8890-1234? no: 452188901234, call 9876543210")
        # No run of 4+ digits may survive (catches dashed / spaced variants).
        self.assertNotRegex(clean, r"\d{4}", clean)
        self.assertIn("aadhaar_number", found)
        self.assertIn("phone_number", found)


if __name__ == "__main__":
    unittest.main()
