"""
app/profile/profile_processor.py

Processes raw user profile data, normalises fields, and builds
a natural-language textual representation that is later embedded
using Sentence Transformers.

No personal identifiers are stored or logged.
"""

from dataclasses import dataclass, field
from typing import List
from app.utils.validators import (
    validate_age_group,
    validate_intended_use,
    validate_jurisdiction,
)


AGE_DESCRIPTIONS: dict[str, str] = {
    "under_13": "a child under 13 years old",
    "13-17": "a teenager between 13 and 17 years old",
    "18-64": "an adult",
    "65+": "a senior adult aged 65 or above",
}

USE_DESCRIPTIONS: dict[str, str] = {
    "Personal": "personal purposes",
    "Student": "educational and academic purposes",
    "Freelancer": "freelance and professional work",
    "Business": "business and commercial activities",
    "Parent of Minor": "parenting and protecting a minor child",
}

JURISDICTION_DESCRIPTIONS: dict[str, str] = {
    "India": "India",
    "European Union": "the European Union",
    "United States": "the United States",
    "Other": "an unspecified jurisdiction",
}


@dataclass
class ProcessedProfile:
    """
    Normalised user profile ready for embedding and legal-weight lookup.

    Fields:
        user_id         – Opaque identifier (not a personal data field).
        age_group       – Validated age-group bucket.
        intended_use    – Validated list of use-case labels.
        jurisdiction    – Validated jurisdiction label.
        profile_text    – Natural-language description used for embedding.
    """

    user_id: int
    age_group: str
    intended_use: List[str]
    jurisdiction: str
    profile_text: str = field(init=False)

    def __post_init__(self) -> None:
        self.profile_text = build_profile_text(
            self.age_group, self.intended_use, self.jurisdiction
        )


def build_profile_text(
    age_group: str, intended_use: List[str], jurisdiction: str
) -> str:
    """
    Build a natural-language sentence that describes the user profile.

    This text is passed to the embedding model so that the resulting
    vector captures the user's context in the same semantic space as
    the clause embeddings.

    Example output:
        "An adult in India who uses online platforms for educational
         and academic purposes and personal purposes."
    """
    age_desc = AGE_DESCRIPTIONS.get(age_group, "a user")
    jur_desc = JURISDICTION_DESCRIPTIONS.get(jurisdiction, "an unspecified jurisdiction")

    use_desc_parts = [USE_DESCRIPTIONS.get(u, u.lower()) for u in intended_use]
    if len(use_desc_parts) == 1:
        use_str = use_desc_parts[0]
    elif len(use_desc_parts) == 2:
        use_str = f"{use_desc_parts[0]} and {use_desc_parts[1]}"
    else:
        use_str = ", ".join(use_desc_parts[:-1]) + f", and {use_desc_parts[-1]}"

    return (
        f"{age_desc.capitalize()} in {jur_desc} who uses online platforms "
        f"for {use_str}."
    )


def process_profile(raw: dict) -> ProcessedProfile:
    """
    Validate and process a raw profile dictionary.

    Args:
        raw: Dictionary with keys user_id, age_group, intended_use, jurisdiction.

    Returns:
        ProcessedProfile instance with validated fields and profile_text.

    Raises:
        ValueError: On invalid field values.
        KeyError:   On missing required keys.
    """
    user_id: int = int(raw["user_id"])
    age_group: str = validate_age_group(raw["age_group"])
    intended_use: List[str] = validate_intended_use(list(raw["intended_use"]))
    jurisdiction: str = validate_jurisdiction(raw["jurisdiction"])

    return ProcessedProfile(
        user_id=user_id,
        age_group=age_group,
        intended_use=intended_use,
        jurisdiction=jurisdiction,
    )
