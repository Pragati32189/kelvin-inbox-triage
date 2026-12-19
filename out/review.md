# Support inbox triage: review sheet

24 emails. Ticket data as of 2026-12-11T07:00:00+05:30. **Nothing has been sent.**

| Route | Count |
|---|---|
| Escalate: senior person today | 6 |
| Needs an agent | 9 |
| Draft ready: check and send | 7 |
| No customer reply | 2 |

## Escalate: senior person today (6)

### m01: Where is my technician?

> My AC service was booked for today between 10 and 1. Nobody has called. Ticket SR-40112. Please tell me when he will come.

Ticket **SR-40112** (scheduled)

- Customer has written 3 times today about SR-40112 (m01, m07, m15). Call them and send one reply to the whole thread.

### m03: washing machine leaking AGAIN

> This is the third visit. Third. The technician replaced the same pipe twice and it is leaking again. If this is not fixed this week I am going to the consumer forum. SR-39877. Call me on [PHONE REDACTED].

Ticket **SR-39877** (closed) · Flags: `pii:phone_number`

- Legal / consumer-forum threat (consumer forum).
- SR-39877 is closed but the customer says the fault is back. Reopen and review the repeat repair.

### m07: Re: Where is my technician?

> Following up on my earlier mail. Still nobody. SR-40112. It is 9:40 now.

Ticket **SR-40112** (scheduled)

- Customer has written 3 times today about SR-40112 (m01, m07, m15). Call them and send one reply to the whole thread.

### m11: Burning smell from the microwave

> The microwave started smelling of burning plastic while heating milk and the display went off. I have unplugged it. Is it safe to use? Do I need a technician? Model KMW-25, bought in October.

- Possible safety hazard (burning). Call the customer today; tell them not to use the appliance.

### m15: Re: Re: Where is my technician?

> Third mail. SR-40112. I took the day off for this. Very disappointed.

Ticket **SR-40112** (scheduled)

- Customer has written 3 times today about SR-40112 (m01, m07, m15). Call them and send one reply to the whole thread.

### m20: Wrong technician behaviour

> The technician who came yesterday for SR-40093 was rude to my mother and asked for ₹500 extra in cash 'for parts'. Is this your policy?

Ticket **SR-40093** (closed)

- Complaint about technician conduct or a cash demand. Goes to the service manager, not a template.

## Needs an agent (9)

### m02: Refund

> I returned the mixer grinder on 2 December, courier picked it up. Still no refund. Order KH-77821.

- Refund query for KH-77821. Order and refund data are not in the ticket export; refunds team to check.

### m04: technician kab aayega

> Bhaiya mera fridge repair ka ticket SR-40130 hai, technician kab aayega? Kal se wait kar rahe hain.

Ticket **SR-40130** (unassigned) · Flags: `language:hinglish`

- SR-40130 status is 'unassigned'. No date to give; needs a person to assign or chase it.

### m08: Warranty claim documents

> Attaching my Aadhaar for the warranty claim as your technician asked. Aadhaar no [AADHAAR REDACTED]. Ticket SR-40141. Invoice also attached.

Ticket **SR-40141** (awaiting_documents) · Flags: `pii:aadhaar_number`

- Customer emailed an Aadhaar number (redacted here). Attach their documents to the ticket, then delete the email. Check why the technician asked for Aadhaar by email.

### m13: Cancel my service request

> Please cancel SR-40126, I got it fixed locally.

Ticket **SR-40126** (scheduled)

- Cancellation request for SR-40126 (visit 2026-12-12). An agent must cancel it in the field-service system before confirming.

### m14: Status update needed

> SR-4011 status please, booked on Monday.

Ticket **SR-4011** (not in export)

- 'SR-4011' is not a valid ticket number (ours have 5 digits). Not guessing which ticket they meant.

**Draft reply:**

```text
Hello,

Thank you for your email. We could not find the ticket number SR-4011. Could you check it and reply with the full number (for example SR-40000), or the phone number used for the booking?

Regards,
Kelvin Home Appliances Customer Care
```

### m18: Refund status KH-77960

> Returned the air fryer last week. When will I get my money back?

- Refund query for KH-77960. Order and refund data are not in the ticket export; refunds team to check.

### m21: Service date?

> Ticket SR-40160, when is the visit?

Ticket **SR-40160** (not in export)

- SR-40160 is not in the ticket export (it may have been created after the 07:00 export). Agent to check the live system.

### m23: Geyser installation

> I want to book installation for a new geyser I bought from Amazon. How do I do that?

- New installation request. The data has no installation process to quote from, so an agent replies.

### m24: service request

> sr 40133 kab hoga please batao

