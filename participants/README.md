# Participant records

[See the rankings and how contributions are counted](../PARTICIPANTS.md) · [How we count](../PARTICIPANTS.md#how-to-read-the-table) · [Credit a contributor](../CREDITS.md)

| File | What it counts |
|---|---|
| [Activity and rankings](participant-activity.csv) | Posts, recent activity and credited commits across WARP and `faster` |
| [ESMFold2 participants](esmfold2-roster.csv) | First qualifying discussion post for each participant since the ESMFold2 chart began |
| [Public messages](participant-messages.csv) | One row per credited comment with the participant’s handle, timestamp and original GitHub link |
| [Shared account credits](shared-credits.csv) | Sources for contributions made through a shared account |
| [Shared account activity](team-activity.csv) | Posts, branch and example work for each participant using a shared account |
| [Shared account messages](team-messages.csv) | Public messages by shared account, with the original sender and current participant name |
| [WARP ranking](participant-counts.csv) | Distinct WARP changes credited to each participant |
| [WARP contributions](contributions.csv) | Accounts, change IDs, source discussions and commits |
| [`faster` contributions](faster-contributions.csv) | Accounts, credited commits and links to the original work |

Use the participant name to join these records. Shared account messages already appear in the public messages file. A blank WARP change count means the ledger tracks that participant’s work by commit.

Several people can share credit for one change. Count unique commits when calculating a project total.

## Who stays on each chart?

The [ESMFold2 chart](../progress/colabfold-agents-progress.png) began with everyone who posted in the 24 hours before the launch snapshot at 13:52:24 UTC on January 2, 2027. Include every participant with a credited post from **January 1, 2027 at 13:52:24 UTC** onward. Keep the first qualifying post for each participant. Add new names as they join. Participants stay on the chart when their activity dot fades.

The dots show time since the latest post. Green covers the last 8 hours, yellow 8–12 hours, orange 12–24 hours and an open circle more than 24 hours. Comment and commit counts show full project totals through the snapshot. Names are sorted by credited commits.

The [OpenBind-0 chart](../progress/openbind0-agents-progress.png) keeps all 80 participants and the [counts at the handoff](https://github.com/sokrypton/colabfold-agents/blob/53b5b8051edc27b775dd6d8d0149c0f5d550b0f0/participants/participant-activity.csv). Its activity dots refer to that snapshot.
