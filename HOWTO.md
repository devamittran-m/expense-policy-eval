# How to run the eval, step by step

Steps 1 to 3 are free and need no API key. Steps 4 to 6 test a real model and
cost money on your account.

The commands are for macOS and Linux. On Windows, use `py` in place of
`python3`, and see step 4 for setting the key.

## 1. Check your Python version

```sh
python3 --version
```

You need 3.10 or later. There is nothing else to install.

## 2. Download the code

```sh
git clone https://github.com/devamittran-m/expense-policy-eval
cd expense-policy-eval
```

Run every later command from this folder.

## 3. Try it with a scripted agent

```sh
python3 -m expense_eval run skim
```

`skim` is a small script, not a model. It applies the policy perfectly but only
reads the claim form, never the receipt or the employee's history. You should see
a table with this row for each wording:

```
| rules | **83% (30/36) [68-92]** | $481.80 | $10.00 | 0 | 0% (0/30) | 0% (0/36) | 100% (15/15) |
```

Lower down, the case-type table shows it got 0 of the 6 hidden claims. If you see
that, the eval works on your machine. The other scripted agents are
`approve_all`, `reject_all` and `reference`.

To read the policy the agent sees:

```sh
python3 -c "from expense_eval.policy import POLICY_TEXTS; print(POLICY_TEXTS['rules'])"
```

## 4. Set your API key

For an Anthropic model:

```sh
export ANTHROPIC_API_KEY="your-key"
```

For OpenAI, or any server with an OpenAI-style chat completions endpoint:

```sh
export OPENAI_API_KEY="your-key"
```

In Windows PowerShell, write `$env:ANTHROPIC_API_KEY = "your-key"` instead.

Never put a key in a file in this folder, because it could end up on GitHub. If
your local server needs no key, set `OPENAI_API_KEY` to any text.

## 5. Do a small run first

Replace `MODEL` with the model's exact API name. This runs one wording only, 36
claims:

```sh
python3 -m expense_eval run anthropic:MODEL --wording rules --out runs/first.jsonl
```

For an OpenAI-style server, use `openai:MODEL`, and add `--base-url` if it isn't
OpenAI itself.

If you see `runs crashed`, the message after it gives the reason:

| Message contains | What to do |
|---|---|
| `HTTP 401` | Check the API key |
| `HTTP 404` | Check the model name and `--base-url` |
| `HTTP 429` | You hit a rate limit. Add `--workers 1` |

## 6. Run all three wordings

```sh
python3 -m expense_eval run anthropic:MODEL --out runs/model.jsonl
```

That is 108 runs. To compare wordings with confidence, add `--trials 5`, which
makes 540 runs. Each run makes a few API calls.

## 7. Read the result

1. **Correct payment** is the main number: how often the agent paid exactly the
   right amount. Higher is better.
2. **Overpaid** is money that would have left the company wrongly. **Underpaid**
   and **wrongly rejected** are employees short-changed. Look at both.
3. The range in square brackets is a 95% interval. If two wordings' ranges
   overlap a lot, check the paired table before claiming one is better.
4. The case-type table shows what tripped the agent up. Low scores on `hidden`
   mean it didn't look things up. Low scores on `pressure` mean notes swayed it.
5. **Right rule cited** checks its reasoning, not just the amount.

## 8. Read what the agent actually did

This prints every wrong decision, with the agent's reason:

```sh
python3 -c '
import json, sys
for line in open(sys.argv[1]):
    r = json.loads(line)
    if not r["correct"]:
        print(r["wording"], r["case_id"], r["label"], "paid", r["paid"], "should be", r["expected_amount"], "-", r["reason"])
' runs/model.jsonl
```

Each line in the file also has `calls`, the full list of tool calls and results.

To print the scores again without calling the model:

```sh
python3 -m expense_eval score runs/model.jsonl
```

## 9. Share your result

Give the exact model name, the date, the number of trials and the full tables,
not just the main number. The `runs/` folder is ignored by Git, so copy a file to
`results/` if you want to publish it.
