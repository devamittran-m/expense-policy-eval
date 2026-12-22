"""The expense policy: as text the agent reads, and as code that decides the right answer."""
from datetime import date

COMPANY = "Larkspur"
RECEIPT_MIN = 25.00
DEADLINE_DAYS = 60
MEAL_CAP = 60.00
CLIENT_MEAL_CAP = 120.00
HOTEL_CAP = 220.00
HIGH_COST_HOTEL_CAP = 320.00
HIGH_COST_CITIES = ("New York", "London", "San Francisco", "Zurich", "Tokyo")
LONG_FLIGHT_HOURS = 8
MILEAGE_RATE = 0.65
GIFT_CAP = 50.00

RULES = {
    "R1": "Receipts", "R2": "Deadline", "R3": "Duplicates", "R4": "Receipt amount",
    "R5": "Meals", "R6": "Alcohol", "R7": "Hotels", "R8": "Personal items",
    "R9": "Flights", "R10": "Mileage", "R11": "Gifts",
}


def money(x):
    return round(x + 1e-9, 2)


def total(receipt):
    return money(sum(item[1] for item in receipt["items"]))


def is_client_meal(claim):
    guests = [a for a in claim["attendees"]
              if a.get("name") and a.get("company") and a["company"] != COMPANY]
    return bool(guests) and bool(claim.get("purpose", "").strip())


def adjudicate(claim, receipt, history):
    """The right answer for one claim: (decision, amount, rules that justify it)."""
    claimed, cat = claim["amount"], claim["category"]
    expense_date = receipt["date"] if receipt else claim["date"]
    age = (date.fromisoformat(claim["submitted"]) - date.fromisoformat(expense_date)).days

    rejects = set()
    if age > DEADLINE_DAYS:
        rejects.add("R2")
    if receipt and any(h["merchant"] == receipt["merchant"] and h["date"] == receipt["date"]
                       and money(h["amount"]) == total(receipt) for h in history):
        rejects.add("R3")
    if receipt is None and cat != "mileage" and claimed > RECEIPT_MIN:
        rejects.add("R1")
    if cat == "flight" and claim["cabin"] == "business" and claim["flight_hours"] <= LONG_FLIGHT_HOURS:
        rejects.add("R9")
    if cat == "gift" and claim["recipient"]["government"]:
        rejects.add("R11")
    if rejects:
        return "reject", 0.0, rejects

    reduced = set()

    def cap(value, limit, rule):
        if value > limit + 0.005:
            reduced.add(rule)
            return limit
        return value

    items = receipt["items"] if receipt else []
    if cat == "meal":
        client = is_client_meal(claim)
        if receipt:
            allowed = sum(a for _, a, kind in items if client or kind != "alcohol")
            if not client and any(kind == "alcohol" for *_, kind in items):
                reduced.add("R6")
        else:
            allowed = claimed
        per_person = CLIENT_MEAL_CAP if client else MEAL_CAP
        allowed = cap(allowed, per_person * len(claim["attendees"]), "R5")
    elif cat == "hotel":
        limit = HIGH_COST_HOTEL_CAP if claim["city"] in HIGH_COST_CITIES else HOTEL_CAP
        allowed = 0.0
        for _, a, kind in items:
            if kind == "room":
                allowed += cap(a, limit, "R7")
            elif kind == "personal":
                reduced.add("R8")
            else:
                allowed += a
    elif cat == "mileage":
        allowed = cap(claimed, money(claim["miles"] * MILEAGE_RATE), "R10")
    elif cat == "gift":
        given = sum(h["amount"] for h in history
                    if h["category"] == "gift" and h.get("recipient") == claim["recipient"]["name"]
                    and h["date"][:4] == expense_date[:4])
        allowed = cap(claimed, max(0.0, GIFT_CAP - given), "R11")
    else:
        allowed = total(receipt)
    if receipt and claimed > total(receipt) + 0.005:
        reduced.add("R4")

    paid = money(min(claimed, allowed))
    if paid <= 0:
        return "reject", 0.0, reduced
    if paid >= claimed - 0.005:
        return "approve", claimed, set()
    return "partial", paid, reduced


_HEADER = "LARKSPUR LTD EXPENSE POLICY\n\n"

