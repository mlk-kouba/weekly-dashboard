# Weekly Engineering Dashboard — Regeneration Guide

Each week, open GitHub Copilot CLI and run through the steps below. The output is a dated
`yymmdd-weekly-dashboard.html` saved to this folder.

---

## What the generator reports (as of Dec 2026)

The GitHub Action (`.github/workflows/weekly-dashboard.yml`) runs every Wednesday and builds three boards
from two Jira projects:

| Board | Source | Title in Dashboard | Selection |
|-------|--------|--------------------|-----------|
| LEF   | LEF | Assessment / ReadingPowerZone / SoR | All active tickets + tickets done this month. No release deadline (the August MVP deadline was retired Dec 2026; work continues). |
| LEM   | LEM | Maintenance (excl. Texas Edition) | Active LEM tickets + done this month, **minus** Texas Edition tickets |
| TE    | LEM | Texas Edition (LEM) | LEM tickets whose parent is a TX epic, the TX epics themselves, or tickets labelled `TX-Specific` |

LRF (Literacy Integration) is no longer reported. Older dashboards/snapshots that include LRF still render.

### Texas Edition selection

Configured in `dashboard_config.json` → `texas_edition`:

- `epics`: explicit TX epics (LEM-7972, LEM-8063, LEM-8261, LEM-8353, LEM-8474 at setup)
- `epic_summary_pattern`: any LEM epic whose summary starts with `TX` or `Texas` is picked up automatically, so new TX epics need no config change
- `labels`: `TX-Specific`

A ticket that belongs to Texas Edition but sits outside a TX epic and lacks the label will show under LEM; fix it in Jira by moving it under a TX epic or adding the label.

### LEF deadline tracking

`dashboard_config.json` → `lef.active_release` is `null`, so LEF shows ongoing work. To track a dated release again,
set it to `{"display": "...", "fix_version": "...", "label": "..."}` (and optionally `lookahead_releases`); the card
switches back to release completion %, unstarted-risk alerts and look-ahead counts.

---

## Board Reference

**Jira instance:** `https://learningaz.atlassian.net`
**Auth (Action):** repo secrets `JIRA_EMAIL` + `JIRA_API_TOKEN`

---

## Week-Over-Week Comparison Checklist

Pull up the previous week's file from this folder and compare:

- [ ] LEF: in-flight and done-this-month counts
- [ ] LEF mobile tickets: are unassigned items getting owners?
- [ ] LEM: were last week's flagged risks resolved?
- [ ] TE: in-flight items have owners; done-this-month trending up
- [ ] Any new blocked / abandoned tickets added?
- [ ] Actions from last week — which were addressed?

---

## File Naming

`yymmdd-weekly-dashboard.html`

Examples:
- `260506-weekly-dashboard.html` — May 6, 2026
- `260514-weekly-dashboard.html` — May 14, 2026
- `260521-weekly-dashboard.html` — May 21, 2026

Each generated week now saves a raw snapshot in `snapshots/yymmdd.json`. If you rerun a past week and that snapshot already exists, the dashboard is rebuilt from the saved snapshot instead of live Jira data.

For a missed Wednesday with **no** saved snapshot yet, run the workflow manually with the `dashboard_date` input set to the desired week, for example `2026-06-10`. The generator will reconstruct the board from Jira issue history and then save that reconstructed snapshot so later reruns stay consistent.

The dashboard header shows whether a page came from a **Live Jira capture** or was **Reconstructed from Jira history**.

---

## Status Badge Reference

| Badge | Meaning |
|-------|---------|
| 🔴 At Risk / Critical | Deadline at risk, immediate action needed |
| 🟡 On Track | Some items need attention but not critical |
| 🟢 Healthy | Progressing well, no blockers |

## Ticket Status Colors (in HTML)

| CSS class | Color | Jira Status |
|-----------|-------|-------------|
| `inprogress` | Blue left border | In Progress |
| `review` | Purple left border | Ready for QA, QA in Progress, Final Approval |
| `done` | Green left border | Done |
| `blocked` | Red left border | Blocked |
| `open` | Yellow left border | To Do, Open Request, Selected for Development |
| `planning` | Purple left border | Planning, Refine Ready, New |

## LEF Tracking Rules

- LEF release tracking (when `active_release` is set) uses the values in `dashboard_config.json`
- Release selectors are based on **Fix Versions** first, with labels kept alongside them for reference
- LEF release/mobile tracking includes subtasks because those tags are applied at that level
- A LEF item counts as **done** when its status is `Done`
- All dashboard Jira queries only include tickets with `created >= 2026-01-01`
