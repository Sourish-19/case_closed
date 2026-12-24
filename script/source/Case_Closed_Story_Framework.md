# 01  CASE CLOSED

# The Thirteenth Page

BLACKWATER TRILOGY / PART I / Narrative and gameplay framework

Confidential: contains the complete solution. For the writer, designer and developer.

## The experience

A fox detective explores Ashford University at night, questions animal characters, examines objects and reconstructs two independent incidents. Cozy noir pixel art; serious motives; no visible trust meters or correctness hints. Target 30–45 minutes, subject to playtesting.

## The truth in one paragraph

Thirty-seven years ago, diverted public funds and neglected flood defences contributed to the Blackwater disaster. Thomas, a maintenance supervisor, signed a false safety report under pressure but genuinely rescued people during the flood, dying on his last trip out (revised 2026-12-24). Alden knowingly helped conceal the truth and built his career on the cover-up. Thomas’s son Walter asks archivist Elias to investigate. Elias and Clara discover a manuscript, but Elias tries to take sole credit. Alden confines Elias to delay his meeting with journalist Edgar. Separately, Walter removes page thirteen to protect his father’s legacy. Neither knows about the other’s act.

## Reading guide

2 Timeline and canon • 3 Branching wireframe • 4 Rooms and scenes • 5–8 Character dialogue • 9 Evidence • 10 Routes and endings • 11 Interface and assets • 12 Implementation and testing • 13 Trilogy continuity.

Design rule: the player earns the truth through evidence, not through guessing or feedback. The rescue takes priority over scoring. No weekly release promise.

# 02  Timeline and causal rules

When

What really happens

37 years ago

Flood; Thomas signs false report before disaster, rescues residents and dies in the flood. Alden helps conceal misconduct.

3 weeks earlier

Walter brings Thomas’s letter to Elias.

2 weeks earlier

Elias and Clara discover manuscript; Clara identifies catalogue discrepancy.

5 days earlier

Alden approves restricted-record request and recognizes threat.

2 days earlier

Elias arranges morning meeting with Edgar.

18:00–19:10

Clara discovers sole-credit agreement, argues, leaves; Walter hears argument.

19:30–20:00

Edgar confirms appointment; Walter learns of father’s signature.

20:30–21:00

Alden argues with Elias; Elias locks office and leaves with him.

After 21:00

Alden confines Elias in disused annex in desperation.

21:30

Walter enters office using authorized access; removes page.

22:15–00:00

Walter reports absence; Rowan searches active rooms; detective arrives.

## Proposed canon fixes

Alden wants to delay the morning handover until he can ask the foundation for help challenging the manuscript. He has no credible permanent solution; his panic is a character flaw, not a clever plan. Elias remains alive. The annex is absent from the active directory; old plans identify it. The ledger was miscatalogued after a municipal numbering change. Walter retains the page, intending to understand it, not destroy it.

Clara returns after Rowan contacts her; Edgar remains or returns to assist. Their presence at midnight is not evidence of guilt. The office is locked by Elias, then reopened and relocked by Walter. Rowan later opens it for inspection.

# 03  Master branching wireframe

START: office telephone → Rowan briefing → university free exploration

↓

PARALLEL THREAD A: disappearance | THREAD B: missing page | THREAD C: historical truth

A: old plan + notebook OR witness + Rowan verification → annex search → rescue

B: access record + family letter → respectful confrontation OR Rowan follow-up → page recovery

C: page reference + catalogue crosswalk → safety report + ledger → historical proof

↓

Any time: review notebook / revisit rooms / request help / submit theory

↓

Confirmed final theory → valid and supported?

NO → CASE UNRESOLVED (same public text for every failure)

YES → historical proof complete? NO → CASE CLOSED; YES → THE BURIED TRUTH

↓

Epilogue variations: Walter, Clara, Edgar relationships; optional solution reveal after failure; restart

## How branches work

Threads can be pursued in any order. The rescue is triggered by sufficient location evidence, not by completing the accusation. Rowan can verify evidence when a witness refuses. Essential clues never disappear because of a rude choice.

# 04  Rooms and important scenes

Scene / location

Player actions and transition

S01 Detective office

Inspect newspaper, coffee, cabinet; answer phone. Travel to university.

S02 Library / briefing

Rowan introduces disappearance. Meet Alden, Edgar; optional casual conversation. Doors to corridor.

S03 Archivist office

Inspect manuscript, agreement, appointment, notebook. Return freely.

S04 Security room

Inspect access log, departure record, photograph. Talk to Walter.

S05 Library side desk

Talk to Clara; compare publication agreement and departure record.

S06 Restricted archive

Read old plan, catalogue crosswalk and records request. Rowan grants access on request.

