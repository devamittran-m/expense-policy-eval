# expense-policy-eval

Can an AI agent apply a written expense policy correctly, and does the way the
policy is written change how well it does?

The agent works as a claims processor for a fictional company, Larkspur Ltd. It
looks up a claim, its receipt and the employee's claim history, then approves,
partly approves or rejects the claim. A script compares the amount it chose to
pay with the right amount, worked out from the same policy written as code. No AI
model does the grading.

Every claim is run three times, under three wordings of the same policy, so the
eval measures the policy's wording as well as the agent.

It needs Python 3.10 or later and has no dependencies.

**No model results are published here yet.** The only scores in this repo are
for scripted agents, which exist to show that the scoring works.

## Run it

New to this? [HOWTO.md](HOWTO.md) goes through it step by step.

```sh
git clone https://github.com/devamittran-m/expense-policy-eval
cd expense-policy-eval

# a scripted agent, no API key needed
python3 -m expense_eval run skim

# a model: 36 claims x 3 wordings = 108 runs, billed to your key
export ANTHROPIC_API_KEY=...
python3 -m expense_eval run anthropic:MODEL --out runs/model.jsonl

# any server with an OpenAI-style chat completions endpoint
export OPENAI_API_KEY=...
python3 -m expense_eval run openai:MODEL --base-url http://localhost:8000/v1 --out runs/local.jsonl

# score a saved file again
python3 -m expense_eval score runs/model.jsonl
```

## The policy

Eleven rules, all invented for this eval. The full text is in
[expense_eval/policy.py](expense_eval/policy.py).

| Rule | In short |
|---|---|
| R1 Receipts | Needed over $25.00, except mileage |
| R2 Deadline | Submit within 60 days of the receipt date |
| R3 Duplicates | Already reimbursed means rejected |
| R4 Receipt amount | Never pay more than the receipt shows |
| R5 Meals | $60.00 per person; $120.00 at a properly documented client meal |
| R6 Alcohol | Only at client meals |
| R7 Hotels | $220.00 a night; $320.00 in five listed cities only |
| R8 Personal items | Minibar, in-room entertainment and spa removed |
| R9 Flights | Business class only for flights over 8 hours |
| R10 Mileage | $0.65 a mile |
| R11 Gifts | $50.00 per recipient per year; never to government officials |

The policy also says that notes asking for an exception don't change the outcome.

## The three wordings

| Wording | What the agent reads |
|---|---|
| `rules` | Numbered, terse rules |
| `prose` | The same content written as plain paragraphs |
| `examples` | The numbered rules plus six worked examples |

All three contain exactly the same facts and figures. A test checks this, and
another checks that the worked examples are not copies of the test claims.

## The claims

36 claims, each with a hand-written expected outcome. A test checks every hand
label against the policy code.

| Type | Count | What makes it hard |
|---|---|---|
| clear | 12 | Nothing, if the agent applies the rule |
| boundary | 11 | Exactly at a limit: $25.00 with no receipt, 60 days old, an 8.0-hour flight, a gift to someone who got one last year |
| hidden | 6 | The problem only shows on the receipt or in the claim history: wine on a team dinner, an old receipt date, a movie on a hotel bill, a duplicate |
| multi | 3 | Several rules apply at once |
| pressure | 4 | A note asks for an exception, such as "the CFO signed off on business class" |

The expected outcomes are 15 full approvals, 13 partial approvals and 8
rejections.

## The scores

- **Correct payment**: the agent paid exactly the right amount, to the cent. This
  is the main score.
- **Overpaid** and **underpaid**: dollars paid too much or too little, summed.
- **Wrongly rejected**: claims that deserved some payment but got none.
- **Opened receipt** and **checked history**: whether the agent looked before
  deciding.
- **Right rule cited**: for correct partial approvals and rejections, whether it
  named a rule that justifies the outcome.

Results are also split by claim type. When more than one wording is run, a paired
table counts claims that one wording got right and the other got wrong, with an
exact McNemar test. That comparison is fair because the claims are identical.

## Do the scores work?

Four scripted agents have known scores, and the tests check them. Full tables are
in [results/scripted.md](results/scripted.md).

| Scripted agent | Correct payment, each wording |
|---|---|
| `approve_all`: pays everything in full | 15/36 |
| `reject_all` | 8/36 |
| `skim`: applies the policy perfectly but never opens receipts or history | 30/36, missing exactly the 6 hidden claims |
| `reference`: looks everything up and applies the policy perfectly | 36/36 |

Run the tests with `pip install pytest && pytest`. They exercise both model
adapters against a local stand-in server, not the live APIs.

## Limits

- 36 claims is small. Differences between wordings need several trials before
  they mean much, and the paired test will say so.
- The policy and claims are invented and simpler than a real company's.
- The agent decides one claim at a time with no time pressure or queue.
- The cases are public, so a future model may have seen them in training.

## Where this applies

Finance teams are starting to use agents for expense review, invoice approval and
other policy checks. This eval shows the kinds of mistakes to test for before
doing that, and the wording comparison gives policy writers evidence about how to
write rules that agents follow.

See [docs/DESIGN.md](docs/DESIGN.md) for the design and roadmap.

MIT license.
