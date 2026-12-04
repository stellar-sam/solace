# Solace

A top-down 2D Godot game exploring human-like NPCs with memory, personality, relationships and secrets.
Playable build: https://stellar-sam.itch.io/solace

## Run

1. Start the NPC server:

   ```powershell
   cd backend
   python -m venv venv                       # first time only
   venv\Scripts\python.exe -m pip install -r requirements.txt
   venv\Scripts\python.exe server.py         # Ollama, needs: ollama pull qwen3:14b
   ```

   Other models: `--llm local` (GPT4All, put the `.gguf` file in `backend/models/`)
   or `--llm gemini` (put `GEMINI_API_KEY=...` in `backend/.env`).

2. Open the project in Godot 4.4 or later and run it.

Walk with WASD or arrows. Near an NPC press `;` to chat, Enter to send, `Esc` to close.

If port 5000 is busy: `netstat -ano | findstr :5000`, then `taskkill /PID <pid> /F`.

## Documentation

- [Architecture and known problems](docs/ARCHITECTURE.md)
- [True NPC plan](docs/TRUE_NPC_PLAN.md)
