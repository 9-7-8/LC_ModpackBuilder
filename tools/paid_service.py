"""Mods that need a paid service to work (her standing rule, 2026-12-05: "tag Wendigos Voice Cloningb as "needs paid
api key" and hide it by default. this is the standing rule for anything else that needs some kind of paid service to
work"). derive.py tags these `paid-api`; the page hides them by default under their own toggle. Each entry: why
(Claude's reading of the mod's README, 2026-12-05). Check every new mod that talks to an outside AI/voice/cloud service."""

PAID = {
    "Tim_Shaw/Wendigos_Voice_Cloning": "voice cloning and real-time replies need an ElevenLabs subscription ($5 tier or better); the rest needs Gemini/Azure API keys",
    "Tim_Shaw/VoiceBox": "a framework for AI services (ElevenLabs, Azure, Gemini...); does nothing without their API keys (used by Wendigos Voice Cloning)",
}
