"""
Domain Knowledge Base for ReBuyIQ
A Second-Hand Electronics Purchase Risk Expert System
Contains 25 domain facts (K1–K25)
"""

from typing import Dict, List, Optional, TypedDict


class KnowledgeFact(TypedDict):
    id: str
    category: str
    description: str
    why_it_matters: str
    applicability: str  # "Both", "Smartphone", "Laptop"


KNOWLEDGE_BASE: List[KnowledgeFact] = [
    # ======================
    # A. Physical Condition (K1–K5)
    # ======================
    {
        "id": "K1",
        "category": "Physical Condition",
        "description": "A cracked or damaged screen can affect visibility, display quality, and overall usability of the device.",
        "why_it_matters": "Screen replacement may involve additional expenses and reduce usability.",
        "applicability": "Both",
    },
    {
        "id": "K2",
        "category": "Physical Condition",
        "description": "A touchscreen that does not respond correctly indicates a functional display-related problem.",
        "why_it_matters": "A device may appear visually acceptable but still be difficult to operate.",
        "applicability": "Smartphone",
    },
    {
        "id": "K3",
        "category": "Physical Condition",
        "description": "Liquid or moisture damage can affect internal electronic components and may cause future malfunction.",
        "why_it_matters": "Internal damage may not be visible during an ordinary inspection.",
        "applicability": "Both",
    },
    {
        "id": "K4",
        "category": "Physical Condition",
        "description": "A damaged charging port can cause unreliable charging or prevent the device from charging properly.",
        "why_it_matters": "Charging problems can make the device difficult or impossible to use.",
        "applicability": "Both",
    },
    {
        "id": "K5",
        "category": "Physical Condition",
        "description": "Minor scratches and cosmetic marks generally affect appearance more than basic functionality.",
        "why_it_matters": "Cosmetic defects should be considered separately from serious hardware defects.",
        "applicability": "Both",
    },

    # ======================
    # B. Technical and Battery (K6–K10)
    # ======================
    {
        "id": "K6",
        "category": "Technical and Battery",
        "description": "A swollen lithium-ion battery is a serious safety concern and should not be treated as an ordinary battery-performance issue.",
        "why_it_matters": "It may indicate a battery failure and requires appropriate safety precautions.",
        "applicability": "Both",
    },
    {
        "id": "K7",
        "category": "Technical and Battery",
        "description": "A device that overheats abnormally may have a hardware, battery, cooling, or other technical problem.",
        "why_it_matters": "Excessive heating can affect reliability and may indicate a safety concern.",
        "applicability": "Both",
    },
    {
        "id": "K8",
        "category": "Technical and Battery",
        "description": "Poor battery health reduces the expected operating time of a device.",
        "why_it_matters": "Battery replacement may increase the effective purchase cost.",
        "applicability": "Both",
    },
    {
        "id": "K9",
        "category": "Technical and Battery",
        "description": "Unreliable charging can indicate a problem with the battery, charging adapter, cable, or charging circuit.",
        "why_it_matters": "The buyer may face additional troubleshooting or repair expenses.",
        "applicability": "Both",
    },
    {
        "id": "K10",
        "category": "Technical and Battery",
        "description": "Failure of essential components such as cameras, speakers, keyboard, trackpad, storage, or display can reduce the practical usability of a device.",
        "why_it_matters": "Essential component failures can require repairs and affect the value of the device.",
        "applicability": "Both",
    },

    # ======================
    # C. Ownership and Verification (K11–K15)
    # ======================
    {
        "id": "K11",
        "category": "Ownership and Verification",
        "description": "Availability of an original purchase invoice provides useful supporting evidence about the device's purchase and ownership history.",
        "why_it_matters": "Documentation can improve transparency and help the buyer assess the transaction.",
        "applicability": "Both",
    },
    {
        "id": "K12",
        "category": "Ownership and Verification",
        "description": "A smartphone reported as having a blacklisted or blocked IMEI presents a serious device identity and ownership-related warning.",
        "why_it_matters": "The buyer should not proceed with an ordinary purchase decision while this warning remains unresolved.",
        "applicability": "Smartphone",
    },
    {
        "id": "K13",
        "category": "Ownership and Verification",
        "description": "A mismatch between the device's identity details and its provided documentation requires further verification.",
        "why_it_matters": "An unexplained mismatch may indicate an identity or documentation problem.",
        "applicability": "Both",
    },
    {
        "id": "K14",
        "category": "Ownership and Verification",
        "description": "Ownership documents and device identity information help establish whether the seller can reasonably demonstrate the right to sell the device.",
        "why_it_matters": "Inadequate or inconsistent verification increases purchase risk.",
        "applicability": "Both",
    },
    {
        "id": "K15",
        "category": "Ownership and Verification",
        "description": "An unverified device identity or unresolved ownership status should not be assumed to be safe merely because the device is inexpensive.",
        "why_it_matters": "Ownership-related concerns must take priority over an attractive price.",
        "applicability": "Both",
    },

    # ======================
    # D. Seller and Repair History (K16–K20)
    # ======================
    {
        "id": "K16",
        "category": "Seller and Repair History",
        "description": "A seller who refuses reasonable inspection creates uncertainty about the actual condition of the device.",
        "why_it_matters": "The buyer may be unable to identify hidden defects before payment.",
        "applicability": "Both",
    },
    {
        "id": "K17",
        "category": "Seller and Repair History",
        "description": "Misrepresentation or withholding important information reduces seller credibility.",
        "why_it_matters": "Incomplete or misleading information makes a purchase decision less reliable.",
        "applicability": "Both",
    },
    {
        "id": "K18",
        "category": "Seller and Repair History",
        "description": "Warranty documentation provides information about any remaining manufacturer or seller warranty coverage.",
        "why_it_matters": "Valid warranty coverage may reduce certain future repair expenses.",
        "applicability": "Both",
    },
    {
        "id": "K19",
        "category": "Seller and Repair History",
        "description": "Undisclosed previous repairs create uncertainty about the device's repair history and component reliability.",
        "why_it_matters": "Poorly performed repairs may lead to recurring problems.",
        "applicability": "Both",
    },
    {
        "id": "K20",
        "category": "Seller and Repair History",
        "description": "The quality of replacement components and the professionalism of previous repairs affect device reliability.",
        "why_it_matters": "Poor-quality components or repairs may reduce performance and increase future maintenance costs.",
        "applicability": "Both",
    },

    # ======================
    # E. Financial Evaluation (K21–K25)
    # ======================
    {
        "id": "K21",
        "category": "Financial Evaluation",
        "description": "The asking price should be evaluated in comparison with a reasonable reference market price for a similar device.",
        "why_it_matters": "A price comparison helps identify whether the seller is asking too much.",
        "applicability": "Both",
    },
    {
        "id": "K22",
        "category": "Financial Evaluation",
        "description": "Estimated repair expenses should be considered along with the device's asking price.",
        "why_it_matters": "A low asking price may become unattractive after repair expenses are included.",
        "applicability": "Both",
    },
    {
        "id": "K23",
        "category": "Financial Evaluation",
        "description": "Total effective purchase cost represents the asking price plus estimated repair expenses.",
        "why_it_matters": "It gives the buyer a more realistic estimate of the amount required to obtain a usable device.",
        "applicability": "Both",
    },
    {
        "id": "K24",
        "category": "Financial Evaluation",
        "description": "Major defects can significantly affect the financial suitability of a second-hand device.",
        "why_it_matters": "A device with expensive repairs may not provide good value even when its asking price is low.",
        "applicability": "Both",
    },
    {
        "id": "K25",
        "category": "Financial Evaluation",
        "description": "Serious safety and ownership concerns must not be overridden by a low asking price or apparent financial advantage.",
        "why_it_matters": "Safety and legitimate ownership are more important than saving money.",
        "applicability": "Both",
    },
]


