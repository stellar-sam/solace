"""All JSON file reading and writing."""

import json

from . import config


def _read(path, default=None):
    """Read JSON. A missing file returns `default`, or raises if there is none."""
    if default is not None and not path.exists():
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _npc_file(npc_id, name):
    return config.NPC_DATA_DIR / npc_id / f"{name}.json"


def load_identity(npc_id):
    return _read(_npc_file(npc_id, "identity"))


def load_relationships(npc_id):
    return _read(_npc_file(npc_id, "relationships"), default=[])


def load_secrets(npc_id):
    return _read(_npc_file(npc_id, "secrets"), default={"known_secrets": [], "unknowns": []})


def load_memories(npc_id):
    return _read(_npc_file(npc_id, "memories"))


def save_memories(npc_id, memories):
    _write(_npc_file(npc_id, "memories"), memories)


def load_conversation(npc_id):
    conversation = _read(config.CONVERSATIONS_DIR / f"{npc_id}.json", default=[])
    return conversation if isinstance(conversation, list) else []


def save_conversation(npc_id, conversation):
    _write(config.CONVERSATIONS_DIR / f"{npc_id}.json", conversation)
