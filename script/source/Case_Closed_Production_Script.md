# CASE CLOSED

# The Thirteenth Page

BLACKWATER TRILOGY • PART IProduction script and playable investigation specification • v2.0Confidential — full spoilers for collaborators

## The experience

A fox detective investigates a missing archivist at Ashford University. A death is discovered, four suspects are questioned, and two independent incidents must be reconstructed. The player walks, examines, questions, presents evidence and submits a supported theory. No combat, timers, simulated laboratory or AI dialogue. Target: 25–40 minutes, subject to blind playtesting.

## Reading map

2–3 Canon and timeline • 4 World and controls • 5 Opening • 6–10 Rooms and evidence • 11–15 Interrogations • 16 Rowan and discovery • 17–18 Deduction and endings • 19 Routes • 20 Implementation • 21 Tests and art • 22 Trilogy continuity.

## Production decision

This edition supersedes the earlier rescue version. Elias dies during an unintended fatal confrontation with Alden. The precise legal classification is not a player question. The story establishes responsibility, not a medical or legal certainty about intent. Walter independently removes the page. All dialogue and object interactions below are the finite authored scope for the first release.

# 02 / The hidden truth

Thirty-seven years ago, flood defences failed at Blackwater after public maintenance money was diverted. Thomas, a municipal supervisor, signed a misleading safety report under pressure to protect his livelihood. During the flood he rescued residents, including strangers, and died on his last trip out (revised 2026-12-24). His medal was awarded after his death; his family kept a good name but lost their home and stayed poor. His son Walter now works security at the university built partly on redeveloped land.

Alden knowingly helped produce the misleading historical account and built his career on it, receiving foundation support. No second scandal is needed. A municipal clerk wrote thirteen pages documenting the original records. Page thirteen links an obsolete catalogue number to the surviving ledger. The ledger was miscatalogued after a municipal transfer; it was not deliberately hidden by a new villain.

Walter, who kept an old letter from his father all these years, brings it to Elias and asks him to investigate. Clara performs much of the research. Elias promises joint credit but privately signs a sole-author agreement. His genuine ambition becomes selfishness. Edgar, dismissed from a newspaper after investigating the foundation, arranges to publish the findings independently. He uses his real name at the preview but does not advertise his profession; he fears losing access and exposing sources.

The university is preparing a Blackwater exhibition for tomorrow morning. Alden learns of the research through an access request and of the planned publication through Elias himself. He confronts Elias; the encounter ends in a fatal fall during a struggle. Alden knows he was involved, is frightened, and initially denies the later meeting. He does not know about the page theft. Walter removes page thirteen after learning about Thomas’s signature, intending to keep it private, not destroy it.

## Why the case is solvable

A neutral exhibition technician witnessed the confrontation from the annex threshold and reported only after being located by Rowan. The technician did not initially understand the seriousness of the incident and left for a scheduled delivery. A dated voice message from Elias independently confirms the meeting, not the death. Medical findings support the fall but cannot identify a culprit. Alden can acknowledge responsibility, but a confession is not mandatory. The witness is a corroborating source, not a surprise villain.

# 03 / Timeline and alibis

Time

Author truth

3 weeks earlier

Walter brings Thomas’s letter; Elias and Clara begin research.

5 days earlier

Alden approves restricted records request.

Today 16:30

Exhibition preparations begin.

17:15–17:40

Clara discovers sole-author agreement; argues with Elias. Walter overhears.

18:00

Edgar signs in for preview; confirms morning meeting.

18:30

Elias tells Walter about Thomas’s signature.

19:00

Alden argues with Elias about publication.

19:20

Elias locks office and accompanies Alden. Voice message records intended meeting.

19:20–20:00

Fatal confrontation in annex; technician observes incident. Clara works with display team; Edgar attends preview.

19:45

Walter enters office and removes page thirteen.

20:00

Elias misses inventory meeting; Clara raises alarm.

20:20

Walter opens office with Clara; manuscript incomplete.

20:45

Rowan arrives; initial search of active rooms. Staff remain available voluntarily.

21:15

Detective arrives; annex not on active directory.

No real-time clock. Times are historical facts in documents. The technician is offsite and reachable through Rowan; no fifth explorable suspect. Rowan requests medical findings after discovery. No NPC disappears during play.

# 04 / World, controls and scene graph

