"""One conversation turn: player message in, NPC reply out."""

from . import config, memory, prompts, storage

_conversations = {}  # npc_id -> list of "Speaker: text" lines


def clean_reply(reply):
    for marker in ("(Note:", "Please continue", "Also, please"):
        reply = reply.split(marker)[0]
    return reply.strip()


def available_secrets(secrets, trust):
    return [s for s in secrets["known_secrets"] if trust >= s.get("trust_required", 0)]


def talk(npc_id, message, generate):
    if npc_id not in _conversations:
        _conversations[npc_id] = storage.load_conversation(npc_id)
    conversation = _conversations[npc_id]

    if not message:
        return "..."

    identity = storage.load_identity(npc_id)
    relationships = storage.load_relationships(npc_id)
    secrets = storage.load_secrets(npc_id)
    # Trust is just the number of lines saved before this message.
    trust = len(storage.load_conversation(npc_id))
    retrieved = memory.recall(npc_id, message)

    conversation.append(f"Player: {message}")
    storage.save_conversation(npc_id, conversation)

    prompt = prompts.reply_prompt(
        identity,
        relationships,
        available_secrets(secrets, trust),
        secrets["unknowns"],
        retrieved,
        conversation[-config.CONTEXT_LINES :],
    )
    reply = clean_reply(generate(prompt, max_tokens=120, temperature=0.3))

    conversation.append(f"{identity['name']}: {reply}")
    storage.save_conversation(npc_id, conversation)

    if len(conversation) % config.EPISODE_SIZE == 0:
        memory.remember_episode(npc_id, identity, conversation, generate)

    return reply
