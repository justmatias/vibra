class ErrorLLMClient:
    async def generate(self, prompt: str) -> str:  # pylint: disable=no-self-use
        raise RuntimeError("LLM unavailable")