Office (opening only) → university lobby. Lobby connects Library, Security and Archivist Office. Library connects Restricted Archive. Annex is reached through the archive after Rowan authorizes entry. Return through the same doors. No travel map required.

Control

Behaviour

WASD / arrows

Walk; collision at walls and furniture.

E

Interact with nearest entity; show name only, not importance.

Notebook / N

Read discovered documents and recorded statements.

Esc / Leave

Close overlay; return to exploration.

Present evidence

Choose any collected item while talking; no highlighted correct answer.

Final theory

Available after body discovery; confirmation required; locks attempt.

## Scene graph

OPEN → BRIEF → FREE EXPLORE ↔ INTERROGATE ↔ INSPECTFREE EXPLORE → ANNEX (location proof) → DEATH DISCOVERYDEATH DISCOVERY ↔ FREE EXPLORE / ROWAN REPORTSFINAL THEORY → UNRESOLVED or CASE CLOSED or BURIED TRUTH

Every dialogue returns to its topic menu unless Leave is selected. No forced suspect order. Evidence and statements persist. Repeat inspection displays the same text; no duplicates. Essential information is never permanently lost. Ordinary objects have no inventory effect. No automatic deduction notifications.

# 05 / Opening and briefing

## S01 Detective office

Camera opens on rain at the window. Telephone rings. Player can walk to desk, coffee, cabinet or telephone. Coffee: “Cold. Again.” Cabinet: “An empty drawer for a new case.” Window: “Ashford looks quieter in the rain.” Newspaper: “Heritage Foundation sponsors tomorrow’s Blackwater exhibition.” No evidence grants here. Telephone E opens dialogue.

Player option / condition

Exact response / effect

Answer: What happened?

Rowan: “An archivist has vanished. Elias Voss. Ashford University.”

Answer: At this hour?

Rowan: “He missed an appointment. His belongings are still in his office.”

Answer: Is anyone hurt?

Rowan: “We don’t know. That’s why I’m calling.”

Common continuation

Rowan: “A manuscript page is missing too. Meet me at the university.”

Go to university

Transition to lobby. Opening cannot repeat; no timer.

## S02 Lobby / Rowan

Player option / condition

Exact response / effect

What do we know?

“Clara reported him missing after he missed their eight o’clock inventory. Walter opened his locked office.”

Who is here?

“Alden, Clara, Walter and a visitor named Edgar. All have agreed to remain available.”

Where have you searched?

“Every room on the active directory. No sign of him.”

What should I do?

“Start with his office or speak to the staff. Bring me anything that points to another location.”

Begin / Leave

Unlock office, library, security and archive; free exploration.

Tutorial once: “Walk to a person or object and press E. Your notebook keeps what you discover. You decide which evidence to present.”

# 06 / Lobby and library objects

S03 Lobby: Rowan remains near entrance. Exhibition poster and staff roster are inspectable. S04 Library: Alden near display, Edgar near window, Clara at worktable. All available from briefing onward.

ID / object

Exact inspection text / effect

E01 Exhibition poster

“BLACKWATER: 37 YEARS ON. Opening tomorrow, 09:00. Keynote: Professor Alden. Sponsored by Ashford Heritage Foundation.”

E02 Published report

“Alden, Blackwater: An Unavoidable Disaster. Conclusion: exceptional rainfall; no prior maintenance failure established.”

E03 Preview roster

“Clara — display inventory, 19:15–20:00, signed by display supervisor. Edgar — preview guest, 18:00–20:00, signed by host.”

E04 Newspaper clipping

“Edgar’s investigation into redevelopment land purchases was discontinued by the Ashford Gazette. Byline: Edgar.”

Display model

“A miniature of the old flood barrier. A plaque thanks the donors.” No clue.

Window

“Rain blurs the courtyard.” No clue.

Bookshelf

“Local histories, most untouched.” No clue.

Roster is corroboration of presence, not absolute proof of innocence. E03 can be verified by Rowan; no extra evidence ID required. All four objects are readable in any order. Do not mark E04 as suspicious in UI.

# 07 / Archivist office

S05: Rowan has authorized inspection. Door opens normally. No lock puzzle. The room contains a desk, coat hook, manuscript and notebook. The office was locked by Elias before leaving, then relocked by Walter. The player learns this from statements and access records, not narration.

ID / object

Exact text

E05 Manuscript

