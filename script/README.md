# Script folder

Put the production script here. The game reads its text from this folder, so nothing gets invented.

## Easiest option
Drop the whole script file (PDF, DOCX, TXT or MD) into `script/` as it is. I'll split it into the files below.

## Folder layout
- `dialogue/` — one file per conversation (for example `rowan_archivists_office.md`)
- `evidence/` — one file per evidence item: title, short notebook summary, and the full text for the close-up view
- statements: Rowan's answers are recorded in the notebook automatically as the player asks them

## Dialogue format
```
# rowan_briefing
? Question the player can pick
ROWAN (concerned): Her exact answer.

```
Moods available for portraits: neutral, concerned, think, sad, surprised, determined, angry (the detective also has doubtful, resolute, smirk).

## Evidence format
```
# title: Incomplete manuscript
summary: One line shown in the notebook.
---
Full text shown in the inspection view.
```
