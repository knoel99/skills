# knoel99-skills

[Agent Skills](https://agentskills.io/specification) for multi-bot conversations, Grok job tracking and storytelling.

| Skill | Purpose | Requirements |
| --- | --- | --- |
| [agora-scene](skills/agora-scene/SKILL.md) | Run a timed scene with one Grok session per bot | Python 3, Grok CLI, `dialogue-turns` |
| [amanda-askill](skills/amanda-askill/SKILL.md) | Explain an academic concept through a short story | None |
| [dialogue-turns](skills/dialogue-turns/SKILL.md) | Keep private thoughts out of shared transcripts | Python 3 |
| [grok-status](skills/grok-status/SKILL.md) | Track a Grok job from its streaming JSON log | Python 3 |

## Install

Choose your agent and skills. For `agora-scene`, also select `dialogue-turns`.

```sh
npx skills add knoel99/skills
```

<details>
<summary>Install all four skills by client</summary>

| Client | Installation |
| --- | --- |
| Claude Code | `claude plugin marketplace add knoel99/skills`<br>`claude plugin install knoel99-skills@knoel99-skills` |
| Codex | `codex plugin marketplace add knoel99/skills`<br>`codex plugin add knoel99-skills@knoel99-skills` |
| Copilot CLI | `copilot plugin marketplace add knoel99/skills`<br>`copilot plugin install knoel99-skills@knoel99-skills` |
| Cursor | Clone into `~/.cursor/plugins/local/knoel99-skills` and reload the window. |
| Gemini CLI | `gemini extensions install https://github.com/knoel99/skills` |
| Grok CLI | `grok plugin marketplace add knoel99/skills`<br>`grok plugin install knoel99-skills` |
| OpenCode | From the repository root, run `SKILLS_DIR="$HOME/.agents/skills" scripts/install.sh` and keep the checkout. |
| VS Code | In **Agent Customizations**, add the `knoel99/skills` marketplace and install `knoel99-skills`. |

Upgrading Claude Code from v2? Uninstall the old `grokbot` and `general` plugins,
run `claude plugin marketplace update knoel99-skills`, then install `knoel99-skills@knoel99-skills`.

</details>

[Development](AGENTS.md) · [Skill template](template/SKILL.md.example) · [Packaging](spec/README.md) · [Apache 2.0](LICENSE)
