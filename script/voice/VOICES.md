# Voice lines for CASE CLOSED (VoiceStudio)

All 126 spoken lines are in **`lines.csv`** (open it in Excel or Google Sheets): file name, character, mood, the exact line, and where it is heard.
Until a line has a recording, the game plays the character's blip voice instead, so you can record in any order.

## Before you start: pick a commercial-safe model
VoiceStudio's default model (OmniVoice) is **non-commercial only (CC-BY-NC)**. In the Model Manager, pick a model whose licence allows commercial use, and keep the same model for every character so the cast sounds like one production. Never clone a real person's voice without their written consent. If the game goes on Steam, declare AI-generated voice in the content survey.

## The cast (use these with Voice design, then reuse each voice for all of that character's lines)
| Character | Voice design prompt | From the script |
|---|---|---|
| **The Detective** (fox, narrator) | Dry, observant private detective in his late thirties. Warm low-mid voice, understated, a hint of wry humour, never theatrical. Narration should sound like a quiet late-night recollection. | observant, dry humour |
| **Rowan** (German shepherd, police inspector) | Practical, patient senior inspector in his fifties. Calm, steady, low voice, few words, reassuring authority. | practical, patient, concise |
| **Alden** (professor) | Formal, precise academic in his sixties. Measured, economical delivery that turns clipped and defensive under pressure. | formal, economical, increasingly defensive |
| **Walter** (security guard) | Plain-spoken night watchman in his fifties. Tired, gravelly, protective, working-class warmth. | plain, tired, protective |
| **Clara** (archivist) | Precise young researcher in her late twenties. Clear, articulate, hurt but composed, never helpless. | precise, hurt, not helpless |
| **Edgar** (journalist) | Dry, cautious investigative journalist in his forties. Wry, guarded, careful with words, warms up when trust is earned. | dry, cautious, cooperative once danger is clear |

The **mood** column (neutral, concerned, sad, think, determined…) is the line's direction: use it to choose the take.

## Saving the files
- Save each take as exactly the name in the **file** column, for example `rowan_1a2b3c4d.ogg`, into that character's folder: **`assets/audio/voice/<character>/`** (the part of the name before the code, e.g. `assets/audio/voice/rowan/rowan_1a2b3c4d.ogg`). `.ogg`, `.mp3` and `.wav` all work.
- One line per file, with no long silence before or after.
- Keep levels even across the cast (aim for about −16 LUFS if VoiceStudio offers loudness; otherwise just keep it consistent).
- Refresh the game: the line plays as its text appears, the music dips underneath, and pressing E skips it.

## If a line's wording changes
Each file name is made from the exact words of its line. If a line is edited, its old file stops matching, the game falls back to the blip voice for that line, and `lines.csv` is regenerated with the new name. So the game can never play an outdated recording.

## Where to start
Record these first; they matter most:
1. **Backstory** (16 lines, the Detective): rows marked "Backstory".
2. **Phone call** and **Lobby briefing** (Rowan).
3. **Annex discovery** (Rowan).
4. **Endings A, B, C** and **Epilogue**.

That is about 35 lines. Then the four suspects' conversations.
