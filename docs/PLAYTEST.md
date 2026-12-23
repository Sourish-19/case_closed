# Playtest log: The Thirteenth Page (2026-12-22)

How this was tested: an automated sweep of every room (the fox walked every reachable floor tile and tried every object, person and door) plus four scripted playthroughs to the endings. This finds things a player cannot do; it cannot judge whether something *feels* clear. A real blind playtest with someone new is still worth doing.

## Broken, now fixed

| # | Where | Problem a new player would hit | Fix |
|---|---|---|---|
| 1 | Corridor | **Exhibition poster (E01) and Staff roster (E03) could never be examined.** The bench in front of the noticeboard kept the fox out of their reach, and Rowan stood on the one strip of floor below it. | Their reach now extends to the floor in front of the bench; Rowan moved 50 px right (still by the entrance). |
| 2 | Library | **Newspaper clipping and the Window could not be reached, and Clara could not be talked to.** Edgar's new spot under the windows blocked the only walkway behind the reading tables. | Edgar moved along the same strip, still under the windows, past the newspaper. |
| 3 | Security room | **Shift board could never be examined.** The cabinet below it kept the fox out of reach; Walter's and the door's prompts covered the rest. | Its reach extends to the floor in front of the cabinet. |
| 4 | All rooms | A nearby person always took the prompt from objects next to them. | Standing squarely in front of an object now shows the object, unless someone is right beside you. |
| 5 | Library | The only exit's prompt never showed (Alden's prompt won, and the doorway was 2 px out of reach). | Doorways win when you stand in them; each door measures where the fox can actually stand. |
| 6 | Annex | No way behind the table; the fox walked over the books, lantern and box stack. | Walkway opened; books and lantern cover the fox; box stack blocks properly. |
| 7 | Library | Librarian stood inside a table and could not be talked to. | Moved clear of the table; nearby people beat the doorway's edge. |

Result after the fixes: **40 of 40** objects, people and doors reachable across all six rooms; all four routes reach their endings; no script errors; every spoken line has a recording.

## Worth watching in a human playtest (not bugs)

- **What to do after the briefing.** The only guidance is Rowan's "What should I do?" answer. If testers wander, a short objective line in the notebook would help.
- **Evidence on the noticeboard** sits behind a bench; players may not think to stand right in front of it. Watch whether testers find E01/E03 without help.
- **The locked annex door** now has a spoken line, but the route to unlocking it (Rowan's requests) depends on players returning to Rowan. Watch for testers who never go back.
- **Touch players** advance dialogue by tapping the box and pick answers by tapping them; the d-pad and E hide during dialogue. Check this feels natural on a real phone.
- **Voices**: none of the 136 takes have been listened to in context. A listening pass is the next step.
