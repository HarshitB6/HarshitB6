from pathlib import Path
import re
import sys

sha = sys.argv[1]
readme = Path("README.md")
text = readme.read_text(encoding="utf-8")
base = f"https://raw.githubusercontent.com/HarshitB6/HarshitB6/{sha}"
for name in ("profile-card", "projects", "languages", "contributions"):
    pattern = rf"(?:\./|https://raw\.githubusercontent\.com/HarshitB6/HarshitB6/[^/]+/){name}\.svg(?:\?[^\" ]*)?"
    text = re.sub(pattern, f"{base}/{name}.svg", text)
readme.write_text(text, encoding="utf-8")
