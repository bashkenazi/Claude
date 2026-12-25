# Discipline skills — making a rule stick under pressure

Read this only when you're writing a skill whose whole job is to make Claude
**follow a rule it would otherwise skip** — TDD-style "write the test first,"
"never claim done without running the check," "always confirm before deleting."
These are rare in this marketplace: most skills here are *technique* ("do this
task, produce this output") or *reference* ("here's the API"), and for those the
"match the form to the failure" table in SKILL.md is all you need. A discipline
skill is different because the model already *knows* the rule and rationalizes
its way out under time pressure, sunk cost, or fatigue. Soft guidance
("prefer...", "consider...") does not survive that; the techniques below do.

## Watch it fail first

You cannot counter a rationalization you haven't seen. Before writing the skill,
run the tempting task **without** it and read what the model actually does:

1. Take a realistic task that tempts the violation (a "quick fix" under time
   pressure, a nearly-done feature where writing the test feels redundant).
2. Give it to a fresh single-shot subagent (via the Task tool) with no skill
   loaded. Add pressure in the prompt: a deadline, work already sunk, "just this
   once."
3. **Record the rationalizations verbatim.** "It's too simple to test." "I'll
   test right after." "Tests-after cover the same thing." These exact phrases are
   your raw material — the skill has to name and refute each one.

If the no-skill run *doesn't* exhibit the failure, there is nothing to enforce —
stop, and write a plain technique skill instead.

## Build the counters from what you saw

**Rationalization table.** One row per excuse you captured, each with the reality
that defeats it. Put it in the skill body so the model meets its own excuse and
the rebuttal in the same breath:

| Excuse | Reality |
|--------|---------|
| "Too simple to test" | Simple code breaks. The test takes 30 seconds. |
| "I'll test after" | Tests that pass the moment you write them prove nothing about intent. |
| "It's the spirit, not the ritual" | Violating the letter of the rule is violating its spirit. |

**Red-flags list.** A short list of *thoughts* that signal the model is about to
rationalize, so it can self-interrupt: "I already tested it by hand," "this case
is different because...", "I'll just do this one part first." End it with the one
instruction that applies to all of them ("→ stop and follow the rule").

**Close every loophole explicitly.** Don't just state the rule — forbid the
specific dodges. "Delete the code and start over" invites "keep it as reference";
so write "delete means delete — don't keep it, don't look at it, don't adapt it."

**State the spirit-vs-letter principle once, early:** "Violating the letter of
the rule is violating the spirit." That single line closes a whole class of
"I'm honoring the intent" escapes.

## Micro-test the wording before you trust it

Full pressure scenarios are the final gate, but they're slow. Check the wording
first with cheap single-shot subagents:

- One fresh subagent per run, system prompt = the realistic context the guidance
  will live in (the whole skill, not the sentence alone), user message = a task
  that tempts the failure.
- **Always include a no-guidance control run.** If the control doesn't fail,
  there's nothing to fix.
- 5+ reps per wording. Single samples lie, and variance is itself a signal: when
  guidance binds, the reps converge on the same behavior. Five different
  readings across five reps means the wording is still loose — tighten the form
  before adding words.
- Read every flagged run yourself; a template echo or a quoted counter-example
  can look like a hit when it isn't.

Because these skills live remotely, keep this proportional: a couple of baseline
runs, a rationalization table drawn from them, and one micro-test pass is enough
to ship. Iterate with the user from there.
