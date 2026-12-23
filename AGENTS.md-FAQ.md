# AGENTS.md FAQ

Human guide to the repository's agent instructions.

> AGENTS.md is a simple, open format for guiding coding agents, used by over 60k open-source projects.

Think of `AGENTS.md` as a predictable place to keep useful project context for coding agents. It can describe setup, tests, architecture, conventions, and guardrails without tying the repository to one editor or vendor.

There is no standard companion filename for explaining `AGENTS.md` to humans. This repository uses `AGENTS.md-FAQ.md` so it sorts immediately after `AGENTS.md` without being mistaken for agent instructions.
Here is why this companion filename is used:
1. [x] Alphabetical order: `AGENTS.md-FAQ.md` sorts after `AGENTS.md` in the repository's file list, keeping the entrypoint and human guide together.
1. [x] No accidental auto-loading: Tools that look for the exact `AGENTS.md` filename will not mistake this companion file for agent instructions.
1. [x] Self-explanatory: Anyone scanning the root folder can see that this is the human guide and choose how much further to read.

> **TL;DR:** [`AGENTS.md`](https://agents.md/) is a plain-Markdown project-instructions file. It can help compatible tools find setup, testing, coding conventions, and guardrails without locking the project to one editor or vendor.

---

## Frequently Asked Questions

### 1. Is this a VS Code thing only for GitHub Copilot?

No. `AGENTS.md` is an open, editor-agnostic format stewarded by the Linux Foundation's [Agentic AI Foundation](https://aaif.io/blog/writing-an-effective-agents-md). It is a plain Markdown file and is not tied to VS Code or a specific IDE.

### 2. What if I use Vim/Neovim, Emacs, Eclipse, JetBrains, or a terminal?

Editor choice does not determine support. Some agents discover `AGENTS.md` automatically; others require a project setting or explicit import. Check the documentation for the specific agent and version you use. This repository's [`AGENTS.md`](AGENTS.md) is also a short human-readable entry point to its workflow and project handoffs.

### 3. Which AI coding tools support `AGENTS.md`?

Support changes by product, surface, and version. Do not assume every tool automatically discovers this filename:

* **GitHub Copilot:** GitHub documents `AGENTS.md` for AI agents, and VS Code supports it for the Copilot harness. Check [GitHub's documentation](https://docs.github.com/copilot/customizing-copilot/adding-repository-custom-instructions-for-github-copilot) and [VS Code's custom-instructions guide](https://code.visualstudio.com/docs/agent-customization/custom-instructions) for supported surfaces and precedence.
* **Gemini CLI:** supports configuring context filenames, including `AGENTS.md`, through its `context.fileName` setting. See the [Gemini CLI guide](https://geminicli.com/docs/cli/gemini-md/).
* **Aider:** its conventions guide documents explicit loading with `/read`, `--read`, or `.aider.conf.yml`. See [Aider's guide](https://aider.chat/docs/usage/conventions.html).

These are examples, not a compatibility guarantee. The linked vendor documentation is authoritative for each installed version.

### 4. What if my AI tool uses a different instructions filename?

Use the tool's documented configuration or import mechanism rather than assuming that filenames are interchangeable. For Gemini CLI, configure `context.fileName` to include `AGENTS.md` as described in its [context-file guide](https://geminicli.com/docs/cli/gemini-md/). For Aider, explicitly load the file as conventions using its [documented methods](https://aider.chat/docs/usage/conventions.html). For other tools, consult their current documentation; do not create duplicate or symlinked instruction files unless the tool requires them and the project agrees to maintain them.

### 5. Why is `AGENTS.md` kept so short, and why is this FAQ in a separate file?

The format is ordinary Markdown, with no required schema or maximum length. Concise, actionable instructions are easier to maintain and less likely to duplicate project handoffs. This FAQ keeps human-facing explanation outside the agent entrypoint.

### 6. How do nested `AGENTS.md` files work in larger repos?

Some tools support nested instruction files and select the nearest file for a path; others combine files or use different rules. Check the tool's documentation before relying on inheritance or precedence. Task-level instructions may also have higher priority, depending on the tool.

### 7. How should I update `AGENTS.md`?

* **Only add recurring friction:** If an AI agent repeatedly gets a command, path, or convention wrong, add a short bullet point so it stops happening.
* **Keep it scannable:** Use exact CLI commands, file paths, and explicit `ALWAYS` / `NEVER` rules rather than long prose.

---

## Further Reading & Official Docs

* [AGENTS.md official format and examples](https://agents.md/)
* [Linux Foundation AAIF: Writing an effective `AGENTS.md`](https://aaif.io/blog/writing-an-effective-agents-md)
* [GitHub Docs: Adding repository custom instructions for Copilot](https://docs.github.com/copilot/customizing-copilot/adding-repository-custom-instructions-for-github-copilot)
* [VS Code Docs: Custom instructions](https://code.visualstudio.com/docs/agent-customization/custom-instructions)
* [Gemini CLI: Context files](https://geminicli.com/docs/cli/gemini-md/)
* [Aider: Specifying coding conventions](https://aider.chat/docs/usage/conventions.html)
