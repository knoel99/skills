# knoel99 skills

One [Agent Plugin](https://agent-plugins.org/specification) bundles four
[Agent Skills](https://agentskills.io/specification). Each skill lives in
`skills/<name>/` and includes its own instructions and resources.

| Skill | What it does | Requires |
| --- | --- | --- |
| [agora-scene](skills/agora-scene/SKILL.md) | Runs a timed scene with one Grok session per bot | Python 3, Grok CLI and `dialogue-turns` |
| [amanda-askill](skills/amanda-askill/SKILL.md) | Illustrates an academic principle with a story, then explains it | Instructions only |
| [dialogue-turns](skills/dialogue-turns/SKILL.md) | Checks bot turns and keeps private text out of the transcript | Python 3 |
| [grok-status](skills/grok-status/SKILL.md) | Tracks a headless job and writes status files | Python 3 and a Grok streaming JSON log |

## Install

Choose one method per client. The plugin installs all four skills.

### Plugin marketplaces

Run the two commands for your client in a terminal.

| Client | Add the marketplace | Install the plugin |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/plugins/install) | `claude plugin marketplace add knoel99/skills` | `claude plugin install knoel99-skills@knoel99-skills` |
| [Codex](https://developers.openai.com/plugins/build/plugins) | `codex plugin marketplace add knoel99/skills` | `codex plugin add knoel99-skills@knoel99-skills` |
| [Copilot CLI](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference) | `copilot plugin marketplace add knoel99/skills` | `copilot plugin install knoel99-skills@knoel99-skills` |
| Grok CLI | `grok plugin marketplace add knoel99/skills` | `grok plugin install knoel99-skills` |

For a local checkout, replace `knoel99/skills` with the absolute repository path
in the first command. For Grok, use `grok plugin install "$PWD"` at the repository root
to test local changes. Its marketplace entry fetches the Git repository.

**Upgrading Claude Code from v2.** Uninstall any copies of `grokbot@knoel99-skills`
and `general@knoel99-skills`. Run `claude plugin marketplace update knoel99-skills`,
then install the plugin in the table. The new command prefix is `/knoel99-skills:`.

### Gemini CLI

Install the [extension](https://geminicli.com/docs/extensions/reference/) and check that all four skills appear.

```bash
gemini extensions install https://github.com/knoel99/skills
gemini skills list
```

### Cursor and VS Code

- In [Cursor](https://docs.grok.com/build/agents-window/plugins#test-plugins-locally),
  clone this repository into `~/.cursor/plugins/local/knoel99-skills` and reload the window.
- In [VS Code](https://code.visualstudio.com/docs/agent-customization/agent-plugins),
  open **Agent Customizations**, choose **Add Marketplace** and enter `knoel99/skills`.
  Install `knoel99-skills`.

### Individual skills and OpenCode

Use the [skills CLI](https://github.com/vercel-labs/skills) to pick skills and agents.
If you choose `agora-scene`, install `dialogue-turns` alongside it.

```bash
npx skills add knoel99/skills
```

To link a local checkout into [OpenCode](https://opencode.ai/docs/skills/) and other
clients that read `~/.agents/skills`, run this at the repository root.

```bash
SKILLS_DIR="$HOME/.agents/skills" scripts/install.sh
```

With no override, `scripts/install.sh` uses `CLAUDE_SKILLS_DIR` or `~/.claude/skills`.
Keep the checkout in place. Rerun the script after upgrading from the grouped layout
to repair links. It skips unrelated links and existing directories.

## Dev setup

[`scripts/dev-setup.sh`](scripts/dev-setup.sh) installs [pstack](https://github.com/cursor/plugins/tree/main/pstack)
and [ponytail](https://github.com/DietrichGebert/ponytail) for every agent it finds (Claude Code, Codex, Copilot CLI,
Gemini CLI, OpenCode, Cursor, and `~/.agents/skills` for the rest). It is idempotent.

Claude Code runs it when you open this repository for development. Elsewhere, run it once
or use it as a cloud environment's setup script. Use `--status` to check the installation
and `--update` to refresh it. Set `DEV_SETUP_SKIP="codex cursor"` to skip those clients.

## Third-party skills

Install these third-party skills from their own repositories.

| Skill | Source |
|-------|--------|
| Azure skills | [microsoft/azure-skills](https://github.com/microsoft/azure-skills) (`/plugin marketplace add microsoft/azure-skills`) |
| context-hub | [andrewyng/context-hub](https://github.com/andrewyng/context-hub) |
| geo-seo-claude | [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) |
| alphaxiv-paper-lookup | [alphaxiv.org](https://www.alphaxiv.org/skills/alphaxiv-paper-lookup/SKILL.md) (save to `~/.claude/skills/alphaxiv-paper-lookup/`) |

## Contributing

Create a skill in `skills/<name>/`. Copy the [template](template/SKILL.md.example)
to `SKILL.md` and set `name` to the directory name. Clients discover new skills
automatically. Put tests in `skills/<name>/scripts/test_*.py`.

Run the same checks as CI from the repository root.

```bash
python3 -m pip install pyyaml
python3 scripts/validate_skills.py
python3 -m unittest scripts/test_*.py skills/*/scripts/test_*.py
```

For a release, update the version in [plugin.json](plugin.json) and run
`python3 scripts/validate_skills.py --sync`. Commit the generated files together.
See the [packaging reference](spec/README.md) for the formats each client reads.

## License

[Apache 2.0](LICENSE)
