import re
import json
import os
from crewai.tools import tool

_MAPPING_FILE = os.path.join(os.getcwd(), "pseudonym_map.json")


@tool
def pseudonymize_tool(text: str) -> str:
    """
    Pseudonymizes identifiable entities (names, emails, orgs, etc.) in text.
    Replaces them with placeholders and stores the mapping for reversal later.

    Args:
        text (str): Original extracted text from a document.

    Returns:
        str: Pseudonymized text with placeholders.
    """
    mapping = {}
    pseudonymized = text

    # Regex patterns for demo purposes — can be expanded for production
    patterns = {
        r"\b[A-Z][A-Za-z0-9&.,\-\s]+(?:Corporation|Corp|Company|Co|Ltd|Pvt\.? Ltd\.?|LLC|Inc\.?|Solutions|Enterprises|Industries)\b": "ORG",
        r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[A-Za-z]{2,}\b": "EMAIL",
        r"\b(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{4}\b": "PHONE",
        r"\b(?:\d[ -]*?){13,19}\b": "CREDIT_CARD",
        r"\b[A-Z0-9]{6,15}\b": "DRIVING_LICENCE",
        r"\b[A-Z]{1,2}\d{6,9}\b": "PASSPORT"
    }

    for pattern, label in patterns.items():
        matches = re.findall(pattern, pseudonymized)
        for i, match in enumerate(set(matches), 1):
            placeholder = f"{label}_{i}"
            mapping[placeholder] = match
            print(match, "Replaced by --> ", placeholder)
            pseudonymized = pseudonymized.replace(match, placeholder)

    with open(_MAPPING_FILE, "w", encoding="utf-8") as f:
        json.dump(mapping, f, indent=2)

    return pseudonymized


@tool
def reverse_pseudonymize_tool(text: str) -> str:
    """
    Reverses pseudonymization by restoring original entities
    using the previously stored mapping file.

    Args:
        text (str): Pseudonymized text (e.g., from summary output).

    Returns:
        str: Restored text with original entities.
    """
    if not os.path.exists(_MAPPING_FILE):
        return text  # no mapping found

    with open(_MAPPING_FILE, "r", encoding="utf-8") as f:
        mapping = json.load(f)

    restored = text
    for placeholder, original in mapping.items():
        restored = restored.replace(placeholder, original)

    return restored
