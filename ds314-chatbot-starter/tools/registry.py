"""Declare each callable tool once. Its schema also validates incoming arguments."""

from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel, ConfigDict, Field

from tools.fishing import catch_size, closed_season, protected_species
from tools.retrieval import search
from tools.verdict import can_i_catch


@dataclass(frozen=True)
class Tool:
    description: str
    inputs: type[BaseModel]
    run: Callable

    def declaration(self, name):
        return {
            "name": name,
            "description": self.description,
            "parameters": self.inputs.model_json_schema(),
        }


class Inputs(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Season(Inputs):
    species: str = Field(min_length=2, max_length=60)
    area: str = Field(min_length=2, max_length=80)
    on_date: str = Field("", description="YYYY-MM-DD, empty for today")


class Size(Inputs):
    species: str = Field(min_length=2, max_length=60)
    length_cm: float = Field(gt=0, le=500)


class Animal(Inputs):
    animal: str = Field(min_length=2, max_length=60)


class Query(Inputs):
    query: str = Field(min_length=2, max_length=200)


class Catch(Inputs):
    species: str
    area: str = ""
    gear: str = Field("", description="Fishing gear or method, empty if not said")
    length_cm: float = Field(0, ge=0, le=1000)


TOOLS: dict[str, Tool] = {
    "closed_season": Tool("Check a fishing closed season by species and area.", Season, closed_season),
    "catch_size": Tool("Compare a fish length in cm with a maturity reference.", Size, catch_size),
    "protected_species": Tool("Check whether a marine animal is on the protected list.", Animal, protected_species),
    "search_guide": Tool("Search the sustainable fishing guide.", Query, search),
    "can_i_catch": Tool("Decide whether a fisher may catch a species. Use for any 'can I', 'is it legal' or 'is it allowed' question.", Catch, can_i_catch),
}