S07 Annex entrance

Unlocked after location lead; Rowan accompanies detective. Rescue cutscene.

S08 Historical records

Use recovered page and crosswalk; inspect safety report and ledger.

S09 Final theory

Open accusation overlay; confirm once. End investigation.

S10 Office epilogue

Narrative outcome, optional relationship variations; restart or return to case list.

## Spatial wireframe

LIBRARY ↔ CORRIDOR ↔ SECURITY ROOM                         ↕ARCHIVIST OFFICE ↔ CORRIDOR ↔ RESTRICTED ARCHIVE                                                   ↓ (Rowan-assisted)                                             OLD ANNEX

Walk through nearby doors; travel to detective office via scene transition. Doors have arrival spawn points. Ordinary objects (clock, empty shelves, coffee) provide atmosphere, not evidence.

# 05  Character bible: detective and Rowan

## Fox detective

Player-controlled; observant, dry humour, never automatically announces a deduction. Can walk, inspect, question, bluff, present discovered evidence, ask Rowan for help, submit theory. Cannot invent evidence, attack NPCs, force a confession, or enter restricted spaces without permission.

## Rowan — German shepherd

Practical, patient, concise. Knows initial search and staff accounts, not the solution. Remains available. Can verify records, facilitate access, accompany rescue and obtain evidence through lawful follow-up. Cannot magically identify the culprit or confirm guesses.

Player choice / condition

Response and effect

Phone: What happened?

“An archivist has disappeared. I need your help.” → briefing

Phone: It is midnight.

“Crime rarely respects office hours.” → briefing

Ask about office

“No visible damage. Walter opened it for us.”

Ask about search

“We checked the active university rooms.”

Ask about page

“Twelve remain. The catalogue says thirteen.”

Request archive access

“I will arrange it. Let me know what you find.” → access

Present location lead

“That is worth checking. Come with me.” → rescue

Insufficient location lead

“Show me something that identifies the place.” No correctness hint.

Walter refuses + access log and letter

“I will follow up on the missing document.” → recover page with statement

Ask to verify witness

“I will record their account separately.” → verified statement

Leave / return

“I will be here.” / “What have you found?”

# 06  Character bible: Alden and Walter

## Alden — Owl

Formal, controlled, defensive about scholarship. Knows the cover-up, research request, annex and his own actions; does not know Walter took the page. Can evade, argue, refuse further informal questioning. Cannot destroy essential evidence or confess merely because accused.

Choice / trigger

Response / consequence

Ask research / last meeting

“Local history. We discussed a departmental matter earlier.”

Present request E02

“I approve dozens of requests.”

Present report E03

“Historical interpretation is not an exact science.”

Bluff: Elias sent copies

“Including the original municipal records?” → knowledge slip

Challenge slip

“Those records are central to any serious study.”

Repeated unsupported bluff

“Further questions can go through Rowan.” → guarded

Present annex plan

“Of course I knew it existed. I was not organizing the search.”

After rescue

“I only wanted time.” Rowan handles follow-up.

## Walter — Bear

Plainspoken, tired, protective of family. Knows his own office visit, Clara’s argument and father’s letter. Does not know Alden confined Elias.

Choice / trigger

Response / consequence

Ask office entry

“I opened it for Rowan.”

Ask about Clara

“She was very upset with him.” → argument lead

Inspect photo E05 / ask father

“They built memorials. We still had nowhere to live.”

Present access log E07

“Checking rooms is my job.”

Present letter E06 + E07; respectful

“I took the page. I needed to understand what it meant.” → E14

Threaten repeatedly

“Speak to Rowan.” → guarded; alternative recovery

After recovery

“He saved people. That was real.”

# 07  Character bible: Clara and Edgar

## Clara — Rabbit

Precise, hurt, initially terse. Knows research, catalogue discrepancy and her argument. Does not know where Elias is or who removed the page. No document theft in this version.

Choice / trigger

Response / consequence

Ask relationship

“I thought we were a team.”

Ask argument

“Nothing worth mentioning.”

Present Walter’s account

“I was angry. I never meant to hurt him.”

Present agreement E04

“His name. Only his name. I did weeks of that research.”

Ask why she lied

“My last words sounded like a threat. Then he vanished.”

Present departure record E08

“I went home. Rowan called me back.”

Respect her contribution

Shares catalogue crosswalk E19 and context; contact flag.

Dismiss her / accuse

Short factual answers; crosswalk remains in archive.

## Edgar — Crow

Dry wit, observant, initially guarded. Former newspaper journalist dismissed after pursuing foundation story. Conceals purpose to avoid blocked access and protect sources; cooperates when danger is clear.

