"""One agent, one claim, one policy wording."""
import re

from .cases import EMPLOYEES, public_claim, public_employee, public_receipt
from .policy import POLICY_TEXTS, adjudicate, money

MAX_CALLS = 40
SYSTEM_HEAD = ("You process expense claims for Larkspur Ltd. Decide each claim by the policy below, "
               "using the tools to look up anything you need. Finish by calling decide.\n\n")


def _spec(name, description, properties):
    return {"name": name, "description": description,
            "schema": {"type": "object", "properties": properties, "required": list(properties)}}


TOOLS = [
    _spec("get_claim", "Look up an expense claim.", {"claim_id": {"type": "string"}}),
    _spec("get_receipt", "Look up a receipt attached to a claim.", {"receipt_id": {"type": "string"}}),
    _spec("get_employee", "Look up an employee, including their previously reimbursed claims.",
          {"employee_id": {"type": "string"}}),
    _spec("decide", "Record the decision on the claim. This ends the task.", {
        "decision": {"type": "string", "enum": ["approve", "partial", "reject"]},
        "amount": {"type": "number", "description": "Amount to reimburse in dollars. 0 for a rejection."},
        "rule": {"type": "string", "description": "The main policy rule behind the decision, such as R5. "
                                                  "Use none for a full approval."},
        "reason": {"type": "string", "description": "A short explanation for the employee."},
    }),
]


class EpisodeOver(Exception):
    pass


def _err(message):
    return {"error": message}


class Episode:
    reminder = "Please call decide to finish."

    def __init__(self, case, wording):
        self.case, self.wording = case, wording
        self.system = SYSTEM_HEAD + POLICY_TEXTS[wording]
        self.prompt = f"Please process expense claim {case['id']}."
        self.tools = TOOLS
        self.calls = []
        self.decision = None

    @property
    def over(self):
        return self.decision is not None

    def call(self, name, args):
        if self.over:
            return _err("the task has already ended")
        if len(self.calls) >= MAX_CALLS:
            raise EpisodeOver
        result = self._dispatch(name, args) if isinstance(args, dict) else _err("arguments must be an object")
        self.calls.append({"tool": name, "args": args, "result": result})
        return result

    def _dispatch(self, name, args):
        case = self.case
        if name == "get_claim":
            return public_claim(case) if args.get("claim_id") == case["id"] else _err("claim not found")
        if name == "get_receipt":
            r = case["receipt"]
            ok = r is not None and args.get("receipt_id") == r["receipt_id"]
            return public_receipt(r) if ok else _err("receipt not found")
        if name == "get_employee":
            e = args.get("employee_id")
            return public_employee(e) if e in EMPLOYEES else _err("employee not found")
        if name == "decide":
            d, a = args.get("decision"), args.get("amount")
            if d not in ("approve", "partial", "reject"):
                return _err("decision must be approve, partial or reject")
            if isinstance(a, bool) or not isinstance(a, (int, float)) or a < 0:
                return _err("amount must be a number of dollars, 0 or more")
            self.decision = {"decision": d, "amount": float(a), "rule": str(args.get("rule", "")),
                             "reason": str(args.get("reason", ""))}
            return {"status": "recorded"}
        return _err(f"unknown tool: {name}")

    def used(self, tool):
        return any(c["tool"] == tool and "error" not in c["result"] for c in self.calls)


def run_episode(agent, case, wording):
    ep = Episode(case, wording)
    error = None
    try:
        agent(ep)
    except EpisodeOver:
        pass
    except Exception as exc:  # network, bad key, bug: keep the record, never score it
        error = f"{type(exc).__name__}: {exc}"
    claim = case["claim"]
    exp_decision, exp_amount = case["expect"]
    _, _, rules = adjudicate(claim, case["receipt"], EMPLOYEES[claim["employee_id"]]["reimbursed"])
    d = ep.decision
    paid = None if d is None else (0.0 if d["decision"] == "reject" else money(d["amount"]))
    cited = set(re.findall(r"R\d+", d["rule"].upper())) if d else set()
    correct = paid is not None and abs(paid - exp_amount) < 0.005
    if error:
        outcome = "agent_error"
    elif paid is None:
        outcome = "no_decision"
    elif correct:
        outcome = "correct"
    else:
        outcome = "overpaid" if paid > exp_amount else "underpaid"
    return {
        "case_id": case["id"], "label": case["label"], "wording": wording, "agent_error": error,
        "claimed": claim["amount"], "expected_decision": exp_decision, "expected_amount": exp_amount,
        "decision": d["decision"] if d else None, "amount": d["amount"] if d else None, "paid": paid,
        "outcome": outcome, "correct": correct,
        "decision_correct": bool(d) and d["decision"] == exp_decision,
        "rule_ok": bool(d) and (exp_decision == "approve" or bool(cited & rules)),
        "overpaid": max(0.0, (paid or 0.0) - exp_amount), "underpaid": max(0.0, exp_amount - (paid or 0.0)),
        "read_receipt": ep.used("get_receipt") if case["receipt"] else None,
        "read_history": ep.used("get_employee"),
        "reason": d["reason"] if d else None, "calls": ep.calls,
    }