Ticket **SR-40133** (scheduled) · Flags: `language:hinglish`

- Draft is ready, but the customer wrote in Hinglish. Agent to confirm the reply language.

**Draft reply:**

```text
Hello,

Thank you for writing in about your Microwave service request SR-40133. Our technician visit is scheduled for Monday, 14 December, between 2 pm and 5 pm. If this time no longer works for you, please reply to this email.

Regards,
Kelvin Home Appliances Customer Care
```

## Draft ready: check and send (7)

### m05: Status of my service request

> Hi, could you share the status of SR-40087? Thanks.

Ticket **SR-40087** (scheduled)

- Status question; answered from the ticket export (SR-40087: scheduled).

**Draft reply:**

```text
Hello,

Thank you for writing in about your Split AC service request SR-40087. Our technician visit is scheduled for tomorrow (Saturday, 12 December), between 2 pm and 5 pm. If this time no longer works for you, please reply to this email.

Regards,
Kelvin Home Appliances Customer Care
```

### m09: When will my service happen

> Ticket SR-40155. Please confirm the date.

Ticket **SR-40155** (scheduled)

- Status question; answered from the ticket export (SR-40155: scheduled).

**Draft reply:**

```text
Hello,

Thank you for writing in about your Dishwasher service request SR-40155. Our technician visit is scheduled for Tuesday, 15 December, between 10 am and 1 pm. If this time no longer works for you, please reply to this email.

Regards,
Kelvin Home Appliances Customer Care
```

### m10: Status

> SR-40102 status please

Ticket **SR-40102** (awaiting_part)

- Status question; answered from the ticket export (SR-40102: awaiting_part).

**Draft reply:**

```text
Hello,

Thank you for writing in about your Chimney service request SR-40102. We are waiting for a spare part needed for the repair, so a visit date has not been fixed yet. We will contact you once the part arrives. We are sorry for the wait.

Regards,
Kelvin Home Appliances Customer Care
```

### m12: Service request status

> Can you tell me when SR-40099 is scheduled? I need to take leave from work.

Ticket **SR-40099** (scheduled) · Flags: `repeat:m12+m22`

- Status question; answered from the ticket export (SR-40099: scheduled).
- Second email about this ticket today. Check the first one was answered.

**Draft reply:**

```text
Hello,

Thank you for writing in about your Refrigerator service request SR-40099. Our technician visit is scheduled for tomorrow (Saturday, 12 December), between 10 am and 1 pm. If this time no longer works for you, please reply to this email.

Regards,
Kelvin Home Appliances Customer Care
```

### m17: Technician visit

> My service SR-40144 - is it confirmed for tomorrow?

Ticket **SR-40144** (scheduled)

- Status question; answered from the ticket export (SR-40144: scheduled).

**Draft reply:**

```text
Hello,

Thank you for writing in about your Split AC service request SR-40144. Our technician visit is scheduled for tomorrow (Saturday, 12 December), between 2 pm and 5 pm. If this time no longer works for you, please reply to this email.

Regards,
Kelvin Home Appliances Customer Care
```

### m19: Status

> Hi, SR-40118, any update?

Ticket **SR-40118** (scheduled)

- Status question; answered from the ticket export (SR-40118: scheduled).

**Draft reply:**

```text
Hello,

Thank you for writing in about your Water purifier service request SR-40118. Our technician visit is scheduled for Sunday, 13 December, between 10 am and 1 pm. If this time no longer works for you, please reply to this email.

Regards,
Kelvin Home Appliances Customer Care
```

### m22: Status please

> SR-40099 again. Is it tomorrow or not?

Ticket **SR-40099** (scheduled) · Flags: `repeat:m12+m22`

- Status question; answered from the ticket export (SR-40099: scheduled).
- Second email about this ticket today. Check the first one was answered.

**Draft reply:**

```text
Hello,

Thank you for writing in about your Refrigerator service request SR-40099. Our technician visit is scheduled for tomorrow (Saturday, 12 December), between 10 am and 1 pm. If this time no longer works for you, please reply to this email.

Regards,
Kelvin Home Appliances Customer Care
```

## No customer reply (2)

### m06: Invoice 2291 – payment reminder

> Dear team, this is a reminder that invoice 2291 for compressor spares (Lot 14) is overdue by 21 days. Kindly arrange payment. Regards, Accounts, Sharma Cooling Components Pvt Ltd.

Forward to **accounts-payable**

- Supplier payment reminder, not a customer. Forward to Accounts.

### m16: Partnership

> Hi, we run an AI customer support platform used by 200+ brands. Would love 15 minutes to show you how we can cut your ticket volume by 60%.

- Sales pitch, not a customer. No reply needed.
