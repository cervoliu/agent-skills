# cervoliu/agent-skills

Personal collection of Agent Skills for Claude Code, Codex, and Cursor, managed with [`npx skills`](https://skills.sh/).

## Included Skills

| Skill | Description |
| :--- | :--- |
| **[`de-entropy`](skills/de-entropy/SKILL.md)** | Automated First-Principles Entropy-Reduction Loop (第一性原理降熵闭环) — multi-round code/architecture simplification with fresh-context exploration, atomic commits, and Codex adversarial review until convergence. |
| **[`visual-lesson`](skills/visual-lesson/SKILL.md)** | Interactive HTML technical lesson builder with a reversible predict-then-reveal stepper, expandable content tree nodes, 3Blue1Brown-like visuals, and prerequisite DAG per course. |
| **[`suggest-reviewers`](skills/suggest-reviewers/SKILL.md)** | Suggest a priority-ranked list of reviewers for a GitLab MR or Git branch based on `git log` recency, `git blame` ownership, and historical MR approvals. |

## Quick Start (`npx skills`)

### Install all skills globally

```bash
npx skills add cervoliu/agent-skills -g -y
```

### Install a specific skill

```bash
npx skills add cervoliu/agent-skills --skill de-entropy -g -y
npx skills add cervoliu/agent-skills --skill visual-lesson -g -y
npx skills add cervoliu/agent-skills --skill suggest-reviewers -g -y
```

### Update all global skills

```bash
npx skills update -g -y
```
