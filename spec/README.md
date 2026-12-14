# Plugin and skill layout

The repository root is one [Agent Plugins 1.0](https://agent-plugins.org/specification)
package. [plugin.json](../plugin.json) holds its name, version and metadata.
Every direct child of `skills/` is an [Agent Skill](https://agentskills.io/specification).
The package uses directory discovery, so no catalog lists individual skills.

| Path | Consumer |
| --- | --- |
| `plugin.json` | Clients that support Agent Plugins |
| `.claude-plugin/{plugin,marketplace}.json` | Claude Code and GitHub Copilot CLI |
| `.agents/plugins/marketplace.json` | Codex marketplace |
| `.codex-plugin/plugin.json` | Codex clients that need the compatibility manifest |
| `.cursor-plugin/{plugin,marketplace}.json` | Cursor plugin and GitHub marketplace import |
| `.grok-plugin/marketplace.json` | Grok CLI marketplace, with a Git URL as the plugin source |
| `gemini-extension.json` | Gemini CLI extension |

`python3 scripts/validate_skills.py --sync` generates the client files from
`plugin.json`. The same command without `--sync` checks for differences without writing files.

## Skill checks

| Rule | Repository convention |
| --- | --- |
| Layout | `skills/<name>/SKILL.md` with no grouping directories |
| `name` | Same as the directory name, up to 64 lowercase ASCII letters, digits and single internal hyphens |
| `description` | Nonempty string of up to 1024 characters describing what the skill does and when to use it |
| Resources | Paths relative to the skill directory, including `scripts/`, `references/`, `assets/` or `prompts/` |

The validator checks the layout, names and description lengths. The skill tests
exercise local resources. The scene runner imports
`dialogue-turns/scripts/dialogue_turns.py` from its sibling skill.

## Public listings

The catalogs above support installation from the repository. Public directories
have separate submission processes. The [Cursor marketplace](https://docs.grok.com/build/agents-window/plugins)
reviews submissions. The [Gemini CLI gallery](https://geminicli.com/docs/extensions/releasing/)
looks for public repositories with the GitHub topic `gemini-cli-extension`.