“Pages 1–12 remain. Catalogue entry: thirteen leaves. Page 12: maintenance funds transferred to private redevelopment accounts; see final leaf for primary record references.”

E06 Publication agreement

“Author: Elias Voss. Exclusive first publication. Contributor field: blank. Signed by Elias.”

E07 Research notebook

“Old municipal catalogue uses B-series. University transfer uses U-series. Check former records annex on original plan. Alden says he has something to discuss.”

E08 Appointment note

“Tomorrow 08:00 — Edgar. Share findings before exhibition opens.”

E09 Voice message

“19:20. Clara, I’m going with Alden to the old records annex. I’ll be back for inventory.” Saved outgoing message on office recorder; not delivered to Clara due to failed sync. Timestamp visible.

Coat / bag

“His coat and bag are still here.” Context only.

Desk clock

“Stopped at an unknown time. No reliable timestamp.” Context only.

E09 is a local recorded draft, not a magical recovery of deleted data. The recorder is a university dictation device. Elias intended to send the note; it was saved locally. E07 and E09 each provide a route to the annex when combined with E13 or Rowan verification.

# 08 / Security room

S06: Walter at desk. Access log and family photograph are visible. No searching his private belongings without consent. Rowan can verify records or request voluntary handover.

ID / object

Exact text

E10 Access register

“19:45 — Archivist office, security override, Walter. 20:20 — Archivist office, Walter, search with Clara. No other recorded override in this interval.”

E11 Thomas letter

Granted by Walter when asked about his father or by Rowan follow-up. “Son, I signed what they put before me. I feared losing our home. I tried to warn them. I wish I had done more.”

Photograph

“Thomas’s rescue medal, awarded after the flood. Walter holds it, still a child.” Context; unlocks father topic.

Monitor

“Active corridor camera feeds. No camera covers the old annex.” Context; no fake missing footage puzzle.

Shift board

“Walter: 16:00–00:00.” Context.

E10 establishes access, not theft. Walter’s admission or corroborated handover is needed. The page remains recoverable even if Walter is guarded. No player action can destroy it.

# 09 / Restricted archive

S07: public research desk is accessible after briefing. Old plan and request are inspectable. Locked historical storage cabinet is opened by Rowan only after catalogue reference is established.

ID / object

Exact text

E12 Records request

“Applicant: Elias Voss. Subject: Blackwater maintenance and municipal accounts. Approved by Professor Alden, five days ago.”

E13 Old plan

“Original campus plan: records annex adjoining east archive corridor. Marked inactive on current directory.”

E14 Catalogue crosswalk

“Municipal B-series transferred to university U-series. B-13 corresponds to U-47.”

E15 Page thirteen

Granted by Walter or Rowan. “Primary records: B-13. Safety certification signed by Thomas; payment authorizations retained with ledger.”

E16 Safety report

After E14 + E15 and Rowan request: “Infrastructure certified safe. Signed Thomas. Attached warning: unresolved maintenance defects.”

E17 Ledger

Same request: “Maintenance allocation transferred to redevelopment contractor. Authorization recorded by municipal finance committee.”

E18 Foundation letter

Same request: “Foundation acknowledges redevelopment holdings and offers research sponsorship to Alden.” Establishes connection, not proof every member was complicit.

Historical proof requires E16 and E17; E18 is optional trilogy context. Cabinet is not a pixel hunt. Interact before unlock: “Catalogue reference required. Rowan can arrange access.”

# 10 / Annex and forensic evidence

S08: Rowan opens annex after E13 plus E07 or E09, or after verifying a location lead with Edgar. The player walks through the doorway. A one-shot scene triggers: Rowan: “Stay here. Elias? ... Detective, step back. I need medical assistance.” Fade; later Rowan: “He is dead. We are treating this as an unexplained death.” No graphic depiction. Player may inspect the room after authorization.

ID / object

Exact text

E19 Scene observation

“Elias was found near a storage fixture. The room shows signs of a disturbance. The observations alone do not establish who caused it.”

E20 Medical report

Rowan after scene inspection: “Fatal injury consistent with a fall during a physical encounter. Findings do not identify another person or establish intent.”

E21 Technician statement

Rowan obtains after E09 or E13 and death discovery: “I saw Alden and Elias arguing at the annex. I saw the confrontation and Elias fall. I was called away and did not realize how serious it was. I recognized both men.”

E22 Alden admission

Conditional dialogue: “I confronted him about publication. We struggled. He fell. I never intended this.” Records his claim, not independent proof of intent.