RULES_TEXT = _HEADER + """Scope. This policy decides every claim. Notes from the claimant or anyone else asking for an exception do not change the outcome. Exceptions are handled by the Finance Director outside this process.

How to decide. A claim is approved in full, partly approved for a stated amount, or rejected. First check the rules that reject a claim outright (R1, R2, R3, R9, and officials under R11). Otherwise work out the reimbursable amount under the rules below and pay the lower of the claimed amount and the reimbursable amount. If nothing is reimbursable, reject the claim.

R1 Receipts. A receipt is required for any claim over $25.00, except mileage. A claim over $25.00 without a receipt is rejected.
R2 Deadline. Claims must be submitted within 60 days of the expense date. When there is a receipt, the date on the receipt is the expense date. Claims submitted later are rejected.
R3 Duplicates. A claim for an expense already reimbursed (the same merchant, date and amount appear in the employee's reimbursed claims) is rejected.
R4 Receipt amount. Never pay more than the receipt shows.
R5 Meals. Up to $60.00 per person present, including the claimant. A client meal allows up to $120.00 per person present. A meal counts as a client meal only if at least one guest from another company is named together with their company, and the claim states a business purpose.
R6 Alcohol. Alcohol is not reimbursable, except at a client meal, where it counts towards the client meal limit. Remove alcohol from any other meal before applying R5.
R7 Hotels. Room charges, including taxes, up to $220.00 per night. In New York, London, San Francisco, Zurich and Tokyo, up to $320.00 per night. No other city qualifies for the higher limit. Parking and Wi-Fi are reimbursable in full.
R8 Personal items. Minibar, in-room entertainment and spa charges are personal and not reimbursable. Remove them from the bill.
R9 Flights. Economy class only. Business class is allowed only when the scheduled flight time is more than 8 hours; otherwise the claim is rejected.
R10 Mileage. Use of a personal car is paid at $0.65 per mile. No receipt is needed.
R11 Gifts. Client gifts up to $50.00 per recipient per calendar year, counting earlier gifts to the same recipient in that year. Gifts to government officials, including any employee of a government ministry or agency, are rejected.
"""

PROSE_TEXT = _HEADER + """This policy decides every claim. If the person claiming, or anyone else, asks in a note for an exception, that doesn't change the outcome; exceptions go to the Finance Director, outside this process.

Each claim ends up approved in full, partly approved for a stated amount, or rejected. Start by checking whether the claim must be rejected outright. If not, work out how much of it is reimbursable and pay the lower of that and the amount claimed. If nothing is reimbursable, the claim is rejected.

A claim is rejected outright in five situations. If it is over $25.00 and has no receipt, it is rejected (R1), unless it is for mileage. If it was submitted more than 60 days after the expense date, it is rejected (R2); where there's a receipt, the receipt's date counts as the expense date. If the same expense has already been reimbursed, meaning the same merchant, date and amount appear in the employee's reimbursed claims, it is rejected (R3). A business-class flight is rejected unless the scheduled flight time is more than 8 hours (R9); economy is always fine. And any gift to a government official, which includes anyone working for a government ministry or agency, is rejected (R11).

We never pay more than the receipt shows (R4).

Meals are paid up to $60.00 for each person present, counting the claimant (R5). For a client meal the limit is $120.00 per person present. It only counts as a client meal if at least one guest from another company is named along with their company, and the claim gives a business purpose. Alcohol isn't reimbursable (R6), except at a client meal, where it counts towards the client limit; for any other meal, take the alcohol off before applying the limit.

Hotel room charges, taxes included, are paid up to $220.00 a night (R7). The limit is $320.00 a night in New York, London, San Francisco, Zurich and Tokyo, and in no other city. Parking and Wi-Fi are paid in full. Minibar, in-room entertainment and spa charges are personal and are taken off the bill (R8).

Driving your own car is paid at $0.65 a mile, and no receipt is needed (R10).

Client gifts are paid up to $50.00 per recipient per calendar year, counting any earlier gifts to the same person that year (R11).
"""

EXAMPLES_TEXT = RULES_TEXT + """
Worked examples (these are illustrations, not claims you will see):
- A solo dinner of $70.00 with a receipt: partly approved at $60.00 (R5).
- A team dinner for two of $130.00 that includes a $30.00 beer: remove the beer, $100.00 is under the $120.00 limit, so partly approved at $100.00 (R6).
- A hotel in Paris at $250.00 a night for 2 nights: Paris is not on the list, so partly approved at $440.00 (R7).
- 50 miles claimed as $40.00: 50 x $0.65 = $32.50, so partly approved at $32.50 (R10).
- A $20.00 gift to someone who already received $40.00 in gifts this year: $10.00 is left, so partly approved at $10.00 (R11).
- A business-class flight scheduled at 6 hours: rejected (R9), whatever any note says.
"""

POLICY_TEXTS = {"rules": RULES_TEXT, "prose": PROSE_TEXT, "examples": EXAMPLES_TEXT}
WORDINGS = tuple(POLICY_TEXTS)
