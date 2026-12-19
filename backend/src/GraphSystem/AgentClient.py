import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import (
    Agent,
    OpenAIChatCompletionsModel,
    Runner,
    set_default_openai_api,
    set_tracing_disabled,
)

load_dotenv()

NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
DEFAULT_NVIDIA_MODEL = os.getenv("NVIDIA_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b")

# Disable OpenAI Agents SDK tracing globally
set_tracing_disabled(True)
# NVIDIA NIM implements the Chat Completions API (not the Responses API)
set_default_openai_api("chat_completions")


def get_nvidia_client() -> AsyncOpenAI:
    """Create an AsyncOpenAI client configured for NVIDIA NIM."""
    api_key = os.getenv("NVIDIA_API_KEY")
    if not api_key:
        raise ValueError(
            "Missing NVIDIA_API_KEY environment variable. "
            "Set it in backend/.env or your shell environment."
        )
    return AsyncOpenAI(
        base_url=NVIDIA_BASE_URL,
        api_key=api_key,
    )


def create_agent(
    name: str,
    instructions: str = "",
    model: str = DEFAULT_NVIDIA_MODEL,
) -> Agent:
    """Create an OpenAI Agents SDK Agent backed by NVIDIA NIM (no tools)."""
    client = get_nvidia_client()
    return Agent(
        name=name,
        instructions=instructions,
        model=OpenAIChatCompletionsModel(
            model=model,
            openai_client=client,
        ),
    )


async def run_agent(
    name: str,
    prompt: str,
    instructions: str = "",
    model: str = DEFAULT_NVIDIA_MODEL,
) -> str:
    """Run an NVIDIA-backed Agent asynchronously and return its final text output."""
    agent = create_agent(
        name=name,
        instructions=instructions,
        model=model,
    )
    result = await Runner.run(agent, prompt)
    return str(result.final_output)