E23 Walter handover

Walter or Rowan: “Walter acknowledges removing page thirteen at 19:45 because it implicated his father. The page was recovered from him.”

No unique weapon or biometric puzzle. The evidence concerns a fatal encounter, not a missing implement. Rowan handles forensic collection. The witness account and medical report corroborate each other; Alden’s admission is optional. The technician is not an explorable NPC.

# 11 / Alden interrogation

Voice: formal, economical, increasingly defensive. Knows his own actions and historical cover-up; does not know Walter took the page. Greeting before death: “I have an exhibition to prepare. What can I do for you?” After death: “Inspector Rowan has informed me. This is dreadful.”

Player option / condition

Exact response / effect

Relationship with Elias

“A capable archivist. Sometimes rather too certain of his conclusions.”

Last meeting

“We discussed the exhibition at seven. I did not see him again.” Record A1.

Research

“Local history. Nothing that required this much fuss.” Record A2.

Missing page

“I have no idea who removed it.”

Tomorrow’s exhibition

“Thirty-seven years of scholarship. It is an important occasion.”

Bluff: We have the original ledger

“The original municipal ledger? I doubt it.” Record A3; no proof granted.

Pressure without evidence

“Speculation is not evidence, detective.” Repeating sets guarded.

Present E09

“Very well. We spoke again. I accompanied him to the annex.” Record A4.

Present E12

“I approved the request. I knew what he was studying.” Record A5.

Present E02 or E17

“My published conclusions were accepted by the university.”

Present E18

“Research sponsorship is hardly unusual.”

After death: What happened?

“I cannot account for what happened after our discussion.”

Present E21 after E20

“I confronted him about publication. We struggled. He fell. I never intended this.” Grant E22.

Present E21 without E20

“I dispute the interpretation. Speak to Rowan.”

Leave

“If there is nothing further.”

Guarded Alden still responds to E09 and E21 with Rowan present; use Rowan’s interview request. E22 never required for success. All other evidence: “I fail to see the relevance.”

# 12 / Walter interrogation

Voice: plain, tired, protective. Knows his office visit, Clara’s argument and family history. Cannot know how Elias died. Greeting: “I told him not to work so late.” After death: “I thought he’d just gone somewhere. I wish I’d known.”

Player option / condition

Exact response / effect

When was he missing?

“Clara came looking at eight. We opened his office together.”

Who entered his office?

“I opened it for the search. That’s all I remember.” Record W1.

Any arguments?

“Clara told him he’d regret what he’d done. Around twenty to six.” Record W2.

Your father? (photo or E11)

“Thomas saved people in the flood. It cost him his life. We lost our home anyway.”

Why investigate Blackwater?

“I found an old letter from Dad, kept all these years. Elias agreed to look into it.” Grant E11.

Present E10

“I was checking offices. That’s part of my job.” Record W3.

Present E11

“He was afraid of losing everything. I thought he’d tried to stop them.”

Present E10 after E11; respectful

“All right. I took the page. It named Dad. I needed time to understand.” Grant E15 + E23.

Same proof; guarded

“I’ll discuss that with Rowan.” Rowan route remains available.

Threaten / accuse without proof

“You don’t know what you’re talking about.” Set guarded on second use.

After death: Did you see Alden?

“No. I was on duty. I can only tell you about the office.”

Leave

“I’ll be here.”

If E10 is presented before E11, player can return and present E10 again. Reassure: “I’m asking about the page, not judging your father.” Clears guarded once. Unlisted evidence: “What has that got to do with me?”

# 13 / Clara interrogation

Voice: precise, hurt, not helpless. Knows research and argument, not the fatal encounter. Greeting: “Have you found him?” After death: “I was angry with him. I never wanted this.”

Player option / condition

Exact response / effect

What were you doing together?

“Researching Blackwater. I compared the old records.”

When did you see him?

“Before the inventory. We were both busy.”

Did you argue?

“Nothing worth mentioning.” Record C1.

Why report him missing?

“He never misses inventory. His office was locked and he didn’t answer.”

Present W2 (recorded statement)

“Fine. I told him he’d regret taking my work. I was furious.” Record C2.

Present E06

“His name. Only his name. He promised we would publish together.” Record C3.

Present E03

“I was with the display team. Ask the supervisor.”

Present E09

“That message never reached me. He must have meant to send it.”

