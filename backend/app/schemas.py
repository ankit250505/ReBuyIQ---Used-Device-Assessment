"""API schemas for ReBuyIQ assessments."""

from datetime import datetime
import math
from typing import Any, Dict, List, Set

from pydantic import BaseModel, Field
from pydantic import model_validator


ALLOWED_FACT_NAMES: Set[str] = {
    "device_functional",
    "screen_cracked",
    "screen_physically_damaged",
    "touchscreen_responsive",
    "liquid_damage",
    "charging_port_damaged",
    "charging_port_loose",
    "cosmetic_damage",
    "battery_swollen",
    "battery_health",
    "overheating",
    "charging_reliable",
    "essential_component_functional",
    "defect_requires_repair",
    "software_updates_supported",
    "performance_suitable",
    "imei_status",
    "ownership_verified",
    "ownership_mismatch",
    "ownership_information_sufficient",
    "account_lock_present",
    "proof_of_purchase_available",
    "purchase_documentation_available",
    "seller_allows_inspection",
    "seller_misrepresented_device",
    "seller_reputation",
    "repair_history_disclosed",
    "repair_quality",
    "replacement_component_quality_known",
    "warranty_documentation_available",
    "parts_availability",
    "return_policy",
    "asking_price_high",
    "asking_price_available",
    "asking_price",
    "estimated_repair_expenses_available",
    "estimated_repair_expenses",
    "reasonable_device_value",
    "seller_open_to_negotiation",
}

BOOLEAN_FACT_NAMES = {
    "device_functional",
    "screen_cracked",
    "screen_physically_damaged",
    "touchscreen_responsive",
    "liquid_damage",
    "charging_port_damaged",
    "charging_port_loose",
    "cosmetic_damage",
    "battery_swollen",
    "overheating",
    "charging_reliable",
    "essential_component_functional",
    "software_updates_supported",
    "performance_suitable",
    "ownership_verified",
    "ownership_mismatch",
    "ownership_information_sufficient",
    "account_lock_present",
    "proof_of_purchase_available",
    "purchase_documentation_available",
    "seller_allows_inspection",
    "seller_misrepresented_device",
    "repair_history_disclosed",
    "replacement_component_quality_known",
    "warranty_documentation_available",
    "asking_price_high",
    "asking_price_available",
    "estimated_repair_expenses_available",
    "seller_open_to_negotiation",
}

ENUM_FACT_VALUES = {
    "battery_health": {"Good", "Poor", "Unknown"},
    "imei_status": {"Clear", "Blacklisted", "Unknown"},
    "seller_reputation": {"Good", "Poor", "Unknown"},
    "repair_quality": {"Good", "Poor", "Unknown"},
    "parts_availability": {"Good", "Poor", "Unknown"},
    "return_policy": {"Available", "None", "Unknown"},
}
NUMERIC_FACT_NAMES = {
    "asking_price",
    "estimated_repair_expenses",
    "reasonable_device_value",
}


class AssessmentRequest(BaseModel):
    """Facts supplied by a user for one device assessment."""

    device_type: str = Field(..., pattern="^(Smartphone|Laptop)$")
    facts: Dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_facts(self) -> "AssessmentRequest":
        """Validate fact names, value types, and supported assessment values."""

        unknown_names = sorted(set(self.facts) - ALLOWED_FACT_NAMES)
        if unknown_names:
            raise ValueError(
                f"Unsupported fact name(s): {', '.join(unknown_names)}."
            )

        for name, value in self.facts.items():
            if name in NUMERIC_FACT_NAMES:
                self._validate_numeric(name, value)
            elif name in BOOLEAN_FACT_NAMES:
                self._validate_boolean(name, value)
            elif name in ENUM_FACT_VALUES and value not in ENUM_FACT_VALUES[name]:
                allowed = ", ".join(sorted(ENUM_FACT_VALUES[name]))
                raise ValueError(
                    f"Invalid value for {name!r}: expected one of {allowed}."
                )

        required_numeric_values = {
            "asking_price_available": "asking_price",
            "estimated_repair_expenses_available": "estimated_repair_expenses",
        }
        for availability_fact, numeric_fact in required_numeric_values.items():
            if (
                self.facts.get(availability_fact) == "Yes"
                and numeric_fact not in self.facts
            ):
                raise ValueError(
                    f"{numeric_fact!r} is required when "
                    f"{availability_fact!r} is 'Yes'."
                )
        return self

    @staticmethod
    def _validate_boolean(name: str, value: Any) -> None:
        if value not in {"Yes", "No", "Unknown"}:
            raise ValueError(
                f"Invalid value for {name!r}: expected 'Yes', 'No', or 'Unknown'."
            )

    @staticmethod
    def _validate_numeric(name: str, value: Any) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"Value for {name!r} must be a non-negative number.")
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"Value for {name!r} must be a non-negative number.")


class AssessmentResponse(BaseModel):
    """Result returned after evaluating a device assessment."""

    assessment_id: int
    device_type: str
    recommendation: str
    safety_alert: bool
    safety_message: str
    fired_rules: List[str]
    relevant_rules: List[str] = Field(default_factory=list)
    derived_facts: Dict[str, Any]
    explanation_reasons: List[str]
    explanation: str
    created_at: datetime


class AssessmentSummary(BaseModel):
    """Compact representation of a stored assessment."""

    assessment_id: int
    device_type: str
    recommendation: str
    safety_alert: bool
    created_at: datetime