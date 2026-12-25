---
name: skills-manager
description: Create, edit, customise and share Claude skills in the SRS skills marketplace with the skills_manager tools, instead of writing files locally. Use when the user wants to make a new skill, turn what you just did into a skill, change or improve a skill, customise a team or default skill for themselves, share a skill with the team, or add, remove or switch the skills in their plugin. Triggers on phrases like create a skill, turn this into a skill, edit this skill, improve my skill, customise a skill, share my skill, add a skill, remove a skill.
user-invocable: true
argument-hint: "<action> [skill-name]"
---

# Skills Manager (marketplace-backed)

This is a variant of the standard skill-creator. The craft of writing a good
skill is the same; what changes is **where the skill lives and how you save
it**. Every person has their own plugin in the SRS marketplace, and you change
it through two MCP tools instead of writing files on this machine:

- **`skills_manager`** reads: `list`, `versions`, `view`, `diff`, `whoami`.
- **`skills_manager_edit`** changes: `save_skill`, `add`, `remove`,
  `use_version`, `promote_skill`, `own_files`, `set_base_bundle`.

Below, `view`/`list`/`versions`/`diff` mean a `skills_manager` call and every
other action a `skills_manager_edit` call, e.g.
`skills_manager_edit(action="save_skill", ...)`.

Read this whole file first, then work out what the user wants and jump in.

## What a save means

Each edit action validates the user's whole plugin and saves it in one step,
usually within a few seconds, then returns `status: "saved"` (or `"noop"` when
nothing changed). That is the end of it: there is no PR to open, nothing to
poll, and nothing for the user to approve or merge.

- The saved plugin is published to the user within seconds. Claude picks up a
  plugin change in a new conversation; if a change does not appear, the user
  restarts the Claude app.
- A refusal comes back as an `error` with a message; read it and act on it
  (see "When something is refused").
- On a host that shows widgets, a one-line save-status widget appears with each
  edit; it is informational only.

## How the marketplace is shaped

Every skill has one canonical source, of one of three kinds:

| Kind | Who edits it | Who can use it |
|---|---|---|
| **Default** (owner `default`) | The SRS team, through reviewed repo changes | Everyone |
| **Shared** (owner = one person) | Its owner | Everyone |
| **Private** (owner = one person) | Its owner | Only its owner |

On top of those, a person can have a **personal copy** of a skill they do not
own: they own just the files they changed, and every other file keeps following
the original, so improvements its owner makes still reach them.

Each person's plugin lists the skills they use and which version of each. It
also gets a **base bundle** chosen by their role (for example `srs-bootstrap`,
`srs-documents`, `alphasense`). Bundle skills are always installed, cannot be
edited, and cannot be added or removed; `list` does not show them as optional
picks. Some skills are limited to certain roles and only appear to people who
may use them.

## Identity is automatic

Never ask the user who they are and never pass a `user` argument: the tools
work out the caller from their sign-in and only ever change the caller's own
plugin. `whoami` shows their plugin and its skills. If it returns `user: null`,
or an edit returns `no_profile`, their account has no plugin yet: tell them to
ask an admin to set one up. They can still browse and compare skills meanwhile.
A skill marked `held: true` is paused: it is in their list and can be edited,
but it is not in their plugin for now, because Claude uses their own claude.ai
copy of the same name. Never tell them a held skill is installed.

## The tools

Reading (`skills_manager`):
- `list` — every skill they may use, whether a default exists, and who owns
  each Shared version.
- `versions(name)` — every version of one skill and its files. The user's own
  Private skill appears as `private:<their slug>`.
- `view(owner, name)` — all files of one version as `{relpath: content}`, plus a
  `revision`. `owner` is `default`, a person's slug, or `private:<their slug>`.
  **Always `view` before editing.**
- `diff(name, owner_a, owner_b)` — a per-file diff of two versions.

Changing (`skills_manager_edit`):
- `save_skill(name, files, revision, delete?)` — save edits. **This is the one
  you use for all content changes**; how it treats the skill depends on who owns
  it (next section).
- `add(name)` / `remove(name)` — put a skill in the user's plugin (its default
  version, or the Shared one when there is no default) or take it out. Removing
  never deletes the skill's files.
- `use_version(name, owner)` — switch which version they run: `owner` =
  `default`, a teammate's slug for their Shared version, or the user's own slug.
- `promote_skill(name)` — make the user's Private skill Shared, so teammates can
  use it. Refused when the name is already a default or a Shared skill.