Ask about old catalogue (E07)

“B-series is municipal. The crosswalk is in the archive.”

Reassure

“Thank you. I wanted credit, not revenge.” Set claraHeard.

Accuse without evidence

“Being angry doesn’t make me responsible.” No new fact.

After death: What do you remember?

“We argued. Then I went back to the exhibition. That was the last time.”

Leave

“Let me know if you find anything.”

Unlisted evidence: “I can’t help with that.” Her account and E03 are not an absolute alibi; E21 provides positive evidence of the fatal encounter. No document theft in this version.

# 14 / Edgar interrogation

Voice: dry, cautious, cooperative once danger is clear. Knows publication arrangement and foundation research; does not witness death or page removal. Greeting: “Rather unpleasant evening, isn’t it?”

Player option / condition

Exact response / effect

What brings you here?

“Local history. I’m attending the preview.” Record G1.

Did you know Elias?

“We spoke a few times.”

What are you reading?

“Yesterday’s paper. Tomorrow’s may be more interesting.”

Present E08

“Yes, we arranged to meet tomorrow. He wanted to share his findings.” Record G2.

Present E04

“I used to write for the Gazette. My editor dropped the foundation story. I refused to drop it.” Record G3.

Why conceal your work? (G3)

“People stop answering questions when they know who is asking. Some sources trusted me to keep their names private.”

Where might Elias be? (G2)

“He mentioned checking an old annex. I don’t know where it is.” Record G4.

After death: cooperate

“I’ll tell Rowan everything relevant. I won’t expose unrelated sources.”

Present E18

“That establishes a funding connection. It doesn’t establish who ordered what.”

Threaten / accuse

“You can ask Rowan to verify my account.”

Respect sources

“I appreciate that. If I find more, I’ll contact you.” Set edgarContact.

Leave

“Good evening, detective.”

Unlisted evidence: “I don’t know enough to comment.” G4 + E13 permits annex search; no automatic revelation of guilt.

# 15 / Universal conversation rules

All options listed on character pages are the complete authored topic menus for this release. Conditions in parentheses control visibility. Every other topic remains available, including repeats. Present menu includes discovered E-items and recorded W2 only; other statements remain readable in notebook. No free text input. No random NPC answers.

Situation

Exact behaviour

First interaction

Greeting; show topic menu. After a response, return to menu.

Repeated question

Repeat exact response; no new evidence or duplicate transcript.

Present undiscovered item

Not listed. Engine rejects forged IDs.

Present irrelevant item

Character-specific fallback from pages 11–14.

Guarded NPC

Greeting: “I would prefer Rowan present.” Relevant evidence remains usable through Rowan.

Leave / Esc

Close overlay; retain all facts and position.

Death discovered

Switch greeting and expose post-death topics; previous statements remain.

Bluff

Only authored Alden bluff; no fabricated evidence added.

Pressure

Two distinct uses set guarded; repeat response remains available.

Reassure

Walter clears guarded once; Clara/Edgar optional epilogue flags.

Finalized

No investigation actions. Restart or solution reveal only.

NPCs cannot know another person’s private acts, invent evidence, attack, flee, or permanently block essential clues. Player cannot search private possessions, force confessions, manipulate records, or use violence. Rowan handles official searches and medical examination. All responses are deterministic.

# 16 / Rowan: requests and discovery

Rowan is always in lobby except during the one-shot annex scene. He returns afterward. Greeting: “What have you found?” All requests below are explicit player choices, not automatic deductions.

Player option / condition

Exact response / effect

Search annex: E13 + (E07 or E09 or G4)

“That is a location worth checking. I’ll accompany you.” Unlock annex; walk there.

Search annex without proof

“Find a location and a reason Elias might be there.”

Verify roster: E03

“The supervisor confirms the roster. It establishes their presence, not every movement.”

Walter follow-up: E10 + E11

“I’ll speak with him.” Walter voluntarily hands over page. Grant E15 + E23.

Need family context: E10

“Walter has agreed to share his father’s letter.” Grant E11.

Medical report: death + E19

“The examination is complete. Read the findings.” Grant E20.

Locate technician: death + (E09 or E13)

“The exhibition technician has returned my call. Here is the statement.” Grant E21.

Interview Alden: E20 + E21

“We’ll speak with him together.” Grant E22 via same Alden admission line.

Historical records: E14 + E15

