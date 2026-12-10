"""
03 — Tools, and running the agent loop BY HAND

Key ideas:
  - @tool turns a normal function into a tool. The docstring is the description the
    model reads; type hints become the input schema. Write good docstrings!
  - bind_tools() tells the model the tools exist. The model does NOT run them.
    It only replies with a *request*: "please call get_fare with city=Karachi, km=12".
  - YOU (or an agent) run the tool and send the result back as a ToolMessage.

After this file, 06_create_agent.py will feel obvious: it just automates this loop.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from common.llm import get_model
from langchain.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage


@tool
def get_fare(city: str, km: float) -> str:
    """Estimate a RideEase Mini fare in PKR for a trip of `km` kilometres in `city`."""
    base, per_km = 150, 55
    return f"Estimated fare in {city}: {int(base + per_km * km)} PKR"


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return f"It's 31°C and humid in {city}."  # fake data, fine for learning


# What the model actually sees about a tool:
print("TOOL NAME:", get_fare.name)
print("TOOL DESCRIPTION:", get_fare.description)
print("TOOL SCHEMA:", get_fare.args)

tools = {"get_fare": get_fare, "get_weather": get_weather}
model = get_model(temperature=0).bind_tools(list(tools.values()))

messages = [HumanMessage("How much is a 12 km ride in Karachi, and is it hot there?")]

# ---- The agent loop, by hand ----
for step in range(5):  # safety cap — never loop forever (you'll see why in Phase 2)
    ai_msg = model.invoke(messages)
    messages.append(ai_msg)

    if not ai_msg.tool_calls:          # no tool requested → this is the final answer
        print("\nFINAL ANSWER:", ai_msg.content)
        break

    for call in ai_msg.tool_calls:     # the model may request several tools at once
        print(f"\nSTEP {step}: model wants {call['name']}({call['args']})")
        result = tools[call["name"]].invoke(call["args"])
        print("   tool returned:", result)
        # tool_call_id links the result to the request it answers
        messages.append(ToolMessage(content=result, tool_call_id=call["id"]))
