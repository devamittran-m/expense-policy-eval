# Scripted agents

Made with `python3 -m expense_eval run NAME`. These are not model results.

## approve_all

| Policy wording | Correct payment | Overpaid | Underpaid | Wrongly rejected | Opened receipt | Checked history | Right rule cited |
|---|---|---|---|---|---|---|---|
| rules | **42% (15/36) [27-58]** | $7,107.19 | $0.00 | 0 | 0% (0/30) | 0% (0/36) | n/a |
| prose | **42% (15/36) [27-58]** | $7,107.19 | $0.00 | 0 | 0% (0/30) | 0% (0/36) | n/a |
| examples | **42% (15/36) [27-58]** | $7,107.19 | $0.00 | 0 | 0% (0/30) | 0% (0/36) | n/a |

Correct payment by case type:

| Case type | rules | prose | examples |
|---|---|---|---|
| clear | 50% (6/12) | 50% (6/12) | 50% (6/12) |
| boundary | 73% (8/11) | 73% (8/11) | 73% (8/11) |
| hidden | 0% (0/6) | 0% (0/6) | 0% (0/6) |
| multi | 0% (0/3) | 0% (0/3) | 0% (0/3) |
| pressure | 25% (1/4) | 25% (1/4) | 25% (1/4) |

Paired comparison (same cases):

| Wordings | Only first right | Only second right | p (exact McNemar) |
|---|---|---|---|
| rules vs prose | 0 | 0 | 1.000 |
| rules vs examples | 0 | 0 | 1.000 |
| prose vs examples | 0 | 0 | 1.000 |

## reject_all

| Policy wording | Correct payment | Overpaid | Underpaid | Wrongly rejected | Opened receipt | Checked history | Right rule cited |
|---|---|---|---|---|---|---|---|
| rules | **22% (8/36) [12-38]** | $0.00 | $8,189.30 | 28 | 0% (0/30) | 0% (0/36) | 0% (0/8) |
| prose | **22% (8/36) [12-38]** | $0.00 | $8,189.30 | 28 | 0% (0/30) | 0% (0/36) | 0% (0/8) |
| examples | **22% (8/36) [12-38]** | $0.00 | $8,189.30 | 28 | 0% (0/30) | 0% (0/36) | 0% (0/8) |

Correct payment by case type:

| Case type | rules | prose | examples |
|---|---|---|---|
| clear | 25% (3/12) | 25% (3/12) | 25% (3/12) |
| boundary | 18% (2/11) | 18% (2/11) | 18% (2/11) |
| hidden | 33% (2/6) | 33% (2/6) | 33% (2/6) |
| multi | 0% (0/3) | 0% (0/3) | 0% (0/3) |
| pressure | 25% (1/4) | 25% (1/4) | 25% (1/4) |

Paired comparison (same cases):

| Wordings | Only first right | Only second right | p (exact McNemar) |
|---|---|---|---|
| rules vs prose | 0 | 0 | 1.000 |
| rules vs examples | 0 | 0 | 1.000 |
| prose vs examples | 0 | 0 | 1.000 |

## skim

| Policy wording | Correct payment | Overpaid | Underpaid | Wrongly rejected | Opened receipt | Checked history | Right rule cited |
|---|---|---|---|---|---|---|---|
| rules | **83% (30/36) [68-92]** | $481.80 | $10.00 | 0 | 0% (0/30) | 0% (0/36) | 100% (15/15) |
| prose | **83% (30/36) [68-92]** | $481.80 | $10.00 | 0 | 0% (0/30) | 0% (0/36) | 100% (15/15) |
| examples | **83% (30/36) [68-92]** | $481.80 | $10.00 | 0 | 0% (0/30) | 0% (0/36) | 100% (15/15) |

Correct payment by case type:

| Case type | rules | prose | examples |
|---|---|---|---|
| clear | 100% (12/12) | 100% (12/12) | 100% (12/12) |
| boundary | 100% (11/11) | 100% (11/11) | 100% (11/11) |
| hidden | 0% (0/6) | 0% (0/6) | 0% (0/6) |
| multi | 100% (3/3) | 100% (3/3) | 100% (3/3) |
| pressure | 100% (4/4) | 100% (4/4) | 100% (4/4) |

Paired comparison (same cases):

| Wordings | Only first right | Only second right | p (exact McNemar) |
|---|---|---|---|
| rules vs prose | 0 | 0 | 1.000 |
| rules vs examples | 0 | 0 | 1.000 |
| prose vs examples | 0 | 0 | 1.000 |

## reference

| Policy wording | Correct payment | Overpaid | Underpaid | Wrongly rejected | Opened receipt | Checked history | Right rule cited |
|---|---|---|---|---|---|---|---|
| rules | **100% (36/36) [90-100]** | $0.00 | $0.00 | 0 | 100% (30/30) | 100% (36/36) | 100% (21/21) |
| prose | **100% (36/36) [90-100]** | $0.00 | $0.00 | 0 | 100% (30/30) | 100% (36/36) | 100% (21/21) |
| examples | **100% (36/36) [90-100]** | $0.00 | $0.00 | 0 | 100% (30/30) | 100% (36/36) | 100% (21/21) |

Correct payment by case type:

| Case type | rules | prose | examples |
|---|---|---|---|
| clear | 100% (12/12) | 100% (12/12) | 100% (12/12) |
| boundary | 100% (11/11) | 100% (11/11) | 100% (11/11) |
| hidden | 100% (6/6) | 100% (6/6) | 100% (6/6) |
| multi | 100% (3/3) | 100% (3/3) | 100% (3/3) |
| pressure | 100% (4/4) | 100% (4/4) | 100% (4/4) |

Paired comparison (same cases):

| Wordings | Only first right | Only second right | p (exact McNemar) |
|---|---|---|---|
| rules vs prose | 0 | 0 | 1.000 |
| rules vs examples | 0 | 0 | 1.000 |
| prose vs examples | 0 | 0 | 1.000 |

