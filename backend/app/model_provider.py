from openai import OpenAI

from app.config import AI_MODEL, OPENAI_API_KEY


# OpenAI model provider
class OpenAIProvider:

    def __init__(self, model: str | None = None):
        # Temporary configuration diagnostics
        print("Configured model:", repr(AI_MODEL), flush=True)
        print("Provider file:", __file__, flush=True)
        if not OPENAI_API_KEY:
            raise ValueError("OpenAI API key is missing.")

        if not AI_MODEL:
            raise ValueError("AI model is not configured.")

        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = model or AI_MODEL

    # Generate a model response
    def generate(self, messages, instructions):
        response = self.client.responses.create(
            model=self.model,
            instructions=instructions,
            input=messages,
        )

        return response.output_text

    # Stream model responses
    def stream(self, messages, instructions):
        with self.client.responses.create(
            model=self.model,
            instructions=instructions,
            input=messages,
            stream=True,
        ) as events:
            for event in events:
                if event.type == "response.output_text.delta":
                    yield event.delta

                elif event.type == "response.completed":
                    return

                elif event.type in (
                    "response.failed",
                    "response.incomplete",
                    "error",
                ):
                    raise RuntimeError("Model streaming failed.")

        raise RuntimeError("Stream ended unexpectedly.")

    # Generate validated structured data
    def generate_structured(
        self,
        messages,
        instructions,
        output_schema,
    ):
        response = self.client.responses.parse(
            model=self.model,
            instructions=instructions,
            input=messages,
            text_format=output_schema,
        )

        if response.status != "completed":
            raise RuntimeError(
                "Structured generation did not complete."
            )

        result = response.output_parsed

        if result is None:
            raise RuntimeError(
                "Model returned no valid structured output."
            )

        return result