"""Check the profile's inline links and self-contained artwork offline."""

import re
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

readme = Path("README.md").read_text(encoding="utf-8")
links = re.findall(r"(!?)\[([^\]]*)\]\(([^)]*)\)", readme)
assert links and len(links) == readme.count("]("), "Check Markdown link syntax"
images = set()
for image, label, target in links:
    assert label.strip(), f"Missing accessible label for {target}"
    if image:
        assert target.startswith("assets/") and target.endswith(".svg"), target
        root = ElementTree.parse(target).getroot()
        assert root.tag == "{http://www.w3.org/2000/svg}svg" and root.get("viewBox"), target
        assert root.findtext("{http://www.w3.org/2000/svg}title"), target
        images.add(Path(target))
    else:
        url = urlsplit(target)
        assert target == "mailto:hello@foundationoperations.com" or (
            url.scheme == "https" and url.hostname and not re.search(r"\s", target)
        ), target

assert images and images == set(Path("assets").glob("*.svg")), "Check artwork references"
print(f"Verified {len(links)} references, including {len(images)} local images.")
