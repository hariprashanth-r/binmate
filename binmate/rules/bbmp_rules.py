"""BBMP waste-segregation knowledge, baked into the app.

These categories follow Bengaluru's (BBMP) source-segregation rules. They are
embedded directly into the Gemini prompt so the model classifies items against
the *local* scheme rather than generic global recycling advice.
"""

from __future__ import annotations

# Citizen-facing buckets. BBMP's bye-laws define more granular streams, but for
# a household "which bin?" decision these four (plus an "Unsure" fallback) are
# what people actually need.
CATEGORIES = {
    "Wet": {
        "bin_color": "Green",
        "summary": "Biodegradable / organic waste.",
        "examples": [
            "kitchen scraps", "vegetable and fruit peels", "leftover or stale food",
            "tea leaves and coffee grounds", "eggshells", "garden leaves and flowers",
        ],
    },
    "Dry": {
        "bin_color": "Blue",
        "summary": "Recyclable, non-biodegradable waste. Keep it clean and dry.",
        "examples": [
            "plastic bottles and packaging", "paper and cardboard", "glass",
            "metal cans and foil", "tetra packs", "clean food wrappers",
        ],
    },
    "Sanitary": {
        "bin_color": "Red",
        "summary": "Soiled personal-care waste. Wrap before disposal.",
        "examples": [
            "sanitary pads", "diapers", "used tissues and cotton",
            "bandages", "razor blades", "expired condoms",
        ],
    },
    "Hazardous": {
        "bin_color": "Red / dedicated drop-off",
        "summary": "Domestic hazardous and e-waste. Do NOT mix with wet or dry.",
        "examples": [
            "batteries", "CFL and tube lights", "paints and solvents",
            "electronics and cables (e-waste)", "expired medicines",
            "pesticide containers", "thermometers",
        ],
    },
}

# Items that should not go in any household bin (handled separately by BBMP).
SPECIAL_NOTE = (
    "Construction debris, large furniture, and garden bulk waste are NOT "
    "household bin items in Bengaluru — they must be handed to BBMP bulk-waste "
    "collection or an authorised vendor."
)


def category_names() -> list[str]:
    return list(CATEGORIES.keys()) + ["Unsure"]


def build_prompt() -> str:
    """Assemble the instruction prompt that grounds Gemini in BBMP rules."""
    lines = [
        "You are BinMate, a waste-segregation assistant for Bengaluru, India.",
        "You help residents sort waste correctly under BBMP (Bruhat Bengaluru "
        "Mahanagara Palike) source-segregation rules.",
        "",
        "Look at the item in the image and decide which BBMP category it belongs to.",
        "Use ONLY these categories and their Bengaluru bin colours:",
        "",
    ]
    for name, info in CATEGORIES.items():
        examples = ", ".join(info["examples"])
        lines.append(
            f"- {name} (bin: {info['bin_color']}): {info['summary']} "
            f"Examples: {examples}."
        )
    lines += [
        "- Unsure: use this only if the item is unclear, not visible, or not a "
        "waste item.",
        "",
        SPECIAL_NOTE,
        "",
        "Rules for your answer:",
        "- Identify the single most likely item in the image.",
        "- Pick exactly one category from the list above.",
        "- Keep 'reason' to one short sentence a resident can understand.",
        "- 'disposal_tip' should be a practical, Bengaluru-specific action.",
        "- If you cannot tell, use category 'Unsure' and say what would help "
        "(e.g. a closer photo).",
        "- Be honest about confidence.",
    ]
    return "\n".join(lines)


# JSON schema for Gemini structured output (OpenAPI subset).
RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "item": {"type": "string", "description": "What the item appears to be."},
        "category": {"type": "string", "enum": category_names()},
        "bin_color": {"type": "string"},
        "reason": {"type": "string"},
        "disposal_tip": {"type": "string"},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
    },
    "required": ["item", "category", "bin_color", "reason", "disposal_tip", "confidence"],
    "propertyOrdering": [
        "item", "category", "bin_color", "reason", "disposal_tip", "confidence",
    ],
}
