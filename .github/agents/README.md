# GitHub Copilot Custom Agents

This folder contains repository-specific custom agents for GitHub Copilot in VS Code.

## What a custom agent is

A custom agent is a Markdown instruction file that gives Copilot a focused role, workflow, boundaries, and output format. It is stored with the repository, so team members can reuse the same behavior instead of repeating a long prompt in every chat.

Agent files use the `.agent.md` extension and live in `.github/agents/`.

## Current agent: Transcript Notes

The repository includes [transcript-notes.agent.md](transcript-notes.agent.md). It converts a transcript into plain, standalone Markdown study notes.

Its supporting files are:

```text
.github/
├── agents/
│   └── transcript-notes.agent.md
├── hooks/
│   └── transcript-notes/
│       ├── guard.py
│       └── session_context.py
├── skills/
│   └── transcript-notes/
│       └── SKILL.md
└── transcript-notes/
    ├── config.json
    └── guard.log
```

- `transcript-notes.agent.md`: defines the agent's role, workflow, restrictions, and note format.
- `SKILL.md`: declares the matching transcript-notes skill and provides the slash-command instructions.
- `config.json`: contains the default input folder and output folder.
- `guard.py`: applies read and write restrictions before and after tool calls.
- `session_context.py`: supplies local time and default-path context at session start.
- `guard.log`: records guard activity and blocked or allowed tool calls.

## How to use the agent

### VS Code setup

1. Open this repository in VS Code.
2. Open GitHub Copilot Chat.
3. Enable custom agents or customizations in VS Code if your installed Copilot version requires it.
4. Select `transcript-notes` from the agent picker, or invoke its skill from Copilot Chat.

The skill is available as `/transcript-notes` when VS Code exposes the skill in the chat command list.

### Starting a session

Ask the agent to process a transcript. It should greet you and ask for:

- the transcript path; say `default` to use `input_folder`
- the output location; say `default` to use `output_folder`

You can give one answer containing both values:

```text
Transcript: data/transcripts/langchain-basics.txt
Output: docs/notes/langchain_basics.md
```

Or use the repository defaults:

```text
default
default
```

If the input folder contains one transcript, the agent uses it. If it contains several transcripts, it lists them and asks you to choose.

### Default folders

The default paths are stored in [`.github/transcript-notes/config.json`](../transcript-notes/config.json):

```json
{
  "input_folder": "data/transcripts",
  "output_folder": "docs/notes"
}
```

Only edit these paths when the repository's folder structure changes.

### Output behavior

- Study notes are written only to Markdown files in the configured output folder.
- Notes are always written entirely in plain English, regardless of the transcript's language.
- Existing files are not overwritten.
- If a generated target file already exists, the agent creates a timestamped name such as `notes_20261125_163143.md`.
- The agent reports progress in chat but does not paste the notes themselves into the chat.
- Off-topic requests are refused because this agent is limited to transcript conversion.

## Hook and guard behavior

The agent uses a pre-tool-use guard to restrict operations.

The guard:

- blocks terminal, shell, git, web, browser, MCP, and unrelated tool activity
- allows reads for:
  - `.txt` files under `input_folder`
  - `.md` files under `output_folder`
  - the agent config file
  - repository directory listings
- allows writes only to `.md` files under `output_folder`
- permits exactly one date command for generating a timestamp
- logs activity to `guard.log`

Set `ENFORCE = False` in `guard.py` to make it log-only. This is useful while testing or changing the guard. Set `ENFORCE = True` when the restrictions are working and should block actions.

## Important notes

- Start with the agent instructions and test the normal workflow before changing hooks or tools.
- If Copilot reports that the session is read-only, check the guard log and tool names before changing the agent instructions.
- Hook formats and Copilot customization support can vary by VS Code version. Keep the agent usable without hooks before relying on them.
- Do not place a normal JSON configuration file inside a hooks folder. Hook folders should contain hook definitions or scripts, not agent configuration.
- Do not add a tool allowlist or new hook until the basic workflow is verified. Tool names differ across VS Code and Copilot versions.
- Keep the agent scoped to transcript conversion. It should not browse the web, edit unrelated files, run arbitrary commands, or delegate work.
- Review generated notes before relying on them for technical study. The transcript may contain mistakes or omit context.
- The hook scripts currently need version-specific verification after a Copilot or VS Code update. In particular, test the agent, guard, and `SessionStart` hook together because an older `paths.json` reference or an outdated hook event shape can prevent context loading.

## Troubleshooting

| Symptom | Likely cause | Check |
|---|---|---|
| Agent does not appear | Custom agents are unsupported or disabled | VS Code/Copilot version and agent settings |
| `/transcript-notes` is missing | The skill is not exposed as a command | Confirm `.github/skills/transcript-notes/SKILL.md` exists |
| Config or default paths are wrong | Config is missing or has been edited | `.github/transcript-notes/config.json` |
| Notes file was not created | A write was blocked | `.github/transcript-notes/guard.log` and `guard.py` |
| Session context is missing | The `SessionStart` hook uses a stale format or path | `session_context.py` and VS Code hook diagnostics |
| Existing file was not changed | The agent intentionally avoids overwriting files | Choose a new output path or remove the old file intentionally |

## Adding another repository agent

Create a new file in `.github/agents/`:

```text
.github/agents/<agent-name>.agent.md
```

Use a short YAML frontmatter with a unique `name` and `description`, then add:

1. a clear scope
2. exact refusal behavior for out-of-scope requests
3. required inputs
4. path and file rules
5. a step-by-step workflow
6. progress reporting
7. the exact output structure

Keep the agent instructions small enough to test, and add guardrails only after verifying the core behavior.
