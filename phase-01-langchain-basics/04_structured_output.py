"""
04 — Structured output

Key idea: instead of parsing free text with regex, describe the shape you want as a
Pydantic class. You get back a validated Python object.

This is how you'd build: form extraction, classifiers, graders (used in Phase 2!),
or anything whose output feeds into code instead of a human.
"""

import sys
from pathlib import Path
from typing import Literal

sys.path.append(str(Path(__file__).resolve().parents[1]))
from common.llm import get_model
from pydantic import BaseModel, Field


class RideRequest(BaseModel):
    """A ride booking extracted from a user's message."""
    pickup: str = Field(description="Pickup location")
    dropoff: str = Field(description="Drop-off location")
    passengers: int = Field(description="Number of passengers, default 1")
    car_type: Literal["mini", "ac", "bike"] = Field(description="Requested vehicle type")


model = get_model(temperature=0)
extractor = model.with_structured_output(RideRequest)

msg = "bhai need an AC car from FAST NUCES to Dolmen Mall Clifton, we're 3 people"
ride = extractor.invoke(msg)

print(type(ride).__name__)   # RideRequest — a real object, not text
print(ride)
print("Passengers + 1 =", ride.passengers + 1)  # it's an int; you can do maths on it


# A tiny classifier. This is exactly the shape of the "grader" in Phase 2.
class Relevance(BaseModel):
    relevant: bool = Field(description="True if the document helps answer the question")
    reason: str = Field(description="One short sentence explaining the decision")


grader = model.with_structured_output(Relevance)
verdict = grader.invoke(
    "Question: What is the cancellation fee?\n"
    "Document: Riders can share their live location with 3 trusted contacts."
)
print("\nGRADER:", verdict)
