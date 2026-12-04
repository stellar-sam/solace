# Solace

A top-down 2D Godot game exploring human-like NPCs with memory, personality, relationships and secrets.
Playable build: https://stellar-sam.itch.io/solace

## Run

1. Start the NPC server (Windows):

   ```powershell
   cd backend
   py -m venv .venv                              # first time only
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   .venv\Scripts\python.exe server.py            # local model
   ```

   Local model: put `Llama-3.2-3B-Instruct-Q4_0.gguf` in `backend/models/`.
   Gemini instead: `server.py --llm gemini`, with `GEMINI_API_KEY=...` in `backend/.env`.

2. Open the project in Godot 4.4 or later and run it.

Walk with WASD or arrows. Near an NPC press `;` to chat, Enter to send, `Esc` to close.

## Documentation

- [Architecture and known problems](docs/ARCHITECTURE.md)
- [True NPC plan](docs/TRUE_NPC_PLAN.md)