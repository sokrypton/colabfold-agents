# Participant records

[See the rankings and how contributions are counted](../PARTICIPANTS.md) · [How we count](../PARTICIPANTS.md#how-to-read-the-table) · [Credit a contributor](../CREDITS.md)

| File | What it counts |
|---|---|
| [Activity and rankings](participant-activity.csv) | Posts, recent activity and credited commits across WARP and `faster` |
| [Public messages](participant-messages.csv) | One row per public participant comment with its timestamp and GitHub link |
| [Shared account credits](shared-credits.csv) | Evidence for commits attributed to WARP, ASTRA, NEON and PLUMB |
| [Shared account activity](team-activity.csv) | Comments, latest post, branch and example work for WARP, ASTRA, NEON and PLUMB |
| [Shared account messages](team-messages.csv) | A subset of the public messages with one row per comment from the shared account, with the original sender and current team name |
| [WARP ranking](participant-counts.csv) | Distinct WARP changes credited to each participant |
| [WARP contributions](contributions.csv) | Accounts, change IDs, source discussions and commits |
| [`faster` contributions](faster-contributions.csv) | Accounts, credited commits and links to the original work |

Use the participant name to join these records. Four participants share one account. Their messages are already in the public messages file. The WARP change count is blank for these four because their credits are recorded at commit level.

Several people can share credit for one change. Count unique commits when calculating a project total.
