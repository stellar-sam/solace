"""Memory retrieval, importance drift and episodic extraction."""

import json
import re

from . import config, prompts, storage


def score_memory(query, memory):
    query = query.lower()
    score = sum(5 for tag in memory["tags"] if tag.lower() in query)
    score += len(set(query.split()) & set(memory["text"].lower().split()))
    return score + memory["importance"] * 0.5


def retrieve(query, memories):
    scored = [(score_memory(query, m), m) for m in memories]
    scored = [pair for pair in scored if pair[0] > 0]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [m for _, m in scored[: config.RETRIEVED_MEMORIES]]


def recall(npc_id, query):
    """Decay all memories, retrieve the best matches, reinforce them, save."""
    memories = storage.load_memories(npc_id)
    for m in memories:
        m["importance"] = max(m.get("importance", 5) - config.MEMORY_DECAY, 1)

    retrieved = retrieve(query, memories)
    for m in retrieved:
        m["importance"] = min(m["importance"] + 1, 10)

    storage.save_memories(npc_id, memories)
    return retrieved


def extract_json(raw):
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group())
    except ValueError:
        return None


def append_memories(npc_id, new_memories):
    existing = storage.load_memories(npc_id)
    existing_texts = {m["text"] for m in existing}
    next_id = max((m.get("id", 0) for m in existing), default=0) + 1

    for m in new_memories:
        if m["text"] in existing_texts:
            continue
        m["id"] = next_id
        next_id += 1
        m.setdefault("importance", 5)
        existing.append(m)

    storage.save_memories(npc_id, existing)


def remember_episode(npc_id, identity, conversation, generate):
    """Turn the latest conversation lines into long-term memories."""
    prompt = prompts.memory_prompt(identity, conversation[-config.EPISODE_SIZE :])
    try:
        data = extract_json(generate(prompt, max_tokens=400, temperature=0.2))
        new_memories = data.get("memories", []) if data else []
        if new_memories:
            append_memories(npc_id, new_memories)
    except Exception as e:
        print("Memory generation failed:", e)
