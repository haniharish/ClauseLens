
import re
from difflib import SequenceMatcher


def normalize_clause(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def compare_policy_versions(
    old_text: str,
    new_text: str,
    similarity_threshold: float = 0.65
) -> dict:

    if not isinstance(old_text, str) or not isinstance(new_text, str):
        raise TypeError("Both policy versions must be strings")

    if not 0 <= similarity_threshold <= 1:
        raise ValueError("Similarity threshold must be between 0 and 1")

    old_lines = [line.strip() for line in old_text.splitlines() if line.strip()]
    new_lines = [line.strip() for line in new_text.splitlines() if line.strip()]

    changes = {
        "added": [],
        "removed": [],
        "modified": [],
        "unchanged": []
    }

    unmatched_old = set(range(len(old_lines)))
    unmatched_new = set(range(len(new_lines)))

    matches = []

    for i, old_line in enumerate(old_lines):
        for j, new_line in enumerate(new_lines):
            old_normalized = normalize_clause(old_line)
            new_normalized = normalize_clause(new_line)

            if old_normalized == new_normalized:
                similarity = 1.0
            else:
                similarity = SequenceMatcher(
                    None, old_normalized, new_normalized
                ).ratio()

            if similarity >= similarity_threshold:
                matches.append((similarity, i, j))

    matches.sort(reverse=True)

    for similarity, i, j in matches:
        if i not in unmatched_old or j not in unmatched_new:
            continue

        unmatched_old.remove(i)
        unmatched_new.remove(j)

        if similarity == 1.0:
            changes["unchanged"].append(old_lines[i])
        else:
            changes["modified"].append({
                "old": old_lines[i],
                "new": new_lines[j],
                "similarity": round(similarity, 2)
            })

    changes["removed"] = [
        old_lines[i] for i in sorted(unmatched_old)
    ]

    changes["added"] = [
        new_lines[j] for j in sorted(unmatched_new)
    ]

    return changes