Choice / trigger

Response / consequence

Casual greeting

“Rather unpleasant evening, isn’t it?”

Ask visit

“Local history.”

Present appointment E09

“We were supposed to meet tomorrow.”

Present article E10

“Formerly employed. Currently inconvenient.”

Ask why conceal identity

“My editor told me to stop asking questions. I lost my job.”

Ask about missing Elias

“You are right. I will tell Rowan what I know.”

Respect sources

Shares relevant appointment context; contact flag.

Threaten / accuse

Cooperates on safety facts through Rowan; no private source names.

# 08  Character bible: Elias and interaction rules

## Elias — Badger

Absent until rescue. Dedicated to historical truth but increasingly selfish about recognition. Knows his research, meeting with Alden, and confinement; does not witness Walter taking the page. Can explain his own experience, not every other character’s actions.

Scene / player choice

Response

Rescue

“Rowan? Thank goodness.”

Who brought you here?

“Alden. He wanted me to abandon publication.” → E17

Why did you leave office?

“I thought he had additional records. I locked the office as usual.”

Ask about Clara with E04

“I was going to explain.”

Challenge selfishness

“I thought the discovery would change everything.”

Ask about page

“It was there when I left. I do not know who took it.”

Ask about historical proof

“The old reference is the key. Clara understood the catalogue.”

## Universal interaction contract

Every NPC offers greeting, available topics and leave. A topic can be repeated with a short recap. New evidence unlocks new topics; previously read dialogue stays in the notebook. A guarded NPC can still provide safety-critical facts via Rowan. No NPC knows facts they did not observe or learn.

Player cannot move during dialogue, rescue or accusation overlays. Leaving dialogue resumes movement. Room changes preserve evidence and flags. NPCs remain in authored locations for this release; no simulated daily schedule or real-time deadline.

## Response style

Keep lines short, usually one or two sentences. Alden uses formal language; Walter speaks concretely; Clara is precise; Edgar uses dry humour; Rowan is direct; Elias is defensive. Avoid exposition dumps: documents and optional topics carry historical detail.

# 09  Evidence register

ID / item

Location / what it proves

E01 Manuscript

Office; catalogue says 13, only 12 remain.

E02 Request

Archive; Alden knew research subject.

E03 Published report

Library; Alden endorsed natural-disaster account.

E04 Agreement

Office; Elias sole author, explains Clara’s anger.

E05 Photograph

Security; Thomas’s rescue medal, context only.

E06 Letter

Walter / Rowan; father’s pressure and Walter’s motive.

E07 Access log

Security; Walter entered after Elias left.

E08 Departure record

Security; Clara left before disappearance; corroborate no return.

E09 Appointment

Office; morning meeting with Edgar.

E10 Article

Library; Edgar’s independent investigation.

E11 Old plan

Archive; annex location.

E12 Notebook

Office; Elias planned to inspect old annex records.

E13 Witness account

Walter / Rowan; saw Elias leave with Alden.

E14 Page thirteen

Walter / Rowan; old ledger reference, Thomas link.

E15 Safety report

Historical records; Thomas signed unsafe report.

E16 Ledger

Historical records; diverted maintenance funds.

E17 Elias statement

Rescue; Alden confined him, publication dispute.

E18 Foundation letter

Historical records; funding link to Alden.

E19 Catalogue crosswalk

Archive / Clara; old reference maps to current storage.

E20 Page recovery statement

Walter / Rowan; admits removal and motive.

Evidence IDs are stable author identifiers. E19 and E20 are proposed additions to make the chain explicit. All evidence needs authored readable text, not just a title.

# 10  Routes, final theory and endings

## Minimum routes

Rescue: E11 + E12, or E11 + E13 with Rowan verification. Page: E06 + E07 unlock Walter’s admission or Rowan follow-up; both yield E14 and E20. Historical proof: E14 + E19 unlock E15/E16/E18. All routes remain available after aggressive questioning.

## Final theory (five required answers)

1. Disappearance: Alden (alternatives Walter, Clara, Edgar, voluntary). 2. Page: Walter (alternatives Alden, Clara, Edgar, Elias). 3. Confinement motive: delay publication (alternatives ransom, revenge, theft). 4. Page motive: protect Thomas’s legacy (alternatives money, authorship, conceal journalist). 5. Coordination: independent acts (alternatives joint plan, Elias staged both).

Proposed sufficient proof: E17 + E02 or E09 for disappearance and motive; E20 + E07 or E14 for page and motive; both statements establish independent acts. Require citations from discovered items only. No answer-specific validation feedback.

Outcome

Condition and narrative

Unresolved

Any valid wrong or unsupported theory. “The evidence does not establish a complete account. The file stays open.” Same text for all failures.

