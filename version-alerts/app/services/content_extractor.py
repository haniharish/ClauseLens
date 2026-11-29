
import re
from bs4 import BeautifulSoup


def extract_policy_text(html: str) -> str:
    if not isinstance(html, str) or not html.strip():
        raise ValueError("HTML content cannot be empty")

    soup = BeautifulSoup(html, "html.parser")

    unwanted_tags = [
        "script", "style", "nav", "header", "footer",
        "aside", "noscript", "iframe", "svg", "form"
    ]

    for tag in soup(unwanted_tags):
        tag.decompose()

    content = soup.body if soup.body else soup

    text = content.get_text(separator="\n")

    lines = [
        re.sub(r"\s+", " ", line).strip()
        for line in text.splitlines()
    ]

    return "\n".join(line for line in lines if line)
