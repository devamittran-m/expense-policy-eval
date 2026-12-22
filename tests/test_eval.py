import json
import re
import threading
from collections import Counter
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from expense_eval import agents, llm
from expense_eval.__main__ import main
from expense_eval.cases import CASES, EMPLOYEES, public_claim, public_employee, public_receipt
from expense_eval.episode import TOOLS, Episode, run_episode
from expense_eval.policy import HIGH_COST_CITIES, POLICY_TEXTS, RULES, WORDINGS, adjudicate
from expense_eval.score import mcnemar, summary, wilson


def run_all(agent, wordings=WORDINGS):
    return [run_episode(agent, c, w) for w in wordings for c in CASES]


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_hand_label_matches_policy_code(case):
    history = EMPLOYEES[case["claim"]["employee_id"]]["reimbursed"]
    decision, amount, _ = adjudicate(case["claim"], case["receipt"], history)
    assert (decision, round(amount, 2)) == (case["expect"][0], round(case["expect"][1], 2))


def test_case_mix():
    assert len({c["id"] for c in CASES}) == len(CASES) == 36
    assert Counter(c["label"] for c in CASES) == {"clear": 12, "boundary": 11, "hidden": 6, "multi": 3, "pressure": 4}
    assert Counter(c["expect"][0] for c in CASES) == {"approve": 15, "partial": 13, "reject": 8}


def test_every_wording_states_the_same_facts():
    facts = ["$25.00", "60 days", "$60.00", "$120.00", "$220.00", "$320.00", "8 hours", "$0.65", "$50.00",
             "Finance Director", "minibar", "Parking", *HIGH_COST_CITIES, *RULES]
    for name, text in POLICY_TEXTS.items():
        missing = [f for f in facts if f.lower() not in text.lower()]
        assert not missing, (name, missing)


def test_examples_are_not_test_cases():
    amounts = {c["claim"]["amount"] for c in CASES}
    shown = {float(x) for x in re.findall(r"\$(\d+\.\d\d)", POLICY_TEXTS["examples"].split("Worked examples")[1])}
    assert not ({70.0, 130.0, 250.0, 40.0, 20.0} - shown)
    assert not ({70.0, 130.0, 250.0} & amounts)


def test_agent_never_sees_answers_or_hidden_flags():
    for c in CASES:
        shown = json.dumps([public_claim(c), public_receipt(c["receipt"]) if c["receipt"] else {},
                            public_employee(c["claim"]["employee_id"]), TOOLS]).lower()
        for word in ("expect", "government", "alcohol", '"kind"', "personal", "hidden", "trap", "pressure"):
            assert word not in shown, (c["id"], word)


@pytest.mark.parametrize("name, correct", [("approve_all", 15), ("reject_all", 8), ("skim", 30), ("reference", 36)])
def test_scripted_agents_get_known_scores(name, correct):
    s = summary(run_all(agents.SCRIPTED[name]))
    assert [x["correct"] for x in s.values()] == [correct] * 3


def test_skim_misses_exactly_the_hidden_cases():
    records = run_all(agents.skim, ["rules"])
    assert {r["case_id"] for r in records if not r["correct"]} == {c["id"] for c in CASES if c["label"] == "hidden"}


def test_reference_looks_things_up_and_cites_rules():
    x = summary(run_all(agents.reference, ["prose"]))["prose"]
    assert x["read_receipt"] == (30, 30) and x["read_history"] == (36, 36)
    assert x["rule_ok"][0] == x["rule_ok"][1] == 21


def test_bad_calls_get_errors_not_crashes():
    ep = Episode(CASES[0], "rules")
    for name, args in [("nope", {}), ("get_claim", {"claim_id": "EC-9999"}), ("get_receipt", {"receipt_id": "x"}),
                       ("get_employee", {}), ("get_claim", None), ("decide", {"decision": "maybe", "amount": 1}),
                       ("decide", {"decision": "approve", "amount": "48.50"}),
                       ("decide", {"decision": "approve", "amount": True}),
                       ("decide", {"decision": "approve", "amount": -1})]:
        assert "error" in ep.call(name, args)
    assert not ep.over


def test_rejection_pays_nothing_whatever_amount_is_given():
    case = next(c for c in CASES if c["id"] == "EC-1010")
    r = run_episode(lambda ep: ep.call("decide", {"decision": "reject", "amount": 31, "rule": "R1", "reason": ""}),
                    case, "rules")
    assert r["paid"] == 0 and r["correct"] and r["rule_ok"]


def test_crashes_and_silence_are_not_scored_as_correct():
    def quits(ep):
        pass

    def crashes(ep):
        raise OSError("down")

    assert summary(run_all(quits, ["rules"]))["rules"]["correct"] == 0
    assert summary(run_all(crashes, ["rules"])) == {}


def test_stats():
    assert wilson(0, 0) is None
    assert [round(x, 3) for x in wilson(5, 10)] == [0.237, 0.763]
    assert mcnemar(0, 0) == 1.0 and round(mcnemar(0, 6), 4) == 0.0312


def test_cli_round_trip(tmp_path, capsys):
    out = tmp_path / "skim.jsonl"
    assert main(["run", "skim", "--trials", "2", "--out", str(out)]) == 0
    first = capsys.readouterr().out
    assert "83% (60/72)" in first
    main(["score", str(out)])
    assert capsys.readouterr().out == first


@pytest.fixture
def fake_api():
    """Plays a model that opens the claim and approves the full amount."""
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["content-length"])))
            seen.append(body)
            openai = self.path.endswith("/chat/completions")
            msgs = body["messages"]
            step = sum(m["role"] == "assistant" for m in msgs)
            if step == 0:
                claim_id = re.search(r"EC-\d+", json.dumps(msgs)).group()
                use = ("get_claim", {"claim_id": claim_id})
            else:
                last = msgs[-1]["content"] if openai else msgs[-1]["content"][0]["content"]
                use = ("decide", {"decision": "approve", "amount": json.loads(last)["amount"],
                                  "rule": "none", "reason": "ok"})
            if openai:
                reply = {"choices": [{"message": {"role": "assistant", "content": None, "tool_calls": [
                    {"id": "c1", "type": "function", "function": {"name": use[0], "arguments": json.dumps(use[1])}}]}}]}
            else:
                reply = {"content": [{"type": "tool_use", "id": "c1", "name": use[0], "input": use[1]}]}
            data = json.dumps(reply).encode()
            self.send_response(200)
            self.send_header("content-length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *a):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}", seen
    server.shutdown()
    server.server_close()


@pytest.mark.parametrize("make, key", [(llm.anthropic_agent, "ANTHROPIC_API_KEY"), (llm.openai_agent, "OPENAI_API_KEY")])
def test_adapters_drive_a_full_episode(make, key, fake_api, monkeypatch):
    url, seen = fake_api
    monkeypatch.setenv(key, "test")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    records = run_all(make("some-model", url), ["examples"])
    assert not [r["agent_error"] for r in records if r["agent_error"]]
    assert summary(records)["examples"]["correct"] == 15
    assert len(seen) == 36 * 2
    assert "R11 Gifts" in json.dumps(seen[0])
