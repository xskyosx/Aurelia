"""UG-013's three cooperating software roles; not physical CPU cores."""
from dataclasses import dataclass

@dataclass
class LunaInputCore:
    name: str = "LUNA"
    def accept(self, payload):
        if payload is None:
            raise ValueError("LUNA: input payload cannot be None")
        return payload

@dataclass
class AdaVerificationCore:
    name: str = "ADA"
    def verify_range(self, value, low, high):
        if not low <= value <= high:
            raise ValueError(f"ADA: {value} outside [{low}, {high}]")
        return True

@dataclass
class AuroraComputeCore:
    name: str = "AURORA"
    def summarize(self, values):
        values = list(values)
        if not values:
            raise ValueError("AURORA: cannot summarize empty data")
        return {"count": len(values), "minimum": min(values), "maximum": max(values)}