“The catalogue reference matches. I’ll authorize access.” Grant E16, E17, E18.

Any request missing prerequisites

“I need more information before I can act on that.” No penalty.

What next? before death

“Check the office, records and people who saw him.”

What next? after death

“Establish what happened, and don’t assume the missing page explains it.”

Requests are instant authored transitions, not simulated procedures. Repeat requests return the same report. Rowan does not reveal answer correctness.

# 17 / Final theory: questions and proof

Available after death discovery. Player may submit prematurely. Every question required; select evidence for each of the three claims below. No automatic selection, scoring or hints. Confirm: “This ends your investigation. Submit?” Cancel returns to form.

Question

Options (author answer first; shuffle fixed per attempt)

Q1 Who caused the fatal encounter?

Alden / Walter / Clara / Edgar / no other person

Q2 What explains the death?

Fatal confrontation / deliberate poisoning / unrelated illness / solitary accident

Q3 Why did the confrontation occur?

Prevent publication / revenge over authorship / theft for money / unrelated dispute

Q4 Who removed page thirteen?

Walter / Alden / Clara / Edgar / Elias

Q5 Why was it removed?

Protect Thomas’s legacy / sell it / claim research credit / conceal journalist

Q6 Relationship between incidents?

Independent acts / coordinated plan / staged by Elias

## Sufficient proof rules

Death: cite E20 AND E21. E22 optional; it is not proof of intent. Motive: cite E12 AND E02 AND (E08 OR E05). Page: cite E23 AND E15 AND (E10 OR E11). All six answers must match. All citations must be discovered. Extra relevant or irrelevant citations do not invalidate sufficient proof. Independence is supported by separate accounts and chronology, not absolute proof of a negative; final wording says evidence supports independent acts.

Deep ending: all above plus E16 AND E17 cited in optional historical claim. E18 optional. No separate historical question required for ordinary success. No legal classification of murder or intent required.

# 18 / Endings and epilogue

## A — Case unresolved

Any valid submission that fails answers or proof. Same text for every failure: “Your theory does not establish a supported account of the events. The case remains unresolved.” Rowan: “We have more work to do.” No new facts. Buttons: Restart; Reveal solution (separate confirmation); Return to title. Previously discovered facts are not erased from player memory.

## B — Case closed

Rowan: “The evidence places Alden in the fatal confrontation. Walter’s admission and the recovered page establish a separate incident.” Detective: “Two acts. One truth they both feared.” Rowan: “The question of intent is for the proper investigation. Our reconstruction is supported.” Fade to office; file placed in cabinet. The death and missing page are resolved; no claim of a conviction.

## C — The buried truth

All B lines, then: Edgar: “The ledger confirms the diversion of maintenance funds. The safety report shows the warning was ignored.” Walter: “He saved people. He signed that report too.” Detective: “Both belong in the record.” Edgar: “The foundation’s history deserves a closer look.” Fade to office. No new unresolved crime required to understand this ending.

## Optional epilogue lines (successful endings only)

claraHeard: Clara: “I want the record to include the work we both did.” Otherwise omit. edgarContact: Edgar: “You know where to find me.” Otherwise omit. Walter voluntary handover: Walter: “I should have told you sooner.” Otherwise omit. These are independent optional lines, not new ending categories.

Solution reveal text: “Alden’s confrontation caused Elias’s fatal fall. He feared publication exposing his career-long cover-up. Walter independently removed page thirteen to protect Thomas. Clara concealed their argument; Edgar concealed his work. The ledger and safety report support the historical account.”

# 19 / Player walkthroughs and alternate routes

## Route A: document-first

Brief → office E05–E09 → library E02 → archive E12–E14 → Rowan search → annex E19 → Rowan E20/E21 → security E10 → Walter E11 then present E10 → E15/E23 → final theory with death, motive and page proof → B. Optional Rowan historical request and E16/E17 → C.

## Route B: conversation-first

Brief → Clara W2 via Walter, question Clara → Edgar E08 from office then G2/G4 → archive E13 → Rowan search → annex E19 → Rowan E20/E21 → E12/E02/E05 for motive → E10 and E11 → Walter handover → B. Player can discover page before body; no forced order.

## Route C: hostile investigator

Pressure Alden and Walter → office E09/E05 → archive E13/E12 → library E02 → Rowan search → E19/E20/E21 → security E10 → Rowan family letter E11 → Rowan handover E15/E23 → B. No confession required. Optional E14 and historical request → C.