# Assessment inputs that operationalize each domain fact in working memory.
# K23 is derived by R23 rather than entered directly by the user. K25 is
# enforced by the safety and ownership rule priorities.
DERIVED_KNOWLEDGE_FACTS = {"K23"}
POLICY_KNOWLEDGE_FACTS = {"K25"}

KNOWLEDGE_FACT_INPUTS: Dict[str, List[str]] = {
    "K1": ["screen_cracked", "screen_physically_damaged"],
    "K2": ["touchscreen_responsive"],
    "K3": ["liquid_damage"],
    "K4": ["charging_port_damaged", "charging_port_loose"],
    "K5": ["cosmetic_damage"],
    "K6": ["battery_swollen"],
    "K7": ["overheating"],
    "K8": ["battery_health"],
    "K9": ["charging_reliable"],
    "K10": ["essential_component_functional"],
    "K11": ["purchase_documentation_available"],
    "K12": ["imei_status"],
    "K13": ["ownership_mismatch"],
    "K14": ["ownership_information_sufficient"],
    "K15": ["ownership_verified"],
    "K16": ["seller_allows_inspection"],
    "K17": ["seller_misrepresented_device"],
    "K18": ["warranty_documentation_available"],
    "K19": ["repair_history_disclosed"],
    "K20": ["replacement_component_quality_known"],
    "K21": ["asking_price_high"],
    "K22": ["estimated_repair_expenses"],
    "K23": ["total_effective_cost"],
    "K24": ["reasonable_device_value"],
    "K25": ["safety_alert", "ownership_identity_critical_risk"],
}


def get_fact_by_id(fact_id: str) -> Optional[KnowledgeFact]:
    """Return the fact with the given ID, or None if not found."""
    return next((fact for fact in KNOWLEDGE_BASE if fact["id"] == fact_id), None)


def get_facts_by_category(category: str) -> List[KnowledgeFact]:
    """Return all facts belonging to the given category."""
    return [fact for fact in KNOWLEDGE_BASE if fact["category"] == category]


def get_all_facts() -> List[KnowledgeFact]:
    """Return a copy of the complete knowledge base."""
    return KNOWLEDGE_BASE.copy()


def get_fact_input_names(fact_id: str) -> List[str]:
    """Return working-memory input names associated with a knowledge fact."""

    return KNOWLEDGE_FACT_INPUTS.get(fact_id, []).copy()