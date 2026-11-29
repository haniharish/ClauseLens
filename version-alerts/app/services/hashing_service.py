
import hashlib
import re


def normalize_content(content: str) -> str:
    if not isinstance(content, str):
        raise TypeError("Content must be a string")

    return re.sub(r"\s+", " ", content).strip()


def generate_content_hash(content: str) -> str:
    normalized = normalize_content(content)

    if not normalized:
        raise ValueError("Cannot hash empty content")

    return hashlib.sha256(
        normalized.encode("utf-8")
    ).hexdigest()


def has_content_changed(old_hash: str, new_hash: str) -> bool:
    return old_hash != new_hash