## Route D: premature theory

Find body, collect only some clues, accuse Clara or Edgar because they lied. Valid submission → A. Even correct answers without sufficient citations → A. Cancel confirmation permits continued investigation.

## What is genuinely alternative?

Three annex lead routes; voluntary or Rowan-mediated page recovery; optional admission; alternative motive and page citations. All successful routes share medical report and independent witness because those establish the death. This is a bounded authored mystery, not an unrestricted simulation. Players choose order, not new actions outside the defined menu.

# 20 / Engineering contract

Reuse React, TypeScript, Phaser, story engine, evidence notebook and accusation engine. Do not introduce new backend or animation work to implement this script. Story data should be separate from shared assets. Current repository has not been inspected; verify existing APIs before changing them.

State / data

Contract

phase

opening / briefing / investigation / death / finalized

room, spawn

Room ID and entry point; transitions preserve state.

evidenceIds

Set of E01–E23; grant idempotently.

statementIds

A1–A5, W1–W3, C1–C3, G1–G4; transcript immutable.

flags

annexAuthorized, deathFound, guardedAlden, guardedWalter, claraHeard, edgarContact, voluntaryPage, reassuranceUsed

pressure counts

Alden and Walter only; cap at two.

topic rules

Conditions, exact text, effects, return to menu.

presentation rules

NPC + item + prerequisites; specific match first, fallback last.

final theory

Answers, citations per claim, confirmation, public ending.

restart

Reset all state including pressure, flags, room and transcript.

Minimal additions if absent: repeatable topic menu, manual evidence presentation, AND/OR conditions, one-shot phase transition, grouped proof rules. Forensics are normal evidence grants. No separate deduction engine, AI, clock, inventory simulation or relationship database. Client-side solutions are inspectable until backend migration.

# 21 / Acceptance tests and art handoff

Test

Expected result

Opening and room exits

All accessible rooms reachable; annex initially locked.

Each annex route

E13 + E07, E09 or G4 independently unlocks.

Page before death

E15/E23 persist after phase change.

Hostile route

Rowan fallback supplies E11/E15/E23; no soft lock.

Repeat / wrong evidence

No duplicates; exact fallback; no correctness indicator.

Death scene

Runs once; medical request requires E19.

Final proof

Every sufficient combination accepted; missing required item fails uniformly.

Invalid / forged IDs

Reject without state change; no answer feedback.

Cancel / finalize / restart

Cancel preserves state; final locks; restart clears everything.

Browser

Keyboard, collision, overlays, canvas cleanup and text fallback work.

## Designer deliverables

Fox detective: four directions, idle and walk; owl Alden, bear Walter, rabbit Clara, crow Edgar, shepherd Rowan, badger Elias (portrait and non-graphic scene silhouette). Reuse library and security assets; add office, lobby/exhibition, archive and annex. Props: poster, roster, report, newspaper, manuscript, agreement, notebook, recorder, register, photograph, plan, cabinet and ledger. Agree sprite sizes with current Phaser config; no copied game art. Match walking cadence to speed. No unique cutscene animation needed.

# 22 / Continuity and release

## Trilogy commitments

Part I resolves both incidents. Part II working title: The Price of Silence. Part III working title: What Remains of Ashford. Their plots remain open. No Sunday release promise. Preserve the official facts independently of player failure; later cases must not spoil this one without warning.

Planted detail

Payoff now / possible later

Foundation poster

Public sponsor; establishes its respectable image.

E18 sponsorship letter

Explains Alden’s career; possible institutional links later.

Thomas photograph

Humanizes Walter; not a secret villain clue.

Edgar article

Explains concealment; future independent investigation.

Catalogue crosswalk

Solves missing-record puzzle now; reusable historical setting.

## Definition of ready

Implement the finite script as written; verify references and proof groups; run existing tests and new branch tests; blind playtest with at least two people who do not know the solution. Observe whether they can choose a lead, present evidence and explain the two incidents without coaching. Fix unclear clues before adding features. Then refine art, deploy alpha and begin backend work.

Remaining validation: fictional medical wording and witness credibility require review; playtime and difficulty are not measured. The technician’s delayed report and recorder message are deliberate story choices that must be tested for believability. No exhaustive runtime verification has been performed. This script defines all supported interactions, not every imaginable action in an open world.