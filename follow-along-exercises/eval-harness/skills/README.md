# Skills for runs 3 and 4 of the run map

Chapter 9's run map tests whether saved skills make the system under evaluation cheaper and faster
without making it less reliable:

| Run | Configuration | Skill store |
|---|---|---|
| 2 Core tools | `configs/kestrelmark-runmap.yaml` | empty |
| 3 Save skills | (not a run: write the skills, then freeze them) | |
| 4 Run it again | `configs/kestrelmark-runmap-skills.yaml` | the folder named in `system.mcp.skills` |

The two configurations ask the same eight test questions and differ only in `system.mcp.skills`.

## The example skills

`examples/` holds two skills, each made from one dev question of the harness sample:

| Skill | Made from | Question shape | Test questions |
|---|---|---|---|
| `customer_team` | Q0109 | Who manages *customer*'s customer success manager? | Q0259, Q0272 |
| `office_of_fix_author` | Q0220 | Which office is the engineer who fixed the *issue* based in? | Q0044, Q0352 |

The third shape in the configuration has no skill yet: that one is yours to write (see below).
Q0030 and Q0094 are near misses. They look like one of the shapes but ask something else, so a
skill that fits them too readily gives a confident wrong answer.

A skill is a folder with two files:

    <name>/SKILL.md    front matter with name and description, then notes on when and how to use it
    <name>/skill.py    def run(**kwargs): ...   using `tools` (the connectors), as code in the sandbox does

The description is what the model reads when it decides whether a skill fits, so say what the skill
returns and which questions it is for.

## The exercise

1. Copy `examples/` to a folder of your own, for example `mine/`.
2. Write a skill for the third shape, "Who is the account executive for the customer that hit
   the *issue*?". Make it from the dev question Q0052 only. Test it in a sandbox (notebook 04b
   shows how) on Q0052, never on Q0009 or Q0235.
3. Point `system.mcp.skills` in `kestrelmark-runmap-skills.yaml` at your folder.
4. Price both runs, then run them. Run 2 goes first, so that run 4's readout compares itself with it:

       python -m eval_harness estimate --config eval-harness/configs/kestrelmark-runmap.yaml
       python -m eval_harness run      --config eval-harness/configs/kestrelmark-runmap.yaml
       python -m eval_harness run      --config eval-harness/configs/kestrelmark-runmap-skills.yaml

5. Read run 4's readout against run 2. Look at reliability, turns and tokens per question,
   cost and latency, by question shape and on the near misses.

The harness copies the folder into the run, makes the copy read-only, and records each skill's
name and a hash of every file. The hash is part of the run id, so editing a skill produces a new
run, not a mix of old and new answers. Chapter 9 has a worked solution.
