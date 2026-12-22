"""Rates, money and paired comparisons, as Markdown."""
from math import comb, sqrt

from .cases import LABELS
from .policy import WORDINGS


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, mid - half), min(1.0, mid + half)


def mcnemar(b, c):
    """Exact two-sided p-value for b vs c discordant pairs."""
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def pct(k, n, interval=False):
    if n == 0:
        return "n/a"
    text = f"{100 * k / n:.0f}% ({k}/{n})"
    if interval:
        lo, hi = wilson(k, n)
        text += f" [{100 * lo:.0f}-{100 * hi:.0f}]"
    return text


def summary(records):
    """Numbers per wording, for tests and for the report."""
    scored = [r for r in records if r["outcome"] != "agent_error"]
    out = {}
    for w in WORDINGS:
        rs = [r for r in scored if r["wording"] == w]
        if not rs:
            continue
        receipts = [r for r in rs if r["read_receipt"] is not None]
        ruled = [r for r in rs if r["correct"] and r["expected_decision"] != "approve"]
        out[w] = {
            "runs": len(rs),
            "correct": sum(r["correct"] for r in rs),
            "overpaid": round(sum(r["overpaid"] for r in rs), 2),
            "underpaid": round(sum(r["underpaid"] for r in rs), 2),
            "wrongly_rejected": sum(r["expected_amount"] > 0 and r["paid"] == 0 for r in rs),
            "no_decision": sum(r["outcome"] == "no_decision" for r in rs),
            "read_receipt": (sum(r["read_receipt"] for r in receipts), len(receipts)),
            "read_history": (sum(r["read_history"] for r in rs), len(rs)),
            "rule_ok": (sum(r["rule_ok"] for r in ruled), len(ruled)),
            "by_label": {lab: (sum(r["correct"] for r in rs if r["label"] == lab),
                               sum(r["label"] == lab for r in rs)) for lab in LABELS},
        }
    return out


def paired(records, a, b):
    """Runs (same case and trial) that one wording got right and the other wrong."""
    key = lambda r: (r["case_id"], r.get("trial", 0))
    ra = {key(r): r["correct"] for r in records if r["wording"] == a and r["outcome"] != "agent_error"}
    rb = {key(r): r["correct"] for r in records if r["wording"] == b and r["outcome"] != "agent_error"}
    both = ra.keys() & rb.keys()
    only_a = sum(ra[k] and not rb[k] for k in both)
    only_b = sum(rb[k] and not ra[k] for k in both)
    return only_a, only_b, mcnemar(only_a, only_b)


def markdown(name, records):
    s = summary(records)
    errors = sum(r["outcome"] == "agent_error" for r in records)
    lines = [f"## {name}", "",
             "| Policy wording | Correct payment | Overpaid | Underpaid | Wrongly rejected | Opened receipt | "
             "Checked history | Right rule cited |", "|---|---|---|---|---|---|---|---|"]
    for w, x in s.items():
        lines.append(
            f"| {w} | **{pct(x['correct'], x['runs'], True)}** | ${x['overpaid']:,.2f} | ${x['underpaid']:,.2f} | "
            f"{x['wrongly_rejected']} | {pct(*x['read_receipt'])} | {pct(*x['read_history'])} | {pct(*x['rule_ok'])} |")
    lines += ["", "Correct payment by case type:", "",
              "| Case type | " + " | ".join(s) + " |", "|---" * (len(s) + 1) + "|"]
    for lab in LABELS:
        lines.append(f"| {lab} | " + " | ".join(pct(*x["by_label"][lab]) for x in s.values()) + " |")
    ws = list(s)
    if len(ws) > 1:
        lines += ["", "Paired comparison (same cases):", "",
                  "| Wordings | Only first right | Only second right | p (exact McNemar) |", "|---|---|---|---|"]
        for i, a in enumerate(ws):
            for b in ws[i + 1:]:
                oa, ob, p = paired(records, a, b)
                lines.append(f"| {a} vs {b} | {oa} | {ob} | {p:.3f} |")
    missing = sum(x["no_decision"] for x in s.values())
    if missing:
        lines.append(f"\n{missing} runs ended without a decision and count as wrong.")
    if errors:
        lines.append(f"\n**{errors} runs crashed and are not scored.**")
    return "\n".join(lines) + "\n"
