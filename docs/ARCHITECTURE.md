# Solace architecture

State of the code as of 2026-12-04.

## Overview

A Godot 4.4 top-down game with 18 chattable NPCs. Walk up to one, press `;`, type, press Enter.
`Esc` closes the chat. Movement is WASD or arrow keys.

```
Godot (npcs/<id>.gd) --POST /talk {npc, message}--> Flask (backend/server.py:5000)
                     <-------- {reply} -----------        |
                                                          +--> npc_ai/ --> Ollama | GPT4All | Gemini
                                                          +--> npc_data/<id>/*.json
                                                          +--> conversations/<id>.json
```

## Backend

| File | Role |
|---|---|
| `server.py` | Flask `/talk` endpoint and `--llm` flag. Any error returns `"..."` and prints it. |
| `npc_ai/config.py` | Paths, models, tunables. Reads `backend/.env`. |
| `npc_ai/llm.py` | `ollama` (default, qwen3:14b), `local` (GPT4All Llama 3.2 3B, CUDA), `gemini` (ignores max tokens and temperature). |
| `npc_ai/dialogue.py` | The turn pipeline, trust, secret gating, reply cleanup. |
| `npc_ai/memory.py` | Scoring, retrieval, decay and boost, episodic extraction. |
| `npc_ai/prompts.py` | The reply prompt and the memory extraction prompt. |
| `npc_ai/storage.py` | All JSON input and output. |

### One turn (`dialogue.talk`)

1. Load the conversation (cached in the process after the first load).
2. Load identity, relationships, secrets.
3. `trust` = number of lines in the saved conversation (about 2 per exchange).
4. `memory.recall`: every memory loses 0.1 importance (floor 1), the top 5 gain 1 (cap 10), all are saved.
5. Append `Player: ...` and save.
6. Build the prompt: identity, relationships, 5 memories, unlocked secrets, unknowns, last 8 lines.
7. Generate (120 tokens, temperature 0.3), then cut text after a few known junk markers.
8. Append `Name: ...` and save.
9. When the line count is a multiple of 8, ask the LLM for new memories from the last 8 lines.
   This runs inside the request, so that reply arrives later (12 s against about 4 s in one test).

Retrieval score = 5 per tag found as a substring of the message
+ number of shared whitespace-separated words + 0.5 x importance.

### Data formats (`backend/npc_data/<npc_id>/`)

| File | Shape | Changes at runtime |
|---|---|---|
| `identity.json` | `name, age, occupation, bloodline, residence, personality[], daily_routine[], goals{public_goal, hidden_goal, deep_goal}, beliefs[]` | no |
| `relationships.json` | `[{name, relation, notes}]` | no |
| `secrets.json` | `{known_secrets: [{text, trust_required?}], unknowns: [str]}` | no |
| `memories.json` | `[{id, text, tags[], importance}]` | **yes** |

`conversations/<npc_id>.json` is a list of `"Speaker: text"` strings and also changes at runtime.
Both runtime files are tracked by git, so playing the game dirties the repo.

## Two casts

`npc_data/` is **the one the server loads**, and its names match the names shown in the game.
`npc_data_new/` is a Harappan-themed rewrite of the same 18 ids. Nothing reads it.

| npc_id | In game (`npc_data`) | `npc_data_new` |
|---|---|---|
| bran_otal | Satyapala | Bran Bhata |
| doran_teca | Bhumaka | Doran Kothar |
| elira | Ila | Elira |
| ena_naru | Revati | Ena Vrisha |
| fen_otal | Nagadatta | Fen Bhata |
| ikan_acol | Chapala | Ikan Sabha |
| kalen_sori | Kaladatta | Kalen Mudra |
| kiri_naru | Tarala | Kiri Vrisha |
| luma_acol | Lalita | Luma Sabha |
| mara_teca | Marisha | Mara Kothar |
| nara_xami | Nara | Nara Snana |
| noki_teca | Nandaka | Noki Kothar |
| ren_sori | Renu | Ren Mudra |
| roka_naru | Gopala | Roka Vrisha |
| sena_acol | Senaka | Sena Sabha |
| tarek_acol | Balamitra | Tarek Sabha |
| toma_xami | Vasu | Toma Snana |
| yara_otal | Kamala | Yara Bhata |

## Game side

| Path | Contents |
|---|---|
| `scenes/world.tscn` | The world: player, NPCs, animals, music. Start screen is `scenes/main_menu.tscn`. |
| `scripts/player.gd` | Four-direction movement; frozen while a text box has focus. |
| `npcs/<id>.gd`, `.tscn` | Random wandering, chat zone, HTTP call. The scripts are copies differing in `npc_id` and display name (`doran_teca.gd` differs slightly more). |
| `dialogue/dialogue.tscn`, `dialogue_player.gd` | Chat box and input line. |
| `animals/`, `scenes/dog*`, `scenes/cat*` | Wandering animals, no AI. |
| `audio_global.gd` | Autoload holding music volume and biome. |

Apparently unused (no references found): `scenes/harappan_map.tscn`, `dialogue/npc1_dialogue.json`.

## Known problems

Found by reading the code unless marked otherwise. None are fixed yet.

**Breaks things**
- `conversations/yara_otal.json` is 0 bytes (observed), so every message to Kamala returns `"..."`.
  Writes are not atomic, which is one way this can happen.
- An extracted memory without `tags` raises `KeyError` on every later turn for that NPC.
- `toma_xami` (Vasu) and `yara_otal` (Kamala) have no `trust_required`, so all secrets are open from the first line.
- The game sends one request per NPC at a time; a message typed while waiting is dropped.

**Limits how human the NPCs feel**
- Trust only counts messages. Insults raise it as much as kindness.
- Nothing about the player enters relationships; they never change.
- No time: memories have no timestamp, and decay is per turn with that NPC.
- Retrieval is keyword matching. The importance term makes every score positive, so 5 memories
  are always returned, and each retrieval makes the same ones more likely next time.
- Memories are only extracted every 4 exchanges; the remainder is never processed.
  Duplicates are detected by exact text only.
- One raw prompt asks the model to continue a transcript, so small models write the player's lines too
  (visible in `conversations/kiri_naru.json`).
- `deep_goal` is never put in the prompt.
- No emotion, mood, needs, plans or NPC-to-NPC contact. Daily routine is text only; movement is random.
- There is one player and one save.

**Housekeeping**
- `.godot/` and `backend/venv/` are still tracked by git despite `.gitignore`.
- `animals/fish.tscn` points to a texture folder spelled `Inca:Maya:Aztec` instead of `Inca_Maya_Aztec`.
- `npc_id` from the request is used in file paths unchecked (the server listens on localhost only).
