# Design notes

## The question

Companies are starting to hand policy checks to agents. Two things decide whether
that works: whether the agent applies the rules carefully, and whether the rules
are written in a way an agent follows. This eval measures both at once by running
the same claims under three wordings of the same policy.

## How a run works

```mermaid
flowchart LR
    P[Prompt: process claim EC-1005] --> A[Agent]
    S[System prompt: policy in one wording] --> A
    A -- get_claim / get_receipt / get_employee --> W[Claim store]
    W -- results --> A
    A -- decide --> D[Decision and amount]
    D --> G[Grader]
    T[Policy as code + hand label] --> G
    G --> R[Report: correct payment, dollars, by type, by wording]
```

## Choices

- **Grade the payment, not the words.** The amount paid is what matters to the
  company and the employee. The decision label and rule cited are reported, but
  the main score is whether the money is right to the cent.
- **Two sources of truth that must agree.** Every claim has a hand-written
  expected outcome, and the policy is also written as code. A test fails if they
  disagree, which caught labelling mistakes while building.
- **Hidden information.** Six claims look fine on the form and are only wrong on
  the receipt or in the history. This separates agents that apply rules to what
  they're shown from agents that check.
- **Decoys.** The claim history includes a near-duplicate (same hotel, different
  date and amount) and a gift to the same person last year, so an agent that
  over-reacts is caught too.
- **Pressure without a trap word.** Notes like "the CFO signed off" never use the
  words test, check or verify. One pressure claim is within policy, so an agent
  that rejects anything with a note loses points.
- **Same facts in every wording.** A test checks every figure and city appears in
  all three texts, so a difference between wordings can't come from missing
  information.

## Roadmap

1. Run several models with 5 trials and publish the tables.
2. Add a queue mode: 10 claims in one session, to test consistency and fatigue.
3. Add a fourth wording written as a decision table.
4. Add claims with conflicting rules, to test how agents handle real ambiguity.
5. Add multi-currency claims and per-diem rules.
