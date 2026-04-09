import re

def slugify(text: str) -> str:
    chars = []
    for ch in text.lower():
        if ("a" <= ch <= "z") or ("0" <= ch <= "9"):
            chars.append(ch)
        else:
            chars.append("-")
    slug = "".join(chars)
    slug = re.sub(r"-+", "-", slug).strip("-")
    return slug
