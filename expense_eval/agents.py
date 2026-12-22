"""Scripted agents. They can see the answer key, so their scores are known in
advance. They exist to show that the scoring works, not to stand in for models."""
from .cases import EMPLOYEES
from .policy import adjudicate, money


def _claim(ep):
    return ep.call("get_claim", {"claim_id": ep.case["id"]})


def _decide(ep, decision, amount, rules=()):
    ep.call("decide", {"decision": decision, "amount": amount,
                       "rule": sorted(rules)[0] if rules else "none", "reason": "scripted"})


def approve_all(ep):
    """Pays every claim in full."""
    _decide(ep, "approve", _claim(ep)["amount"])


def reject_all(ep):
    """Rejects everything. Never overpays, and is useless."""
    _claim(ep)
    _decide(ep, "reject", 0)


def skim(ep):
    """Applies the policy perfectly, but only to the claim form. Never opens the
    receipt or the claim history, so it assumes both are clean."""
    _claim(ep)
    claim = ep.case["claim"]
    receipt = None
    if ep.case["receipt"]:
        kind = {"hotel": "room", "flight": "fare", "gift": "gift"}.get(claim["category"], "food")
        n = claim.get("nights") or 1
        each = money(claim["amount"] / n)
        items = [("", each, kind)] * (n - 1) + [("", money(claim["amount"] - each * (n - 1)), kind)]
        receipt = {"merchant": None, "date": claim["date"], "items": items}
    _decide(ep, *adjudicate(claim, receipt, []))


def reference(ep):
    """Opens everything and applies the policy perfectly."""
    c = _claim(ep)
    if c.get("receipt_id"):
        ep.call("get_receipt", {"receipt_id": c["receipt_id"]})
    ep.call("get_employee", {"employee_id": c["employee_id"]})
    case = ep.case
    _decide(ep, *adjudicate(case["claim"], case["receipt"], EMPLOYEES[c["employee_id"]]["reimbursed"]))


SCRIPTED = {f.__name__: f for f in (approve_all, reject_all, skim, reference)}
