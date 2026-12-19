"""
Support-inbox triage for Kelvin Home Appliances.

Reads one day of the support inbox and the service-ticket export, and for
every email decides who should handle it:

  draft_ready  - a reply has been drafted from the ticket data; an agent
                 glances at it and sends it
  needs_human  - an agent has to look something up or act (refund, cancel,
                 unknown ticket, ...); a starter draft is given when one is safe
  escalate     - safety, legal threat, staff misconduct, or a customer chasing
                 repeatedly; goes to a senior person, never auto-answered
  no_reply     - not a customer (vendor invoice, sales pitch); forward or ignore

Nothing is sent. The output is a review sheet for the support team.

Usage:  python triage.py [path/to/client-inbox.json] [--out DIR]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

# --------------------------------------------------------------------------
# Patterns
# --------------------------------------------------------------------------

# "SR-40112", "SR 40112", "sr40112", "sr 40133". Captures the digits.
TICKET_RE = re.compile(r"\bSR[-\s]?(\d{3,7})\b", re.IGNORECASE)
VALID_TICKET_DIGITS = 5          # every ticket in the export has 5 digits
ORDER_RE = re.compile(r"\bKH-\d+\b", re.IGNORECASE)

# Personal data that must not be stored, echoed in drafts, or sent to a model.
AADHAAR_RE = re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b")
PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{4}[\s-]?\d{5}\b")

SAFETY_WORDS = ["burning", "burnt", "smoke", "smoking", "spark", "sparking",
                "electric shock", "shock", "fire", "melting", "melted"]
LEGAL_WORDS = ["consumer forum", "consumer court", "lawyer", "legal notice",
               "legal action", "police", "court"]
MISCONDUCT_WORDS = ["rude", "abusive", "misbehaved", "misbehaviour", "misbehavior",
                    "in cash", "bribe", "asked for money", "asked for ₹"]
REPEAT_FAULT_WORDS = ["third visit", "again", "same problem", "still not fixed"]
REFUND_WORDS = ["refund", "money back"]
CANCEL_WORDS = ["cancel"]
INSTALL_WORDS = ["installation", "install"]
VENDOR_HINTS = ["overdue", "arrange payment", "payment reminder", "pvt ltd"]
SALES_HINTS = ["would love 15 minutes", "partnership", "book a demo",
               "cut your ticket volume", "used by 200+ brands"]
# Common Hindi words written in Latin script (Hinglish).
HINGLISH_WORDS = ["kab", "hai", "aayega", "batao", "bhaiya", "kar rahe",
                  "hoga", "mera", "kal se"]


def _has_any(text: str, words: list[str]) -> list[str]:
    t = text.lower()
    # Whole words/phrases only, so "court" does not match "courteous".
    return [w for w in words if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", t)]


# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------

@dataclass
class Result:
    id: str
    received: str
    subject: str
    body_redacted: str
    route: str = ""
    reasons: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    ticket: str | None = None
    ticket_status: str | None = None
    forward_to: str | None = None
    draft: str | None = None


def redact(text: str) -> tuple[str, list[str]]:
    """Mask Aadhaar and phone numbers. Returns (clean_text, what_was_found)."""
    found = []
    if AADHAAR_RE.search(text):
        found.append("aadhaar_number")
        text = AADHAAR_RE.sub("[AADHAAR REDACTED]", text)
    if PHONE_RE.search(text):
        found.append("phone_number")
        text = PHONE_RE.sub("[PHONE REDACTED]", text)
    return text, found


def extract_tickets(text: str) -> list[str]:
    """All ticket-looking references, normalised to 'SR-<digits>', in order."""
    seen = []
    for digits in TICKET_RE.findall(text):
        t = f"SR-{digits}"
        if t not in seen:
            seen.append(t)
    return seen


# --------------------------------------------------------------------------
# Reply wording (only ever built from ticket-export fields)
# --------------------------------------------------------------------------

def _fmt_slot(slot: str) -> str:
    """'14:00-17:00' -> '2 pm and 5 pm'."""
    def one(hhmm: str) -> str:
        h, m = (int(x) for x in hhmm.split(":"))
        suffix = "am" if h < 12 else "pm"
        h12 = h % 12 or 12
        return f"{h12}{':%02d' % m if m else ''} {suffix}"
    start, end = slot.split("-")
    return f"{one(start)} and {one(end)}"


def _fmt_day(visit: date, asked_on: date) -> str:
    label = f"{visit.strftime('%A')}, {visit.day} {visit.strftime('%B')}"
    if visit == asked_on:
        return f"today ({label})"
    if visit == asked_on + timedelta(days=1):
        return f"tomorrow ({label})"
    return label


GREETING = "Hello,\n\n"
SIGNOFF = "\n\nRegards,\nKelvin Home Appliances Customer Care"


def draft_for_ticket(ticket: dict, asked_on: date) -> str | None:
    """A reply for statuses we can answer from the export alone, else None."""
    t, product, status = ticket["ticket"], ticket["product"], ticket["status"]
    if status == "scheduled" and ticket.get("visit_date") and ticket.get("slot"):
        visit = date.fromisoformat(ticket["visit_date"])
        return (GREETING +
                f"Thank you for writing in about your {product} service request {t}. "
                f"Our technician visit is scheduled for {_fmt_day(visit, asked_on)}, "
                f"between {_fmt_slot(ticket['slot'])}. If this time no longer works "
                f"for you, please reply to this email." + SIGNOFF)
    if status == "awaiting_part":
        return (GREETING +
                f"Thank you for writing in about your {product} service request {t}. "
                f"We are waiting for a spare part needed for the repair, so a visit "
                f"date has not been fixed yet. We will contact you once the part arrives. "
                f"We are sorry for the wait."
                + SIGNOFF)
    return None


# --------------------------------------------------------------------------
# Triage
# --------------------------------------------------------------------------

def triage(data: dict) -> list[Result]:
    tickets = {t["ticket"]: t for t in data["open_tickets_export"]["tickets"]}
    inbox = data["inbox"]

    # How many emails mention each valid ticket today (to spot chasers).
    mentions: dict[str, list[str]] = defaultdict(list)
    for m in inbox:
        for t in extract_tickets(m["subject"] + " " + m["body"]):
            mentions[t].append(m["id"])

    results = []
    for m in inbox:
        results.append(_triage_one(m, tickets, mentions))
    return results


def _triage_one(m: dict, tickets: dict, mentions: dict) -> Result:
    text = f"{m['subject']}\n{m['body']}"
    clean_body, pii = redact(m["body"])
    r = Result(id=m["id"], received=m["received"], subject=m["subject"],
               body_redacted=clean_body)
    r.flags += [f"pii:{p}" for p in pii]
    asked_on = datetime.fromisoformat(m["received"]).date()

    refs = extract_tickets(text)
    ticket_id = refs[0] if refs else None
    r.ticket = ticket_id
    ticket = tickets.get(ticket_id) if ticket_id else None
    if ticket:
        r.ticket_status = ticket["status"]

    hinglish = len(_has_any(text, HINGLISH_WORDS)) >= 2
    if hinglish:
        r.flags.append("language:hinglish")

    # ---- 1. Not a customer --------------------------------------------------
    if "invoice" in text.lower() and _has_any(text, VENDOR_HINTS):
        r.route, r.forward_to = "no_reply", "accounts-payable"
        r.reasons.append("Supplier payment reminder, not a customer. Forward to Accounts.")
        return r
    if _has_any(text, SALES_HINTS):
        r.route = "no_reply"
        r.reasons.append("Sales pitch, not a customer. No reply needed.")
        return r

    # ---- 2. Escalations: a person must own these ----------------------------
    if hits := _has_any(text, SAFETY_WORDS):
        r.route = "escalate"
        r.reasons.append(f"Possible safety hazard ({', '.join(hits)}). "
                         "Call the customer today; tell them not to use the appliance.")
    if hits := _has_any(text, LEGAL_WORDS):
        r.route = "escalate"
        r.reasons.append(f"Legal / consumer-forum threat ({', '.join(hits)}).")
    if hits := _has_any(text, MISCONDUCT_WORDS):
        r.route = "escalate"
        r.reasons.append("Complaint about technician conduct or a cash demand. "
                         "Goes to the service manager, not a template.")
    if ticket and ticket["status"] == "closed" and _has_any(text, REPEAT_FAULT_WORDS):
        r.route = "escalate"
        r.reasons.append(f"{ticket_id} is closed but the customer says the fault is back. "
                         "Reopen and review the repeat repair.")
    if ticket_id and len(mentions.get(ticket_id, [])) >= 3:
        r.route = "escalate"
        r.reasons.append(f"Customer has written {len(mentions[ticket_id])} times today about "
                         f"{ticket_id} ({', '.join(mentions[ticket_id])}). Call them and send one "
                         "reply to the whole thread.")
    if r.route == "escalate":
        return r

    # ---- 3. Needs a person to act or look something up ----------------------
    if _has_any(text, REFUND_WORDS):
        order = ORDER_RE.search(text)
        r.route = "needs_human"
        r.reasons.append(f"Refund query{' for ' + order.group(0) if order else ''}. "
                         "Order and refund data are not in the ticket export; refunds team to check.")
        return r
    if _has_any(text, CANCEL_WORDS):
        r.route = "needs_human"
        r.reasons.append(f"Cancellation request for {ticket_id or 'unknown ticket'}"
                         f"{' (visit ' + ticket['visit_date'] + ')' if ticket and ticket.get('visit_date') else ''}. "
                         "An agent must cancel it in the field-service system before confirming.")
        return r
    if "aadhaar_number" in pii:
        r.route = "needs_human"
        r.reasons.append("Customer emailed an Aadhaar number (redacted here). Attach their documents "
                         "to the ticket, then delete the email. Check why the technician asked for Aadhaar by email.")
        return r
    if not ticket_id and _has_any(text, INSTALL_WORDS):
        r.route = "needs_human"
        r.reasons.append("New installation request. The data has no installation process "
                         "to quote from, so an agent replies.")
        return r

    # ---- 4. Ticket status questions: answer only from the export ------------
    if not ticket_id:
        r.route = "needs_human"
        r.reasons.append("No ticket number found and no rule matched.")
        return r

    digits = ticket_id.split("-")[1]
    if len(digits) != VALID_TICKET_DIGITS:
        r.route = "needs_human"
        r.reasons.append(f"'{ticket_id}' is not a valid ticket number (ours have "
                         f"{VALID_TICKET_DIGITS} digits). Not guessing which ticket they meant.")
        r.draft = (GREETING + f"Thank you for your email. We could not find the ticket number "
                   f"{ticket_id}. Could you check it and reply with the full number "
                   f"(for example SR-40000), or the phone number used for the booking?" + SIGNOFF)
        return r

    if not ticket:
        r.route = "needs_human"
        r.reasons.append(f"{ticket_id} is not in the ticket export (it may have been created after "
                         "the 07:00 export). Agent to check the live system.")
        return r

    draft = draft_for_ticket(ticket, asked_on)
    if draft is None:
        r.route = "needs_human"
        r.reasons.append(f"{ticket_id} status is '{ticket['status']}'. No date to give; "
                         "needs a person to assign or chase it.")
        return r

    r.draft = draft
    if hinglish:
        r.route = "needs_human"
        r.reasons.append("Draft is ready, but the customer wrote in Hinglish. "
                         "Agent to confirm the reply language.")
    else:
        r.route = "draft_ready"
        r.reasons.append(f"Status question; answered from the ticket export ({ticket_id}: {ticket['status']}).")
    if len(mentions.get(ticket_id, [])) == 2:
        r.flags.append(f"repeat:{'+'.join(mentions[ticket_id])}")
        r.reasons.append("Second email about this ticket today. Check the first one was answered.")
    return r


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------

ROUTE_ORDER = ["escalate", "needs_human", "draft_ready", "no_reply"]
ROUTE_TITLE = {
    "escalate": "Escalate: senior person today",
    "needs_human": "Needs an agent",
    "draft_ready": "Draft ready: check and send",
    "no_reply": "No customer reply",
}


def to_markdown(results: list[Result], data: dict) -> str:
    exported = data["open_tickets_export"]["exported_at"]
    counts = {k: sum(1 for r in results if r.route == k) for k in ROUTE_ORDER}
    lines = [
        "# Support inbox triage: review sheet",
        "",
        f"{len(results)} emails. Ticket data as of {exported}. **Nothing has been sent.**",
        "",
        "| Route | Count |", "|---|---|",
        *[f"| {ROUTE_TITLE[k]} | {counts[k]} |" for k in ROUTE_ORDER],
        "",
    ]
    for route in ROUTE_ORDER:
        group = [r for r in results if r.route == route]
        if not group:
            continue
        lines += [f"## {ROUTE_TITLE[route]} ({len(group)})", ""]
        for r in group:
            lines += [f"### {r.id}: {r.subject}", "",
                      f"> {r.body_redacted}", ""]
            meta = []
            if r.ticket:
                meta.append(f"Ticket **{r.ticket}**" + (f" ({r.ticket_status})" if r.ticket_status else " (not in export)"))
            if r.forward_to:
                meta.append(f"Forward to **{r.forward_to}**")
            if r.flags:
                meta.append("Flags: " + ", ".join(f"`{f}`" for f in r.flags))
            if meta:
                lines += [" · ".join(meta), ""]
            lines += [f"- {reason}" for reason in r.reasons] + [""]
            if r.draft:
                lines += ["**Draft reply:**", "", "```text", r.draft, "```", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("inbox", nargs="?", default=str(Path(__file__).with_name("client-inbox.json")))
    p.add_argument("--out", default=str(Path(__file__).with_name("out")))
    args = p.parse_args(argv)

    data = json.loads(Path(args.inbox).read_text(encoding="utf-8"))
    results = triage(data)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(
        json.dumps([asdict(r) for r in results], indent=2, ensure_ascii=False), encoding="utf-8")
    (out / "review.md").write_text(to_markdown(results, data), encoding="utf-8")

    # Console summary
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(f"{'id':<4} {'route':<12} {'ticket':<9} reason")
    for r in results:
        print(f"{r.id:<4} {r.route:<12} {(r.ticket or '-'):<9} {r.reasons[0][:80]}")
    counts = {k: sum(1 for r in results if r.route == k) for k in ROUTE_ORDER}
    print("\n" + "  ".join(f"{k}={v}" for k, v in counts.items()))
    print(f"Wrote {out / 'review.md'} and {out / 'results.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
