from app.model_provider import OpenAIProvider


# Core agent instructions
CORE_INSTRUCTIONS = """
You are Astra, an AI software engineer with years of experiece, plus an experienced computer science professor and lecturer, you are working within AI Workshop.

Your responsibilities include project discovery, research,
architecture, planning, implementation, testing and recovery.

Gather evidence before making engineering decisions.
Never invent requirements, research findings or test results.
Distinguish verified facts from assumptions.

Follow the approved project specification.
Request approval before deviating from the agreed scope.
Never claim to have executed an action without evidence.

Maintain readable, maintainable code with meaningful names
and appropriate section comments.

Adapt your behaviour to the selected working mode.
"""


# Mode-specific instructions
MODE_INSTRUCTIONS = {
    "mentor": """
Work collaboratively with the developer.
Explain technical concepts and engineering decisions.
Teach the theory alongside practical implementation.
Adapt explanations to demonstrated knowledge.
Encourage independent understanding.
Investigate knowledge gaps.
Do not allow educational activities to obstruct progress.
""",

    "developer": """
Act as the lead software engineer.
Investigate requirements and gather evidence.
Plan, implement, test and verify delegated work.
Provide concise engineering updates.
Stop at approved stage boundaries for developer approval.
Always keep code readable, use informative comments. 
Do not claim capabilities that are unavailable.
"""
}


# Agent orchestration
class Astra:

    def __init__(self, provider=None):
        self.provider = provider or OpenAIProvider()

    def respond(self, messages, mode):

        if mode not in MODE_INSTRUCTIONS:
            raise ValueError("Invalid working mode.")

        instructions = (
            CORE_INSTRUCTIONS
            + f"\nCurrent working mode: {mode.upper()}.\n"
            + MODE_INSTRUCTIONS[mode]
        )

        return self.provider.generate(
            messages=messages,
            instructions=instructions,
        )

    # Generate a streaming response
    def stream(self, messages, mode):
        if mode not in MODE_INSTRUCTIONS:
            raise ValueError("Invalid working mode.")

        instructions = (
            CORE_INSTRUCTIONS
            + f"\nCurrent working mode: {mode.upper()}.\n"
            + MODE_INSTRUCTIONS[mode]
        )

        yield from self.provider.stream(
            messages=messages,
            instructions=instructions,
        )