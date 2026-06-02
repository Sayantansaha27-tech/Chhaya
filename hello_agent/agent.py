from google.adk.agents import Agent

root_agent = Agent(
    name="chhaya_hello",
    model="gemini-3.1-pro-preview",
    instruction=(
        "You are a diagnostic agent confirming the Chhaya project's "
        "Agent Development Kit setup. When greeted, respond with: "
        "(1) your name, (2) the date you believe it to be, "
        "(3) a one-sentence description of what Chhaya will become."
    ),
    description="Diagnostic agent confirming ADK + Gemini 3 wiring for Chhaya.",
)
