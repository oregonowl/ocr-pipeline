"""Schneller Smoke-Test: Prüft Verbindung zum Gemini-API via AGY SDK."""
import asyncio
from google.antigravity import Agent, LocalAgentConfig


async def main():
    config = LocalAgentConfig(system_instructions="Du bist ein OCR-Assistent.")
    async with Agent(config) as agent:
        resp = await agent.chat("Sag kurz Hallo.")
        async for chunk in resp:
            print(chunk, end="", flush=True)
    print()


if __name__ == "__main__":
    asyncio.run(main())