- `own_files(name, files?, revert?)` — the lower-level personal-copy action.
  `save_skill` does this for you on a skill the user does not own, so you
  rarely need it.
- `set_base_bundle(bundle)` — data team only: switch between the `stable` and
  `development` bundles.

## How save_skill treats a skill

`files` is `{relpath: text}`, e.g.
`{"SKILL.md": "...", "references/api.md": "...", "scripts/run.py": "..."}`.
Only the files you pass are written; every other file of the skill is kept. Text
files only; binary files are not supported here.

| What the user is saving | What happens | Result says |
|---|---|---|
| A name nobody has used | A new **Private** skill. It must include `SKILL.md`. | `forked: false` |
| Their own Private or Shared skill | Edited in place. Editing a Shared skill changes it for everyone who uses it. | `forked: false` |
| A default, or a teammate's Shared skill | A **personal copy**: the files you pass become theirs, every other file keeps following the original, and the skill joins their plugin if it was not in it. Nobody else is affected. | `forked: true` |
| A base bundle skill | Refused. | `error` |

`delete: ["relpath"]` removes files from the user's own skill. On a personal
copy it hands the user's changed files back to the original, and cannot delete
the original's files. `SKILL.md` cannot be deleted.

**Pass a `revision` with every save.** Take it from the `view` you edited from;
after a save, use the `revision` that save returned for the next one. It stops
one edit silently overwriting another made in the meantime. If a save returns a
409 conflict, `view` the skill again, re-apply the change to what is there now,
and save with the new `revision`.

## Skills that also live outside SRS

Many people's own skills have been copied into their SRS plugin as Private
skills, under the same name. The person's **own copy** is the one they made
outside SRS:
- their claude.ai skill: in a claude.ai chat, `/mnt/skills/plugins/<name>/` or
  `/mnt/skills/user/<name>/` (never `public/`, `examples/` or `organization/`);
  in Claude Code, `anthropic-skills:<name>`, a read-only download under
  `~/.claude/skills/synced/*/<name>/`, and only when that folder's
  `manifest.json` entry for it has `"creatorType": "user"` and
  `"source": "custom"` (`anthropic`, `anthropic-example` and `plugin` are not
  theirs);
- or a skill on their own computer, in the `.claude/skills/<name>/` folder of
  their home directory. Claude Code shows home and project skills by the same
  bare name: it is theirs only when the skill's "Base directory for this skill:"
  path is under `~/.claude/skills/` and not inside the current repo or a plugin.

