"""Declare each callable tool once. Its schema also validates incoming arguments."""

from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel, ConfigDict, Field

from tools.energy_tools import (
    compare_appliance_upgrade,
    estimate_appliance_cost,
    estimate_solar_sizing,
)
from tools.retrieval import search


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


class SearchKnowledgeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(
        min_length=2,
        max_length=300,
        description="Keywords or question to search in the SDG 7 Philippine energy knowledge base.",
    )
    top_k: int = Field(
        default=3,
        ge=1,
        le=5,
        description="Number of top matching passages to return (1 to 5).",
    )


class EstimateApplianceCostInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    appliance_name: str = Field(
        min_length=1,
        max_length=80,
        description="Name of the appliance, e.g. '1.0 HP Inverter Aircon'.",
    )
    watts: float = Field(
        gt=0,
        le=20000,
        description="Power rating of the appliance in watts (W).",
    )
    hours_per_day: float = Field(
        gt=0,
        le=24,
        description="Average usage hours per day (0 < hours <= 24).",
    )
    rate_php_per_kwh: float = Field(
        default=13.5,
        gt=0,
        le=100,
        description="Electricity rate in PHP per kWh (default 13.5).",
    )


class CompareUpgradeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    current_watts: float = Field(
        gt=0,
        le=20000,
        description="Wattage of the current appliance in watts (W).",
    )
    upgrade_watts: float = Field(
        gt=0,
        le=20000,
        description="Wattage of the energy-efficient replacement appliance in watts (W).",
    )
    hours_per_day: float = Field(
        gt=0,
        le=24,
        description="Average daily usage hours (0 < hours <= 24).",
    )
    rate_php_per_kwh: float = Field(
        default=13.5,
        gt=0,
        le=100,
        description="Electricity rate in PHP per kWh (default 13.5).",
    )


class EstimateSolarSizingInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    monthly_bill_php: float = Field(
        gt=0,
        le=1000000,
        description="Current average monthly electricity bill in Philippine Pesos (PHP).",
    )
    rate_php_per_kwh: float = Field(
        default=13.5,
        gt=0,
        le=100,
        description="Electricity rate in PHP per kWh (default 13.5).",
    )
    daytime_usage_share: float = Field(
        default=0.6,
        ge=0.1,
        le=1.0,
        description="Fraction of electricity used during daytime (0.1 to 1.0, default 0.6).",
    )


TOOLS: dict[str, Tool] = {
    "search_energy_knowledge": Tool(
        description=(
            "Search the SDG 7 Philippine energy knowledge base for DOE energy efficiency tips, "
            "PELP yellow labels, RA 9513 solar net-metering rules, Meralco/DU rates, "
            "Lifeline Rate eligibility, and typical household appliance wattages."
        ),
        inputs=SearchKnowledgeInput,
        run=search,
    ),
    "estimate_appliance_cost": Tool(
        description=(
            "Calculate daily kWh, monthly kWh, monthly PHP cost, annual PHP cost, and estimated CO2 "
            "for a household appliance given its wattage, daily hours, and PHP/kWh rate."
        ),
        inputs=EstimateApplianceCostInput,
        run=estimate_appliance_cost,
    ),
    "compare_appliance_upgrade": Tool(
        description=(
            "Compare an older appliance against an energy-efficient upgrade (e.g., non-inverter vs inverter "
            "or incandescent vs LED) to calculate monthly kWh saved, PHP savings, and CO2 reduction."
        ),
        inputs=CompareUpgradeInput,
        run=compare_appliance_upgrade,
    ),
    "estimate_solar_sizing": Tool(
        description=(
            "Estimate recommended rooftop solar PV size (kW), RA 9513 net-metering eligibility (<=100 kW), "
            "monthly PHP savings, rough system cost range, and payback years from a monthly electric bill."
        ),
        inputs=EstimateSolarSizingInput,
        run=estimate_solar_sizing,
    ),
}
