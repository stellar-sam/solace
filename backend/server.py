"""HTTP entry point used by the Godot game.

    python server.py                 # Ollama (default)
    python server.py --llm local     # GPT4All, model file in models/
    python server.py --llm gemini    # needs GEMINI_API_KEY
"""

import argparse

from flask import Flask, jsonify, request

from npc_ai import config, dialogue, llm


def create_app(generate):
    app = Flask(__name__)

    @app.route("/talk", methods=["POST"])
    def talk():
        try:
            data = request.json
            npc_id = data.get("npc")
            if not npc_id:
                return jsonify({"reply": "Invalid NPC."})
            message = data.get("message", "").strip()
            return jsonify({"reply": dialogue.talk(npc_id, message, generate)})
        except Exception as e:
            print("ERROR:", e)
            return jsonify({"reply": "..."})

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Solace NPC server")
    parser.add_argument("--llm", choices=llm.PROVIDERS, default=config.LLM_PROVIDER)
    args = parser.parse_args()
    create_app(llm.PROVIDERS[args.llm]()).run(port=config.PORT)