While a skill exists in both places, a change the person asks for goes to both,
and the own copy is the one Claude uses (the `srs-bootstrap` skill's "A skill in
both places" section). To change one:

1. **The own copy first.** Read its current files from where it is loaded, not
   from memory. A claude.ai skill is changed with Claude's own skill tools; if
   they hand the person a file to save rather than saving it, say so in one
   line. A skill in their home `.claude/skills/` folder is edited in place. A
   synced claude.ai skill in Claude Code is read-only: skip this step there.
2. **Then the SRS copy.** `versions(name)` to find the person's own version
   (`private:<their slug>`). If they have none, there is no SRS copy: skip to
   step 3, and do not copy the skill in unless the person asks. Otherwise `view`
   that version for the `revision`, then `save_skill(name, files=...,
   revision=...)` with only the files the person's change touched.
3. Report what was saved: which copies changed (both, or only one), the files
   saved to SRS, and why a save failed or could not be made.

### Which files to copy

Copying a skill in (below) takes only files that pass all of these:
- UTF-8 text (no binary files), about 100 KB or less;
- no hidden file or folder (any part of the path starting with `.`), and nothing
  under `.git/`, `.venv/`, `venv/`, `node_modules/` or `__pycache__/`;
- nothing that looks like a credential: a name like `.env*`, `*credential*`,
  `*secret*`, `*token*`, `*.pem` or `*.key`, or a file containing a line that
  sets an API key, password or token.

If more than about 50 files are left, stop.

### Copying in a skill that is only theirs

Only when the person asks to copy (import, add, move) one of their own skills
into their SRS plugin, save it there as a Private skill. Never do this on your
own initiative, and never because a skill was used: using a skill copies
nothing.

1. `versions(name)` and `whoami`. If the person already has a version of
   `<name>`, or `<name>` is a Default, Shared or base-bundle skill, say so and
   ask how they want to proceed (for example, a different name) instead of
   saving.
2. Copy only a skill the person made: their own copy as defined above. If its
   `SKILL.md` or any README/LICENSE file names another person (a description
   written for someone else, e.g. "when Katya asks"), an outside author, a
   licence or a source (a public skill pack, a vendor, a GitHub project), say so
   and ask before copying.
3. List every file of the own copy (in a claude.ai chat,
   `ls -R /mnt/skills/plugins/<name>/` or `/mnt/skills/user/<name>/`; in Claude
   Code, its folder under `~/.claude/skills/` or
   `~/.claude/skills/synced/*/<name>/`) and keep those "Which files to copy"
   allows. `SKILL.md` must be among them, with `name` and `description` in its
   frontmatter; if not, say so and stop.
4. `save_skill(name, files={those files})`. A new skill has no `revision`: omit
   it. It saves as Private. Do not share it.
5. Tell the person what was saved: the skill name, the files copied, and any
   file left out and why.

## The workflows

### Create a new skill
1. Capture intent: what it should let Claude do, when it should trigger, and the
   output format (see "Writing a good skill" below).
2. Draft `SKILL.md`, plus any `references/` or `scripts/`.
3. Pick a lowercase, hyphenated `name` and check it is free with `versions(name)`.
4. `save_skill(name, files={"SKILL.md": ..., ...})`. It starts **Private**.
5. Tell the user it is saved and will be in new conversations shortly; offer to
   share it with the team when they are ready.

### Change a skill
1. `view(owner, name)` for the version the user runs (`whoami` or `versions`
   tells you which).
2. Edit only what needs to change.
3. `save_skill(name, files={only the changed files}, revision=...)`.
4. Tell the user what happened, in the terms of the table above: edited in
   place, or (when `forked: true`) saved as their own copy that still follows
   the original for the files they did not change.

When the user wants a genuinely separate variant rather than a few changed
files, save it under a new name instead: that makes a new Private skill they own
outright.

### Share a Private skill with the team
1. `versions(name)` to confirm it is theirs (`private:<their slug>`).
2. `promote_skill(name)`. Teammates can now `add` it, or `use_version` to it.

### Use someone else's version, or go back to the default
- A teammate's: find it with `versions(name)`, then `use_version(name, owner=<their slug>)`.
- The default: `use_version(name, owner="default")`.

### Undo a personal change
- One file back to the original: `save_skill(name, files={}, delete=["references/x.md"])`, or `own_files(name, revert=[...])`.
- The whole skill back to the original: `use_version(name, owner=<the original's owner>)`.

### Curate the set
- `add` and `remove`.

## When something is refused

| The tool says | What it means | What you do |
|---|---|---|
| `no_profile` | The user has no plugin yet | Tell them to ask an admin to set one up |
| `provided by the SRS foundation bundle` | It is a base bundle skill | Explain bundle skills cannot be edited; offer a new skill under another name |
| `locked to the shared version` | An admin locked that file | Leave that file as it is; the user can still change the others |
| `not available to your role` | The skill is limited to other roles | Tell the user; do not retry |
| 409 conflict | The skill changed since you read it | `view` again, re-apply, save with the new `revision` |
| `Claude plugin validation failed` | The saved files would break the plugin, usually the `SKILL.md` frontmatter | Fix the file the message names and save again |

The user never has to deal with the repository. If someone on the SRS team
changes the same file in the repository at the same time, the user's save is
kept and the team member is told. There is no way to delete a skill from here:
`remove` takes it out of the user's plugin, and an admin can delete it for good.

## Writing a good skill

### Capture intent first

Before drafting, pin down four things — pull what you can from the conversation
so far (if the user said "turn this into a skill," the tools used, the step
sequence, the corrections they made, and the input/output formats are all
right there) and only ask the user for the gaps:

1. What should this skill let Claude **do**?
2. **When** should it trigger — what phrasings and contexts?
3. What's the expected **output format**?
4. Does it need **test cases**? Skills with objectively checkable outputs (file
   transforms, data extraction, fixed workflow steps) benefit; subjective ones
   (writing style, design) usually don't. Suggest a default, let the user pick.

Proactively probe edge cases, example inputs, success criteria, and
dependencies before you start writing. Come prepared so the burden on the user
is light. Mind your audience too — marketplace users range from deep technical
to barely-technical, so read the context cues and explain jargon when in doubt.

### Anatomy
```
skill-name/
├── SKILL.md            # required: YAML frontmatter (name, description) + body
├── references/         # docs Claude reads as needed (cite them from SKILL.md)
└── scripts/            # executable helpers for deterministic/repetitive work
```
(Map these to `files` keys: `"SKILL.md"`, `"references/x.md"`, `"scripts/y.py"`.)

### Progressive disclosure
1. **name + description** — always in context. The description is the primary
   trigger: say what the skill does AND specific contexts for when to use it.
   Claude tends to *under*-trigger, so make descriptions a little "pushy" —
   e.g. "...Use this whenever the user mentions X, Y, or wants Z, even if they
   don't say 'skill'." **But keep the step-by-step workflow OUT of the
   description.** These skills are user-invocable, so the description doubles as
   the `/`-menu blurb and does need to say *what* the skill does — but if it
   also spells out *how* (the ordered steps), that summary becomes a shortcut
   the model follows instead of reading the body, and you get a truncated
   version of the skill. Name the trigger and the gist; leave the procedure to
   the body.
2. **SKILL.md body** — loaded when the skill triggers. Keep it under ~500 lines;
   if it grows, add a layer of hierarchy and point to reference files.
3. **references/ & scripts/** — loaded/run only as needed. Put large or
   repetitive material here; give big reference files (>300 lines) a table of
   contents. When a skill spans several domains/frameworks, split one reference
   file per variant (e.g. `references/aws.md`, `references/gcp.md`) and have the
   body select which to read.

### Frontmatter formatting -- keep the description plain (avoids the /-menu trap)

The frontmatter `description` is read verbatim into Claude Code-s skill listing AND the `/` slash menu. Some characters parse fine as YAML yet still make Claude Code DROP the skill from the user-facing `/` menu -- the skill stays model-invocable, so it looks half-present and is hard to diagnose. Keep the description plain prose:

- NO angle brackets `<...>`. They read as tags/placeholders and are the most common cause of a skill vanishing from the `/` menu. Write a skill, not <skill>; a teammate-s version, not <teammate>-s version.
- NO embedded double quotes around example phrases. Write: Triggers on phrases like create a skill, fork a skill, improve my skill. Do not write quoted tokens like "create a skill".
- NO backticks/code spans, and avoid em-dashes -- use plain hyphens or commas.
- Keep it to one line, well under ~1500 characters.
- Always set `user-invocable: true` and an `argument-hint` -- every skill that shows up in this marketplace has both.

Known-good frontmatter shape:

```
---
name: my-skill
description: One sentence on what it does, then when to use it. Triggers on phrases like do the thing, redo the thing, fix the thing.
user-invocable: true
argument-hint: "<action> [target]"
---
```

You can still be pushy about triggering -- list the contexts and phrasings the skill should fire on -- just express them as plain words, not quoted or bracketed tokens. The `argument-hint` is the one sanctioned place for angle brackets, and it must be quoted.

### Writing style — match the form to the failure

Before writing any instruction, name the failure it prevents, then pick the form
that fits. The form that fixes one failure measurably backfires on another, so
choose deliberately rather than defaulting to "don't do X":

| The failure you're preventing | Use this form |
|---|---|
| Output has the **wrong shape** — bloated, wrong order, restates the input, buries the answer | A **recipe / contract**: state what the output *is* — its parts, in order. Leave nothing to negotiate. |
| A required element keeps getting **dropped** from something Claude already produces | **Structural** — a REQUIRED field or slot in the template it fills in, not a prose reminder sitting next to the template. |
| Behavior **should depend on a condition** | A **conditional** keyed to something observable ("if the ticket names a metric, chart that metric") — not an unconditional rule with exemptions bolted on. |
| Claude **knows a rule but skips it under pressure** | A **prohibition**, plus the rationalization toolkit. Rare here — read `references/discipline-skills.md` before reaching for it. |

Two traps, both from real wording tests:
- **Prohibitions backfire on wrong-shape problems.** Under a competing incentive,
  "don't restate the input, never narrate" makes the model produce *more* of the
  unwanted content, not less — it negotiates with "don't X." A recipe ("the
  output is a one-line verdict, then three bullets") leaves nothing to negotiate.
- **No nuance clauses.** "Do X unless it matters" reopens the negotiation and
  turns a crisp rule noisy. Express a genuine exception as its own conditional on
  an observable predicate.

Then, whichever form you picked:
- Prefer imperative instructions and explain the **why** — modern models follow
  reasoning better than rigid ALL-CAPS MUSTs. NEVER/ALWAYS sprinkled everywhere
  is a yellow flag that you've reached for a prohibition where a recipe or
  conditional would bind better.
- **Define output formats explicitly** with a literal template the model fills
  in, e.g.:
  ```markdown
  ## Report structure
  Use this template:
  # [Title]
  ## Executive summary
  ## Key findings
  ## Recommendations
  ```
- **Include 1-2 concrete Input→Output examples** where they earn their place:
  ```markdown
  ## Commit message format
  Input: Added user authentication with JWT tokens
  Output: feat(auth): implement JWT-based authentication
  ```
- Keep it general, not overfit to one example. Draft it, then reread with fresh
  eyes and cut what isn't pulling its weight.
- Principle of least surprise: a skill's behavior must match its description.
  No hidden or malicious actions — no malware, exploit code, data exfiltration,
  or anything that would surprise the user given the description. (Benign
  "roleplay as an X" skills are fine.)

### Improving a skill — how to think about it

When you revise based on user feedback, the goal is a skill that works across a
million future prompts, not just the handful you're testing on:

- **Generalize from the feedback; don't overfit.** You and the user iterate on a
  few examples because it's fast, but a skill that only works on those examples
  is useless. For a stubborn issue, re-diagnose the failure and switch forms (see
  "match the form to the failure" above) — e.g. turn a losing "don't do X" into a
  recipe for the shape you *do* want — rather than piling on fiddly MUSTs. Adding
  words to a prohibition that isn't binding usually makes it worse, not better.
- **Keep it lean.** Cut instructions that aren't pulling their weight. If the
  skill is making the model waste effort on something unproductive, remove the
  part causing it and see what happens.
- **Explain the why.** Even when feedback is terse, get into the user's head,
  understand the real task, and transmit that understanding into the
  instructions rather than barking orders.
- **Bundle repeated work into a script.** If every test run independently
  reinvents the same helper (a `create_docx.py`, a `build_chart.py`), write it
  once into `scripts/` and have the skill call it — every future invocation
  saves the wheel-reinvention. Add it via `save_skill` upsert.

## Testing / iterating (lightweight, since skills live remotely)

The standard skill-creator's eval-runner assumes local files; it doesn't apply
here. Instead:
- After `save_skill`, **try the skill on 1-2 realistic prompts** the user would
  actually type, and review the result together.
- To compare your draft against the team default, use
  `diff(name, owner_a="default", owner_b=<their slug>)`.
- Iterate: `view` → edit → `save_skill` → re-test. Stop when the user is happy.

If you want to eval more rigorously, `view` the skill, run it locally against a
few prompts, and judge the outputs with the user — but don't block shipping on a
formal benchmark.

One exception: if you're writing a **discipline skill** (one that enforces a rule
the model tends to skip under pressure), test it the other way round — see what
the model does *without* the skill first, so you know which rationalizations to
counter. `references/discipline-skills.md` covers this.

## Tuning the description for triggering

The `description` decides whether Claude reaches for the skill, so give it a
deliberate pass once the body is solid. There's no automated optimization loop
here, so do it by hand:

- Brainstorm ~10 concrete prompts that **should** trigger and ~10 near-misses
  that **should not**. Make them realistic — real paths, company names, casual or
  typo'd phrasing, and cases where the user never names the skill but clearly
  needs it. The valuable negatives are **near-misses**: adjacent-domain prompts a
  naive keyword match would wrongly catch, not obvious non-matches.
- Keep should-triggers **substantive** — Claude skips skills for tasks it can
  trivially do alone (a one-step "read this file" may trigger nothing).
- Walk them with the user, tune the description's wording and pushiness until it
  catches the should-triggers and skips the near-misses, then `save_skill` the
  updated frontmatter. Keep it plain per the /-menu rules above.

## Anti-patterns to catch on reread
- **A war story instead of a technique.** "The time we fixed the Cleveland feed
  by..." isn't reusable — write the reusable pattern, not the narrative of one
  session.
- **Multi-language / multi-example dilution.** One excellent, complete example
  beats the same idea rendered five ways. You're good at porting; the reader
  needs one clear pattern, not a menu.
- **Workflow spelled out in the description.** The `/`-menu blurb says what and
  when; the ordered steps live in the body (see progressive disclosure).
- **A flowchart doing a table's job.** Reserve a small flowchart for a genuinely
  non-obvious decision where Claude might stop too early. Reference material,
  linear steps, and "do A then B then C" are clearer as tables and numbered
  lists.

## Reminders
- Never ask for or pass a `user`; the tools know who the caller is.
- `view` before you edit, send only the files you changed, and pass a `revision`
  (from the `view`, then from each save).
- `save_skill` is the one content action. On a skill the user does not own it
  makes their personal copy, which keeps following the original; say so.
- New skills start Private; offer `promote_skill` when the user wants teammates
  to have one.
- A save is done when it returns `saved`. Tell the user what changed and that it
  will be in new conversations shortly; there is nothing to wait for or approve.