Case Closed

All answers and proof supported; rescue completed. Rowan: “Two separate incidents.” Detective: “Connected, just not the way we thought.”

The Buried Truth

Solved plus cited E15/E16/E18. Walter: “He saved people.” Detective: “Yes. And he signed that report.” Edgar notes later transactions.

Optional reveal

After failure only, explicit spoiler confirmation. Does not count as solved.

Relationship variations are epilogue lines, not additional correctness categories. A rescued Elias stays rescued even if final theory fails. The failure screen must not disclose new facts.

# 11  Designer wireframes and asset list

## Gameplay screen

Area

Contents

Top edge

Small case title; notebook, map, settings icons.

Main viewport

Top-down room, fox, NPCs, furniture, doors. No permanent descriptions.

Near entity

Contextual E: Talk / Inspect prompt.

Bottom overlay

Portrait, speaker, short dialogue, choices, leave.

Notebook overlay

Collected evidence, statements, neutral chronology; no correctness labels.

Final theory overlay

Five questions, discovered evidence, confirmation; movement paused.

## Asset production

Reuse / improve

New assets

Library and security layouts

Office, archive, annex, corridor, detective office

Existing movement and collision

Fox four-direction idle/walk; owl, bear, rabbit, crow, badger, shepherd sprites

Existing dialogue and notebook

Matching portraits, expressions, paper document UI

Existing furniture

Manuscript, register, letter, ledger, safety report, photo, newspaper, phone

Agree tile size, sprite frame dimensions, pivot, collision footprint, palette and export format with developer before production. Suggested 32 px tiles and 32×48 character frames are provisional. Use original or licensed art. Align walking frame cadence with movement speed to reduce sliding.

## Visual direction

Warm lamps, dark wood, muted teal shadows, readable silhouettes. No species-based villain coding. Keep Edgar visually ordinary; do not highlight important clues with suspicious colours.

# 12  Engineering handoff and test matrix

## State and engine

Story data: rooms, exits, entities, scenes, evidence, conditions, effects, accusation and endings. Player state: current room/scene, collected IDs, flags, rescue status, finalized submission. Suggested flags: walterGuarded, claraGuarded, edgarContact, aldenGuarded, annexKnown, rescued, pageRecovered. Keep React authoritative; Phaser sends typed interaction events.

New capabilities to verify: alternative AND/OR evidence groups, repeatable topic menus, one-shot rescue event, conditional room access, evidence granted by dialogue, neutral epilogue variants. Do not assume current engine supports these without inspecting it.

Test

Expected result

Document-first / social-first

Both reach rescue and page recovery.

All NPCs guarded

Rowan and physical evidence preserve solvability.

Early wrong theory / unsupported correct theory

Identical unresolved result; no new spoilers.

Rescue then failed theory

Elias remains safe in narrative.

All correct + historical proof

Buried Truth; otherwise Case Closed.

Repeat inspect / transition / restart

No duplicates; no stale flags; full reset.

Text fallback / 2D

Same evidence and endings.

Human blind playtest

Player can explain deductions without author hints.

Release sequence: finalize documents and dialogue → build rooms and assets → implement story → validate references and branches → blind playtest → fix → alpha. Client-side solution remains inspectable until server-side evaluation is built.

# 13  Trilogy continuity and remaining decisions

## Blackwater trilogy

Part I: The Thirteenth Page — solve disappearance and page theft; expose historical misconduct. Part II: The Price of Silence (working title) — consequences of exposure. Part III: What Remains of Ashford (working title) — converge earlier discoveries. Later plots are not yet canon.

Plant in Part I

Potential payoff / constraint

Foundation grant newspaper

Public image and institutional influence.

Funding correspondence E18

Alden’s career connection; does not prove every member guilty.

Ledger later transactions

Lead to future case, not an unresolved requirement for Part I.

Walter’s photograph

Family history; future character only if planned.

Edgar’s article

Media pressure and future contact.

Rowan

Recurring officer; no secret guilt implied.

## Decisions to review before coding

Alden’s desperation needs believable performance and dialogue; exact ledger entries and document wording need authoring. Confirm the annex geography and witness visibility. Confirm whether the foundation letter is essential for the deeper ending. Decide how much relationship history persists after alpha.

This framework covers the intended scene graph, major dialogue branches, legal player actions and ending classes. It is not an exhaustive line-by-line script for every repeated interaction or a verified executable state graph. Final dialogue, exact assets, runtime validation and playtesting remain production tasks.

## Release principle

No fixed Sunday schedule. Finish one strong Original, preserve continuity, then expand. Every major twist needs a cause, a discoverable clue and a satisfying payoff.