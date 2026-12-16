"""Reject publication-status and catalogue-queue copy in assembled site files."""

from html import unescape
from html.parser import HTMLParser
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile


TEXT_TYPES = {".html", ".js", ".css", ".json", ".csv", ".md", ".txt", ".svg"}
EDITORIAL_COPY = re.compile(
    r"\b(?:working editorial draft|founder[- ]review|working draft|draft for review|"
    r"preliminary version|work[- ]in[- ]progress|coming soon|(?:pending|awaiting) publication|"
    r"release[- ]candidate|(?:in|under)[- ]development|not (?:yet published|published yet)|still to verify|"
    r"drafted with the kit|draft methodological specification|worth building next|"
    r"pending inventory|research queue|continuation work|complete deeper help[- ]center|"
    r"deep[- ]check live product documentation|consider a separate product record|"
    r"reference image misspelling|nothing assessed yet|nothing recorded beside it yet|"
    r"narrow feature inventory evidence|editorial effective[- ]use requirement)\b",
    re.IGNORECASE,
)
STATUS = re.compile(
    r"Draft|Original|Final|Approved|Published|Placeholder|For review|Internal review",
    re.IGNORECASE,
)
STATUS_ELEMENT = re.compile(
    r"<(b|em|i|span|p|small|div|title|h[1-6])\b[^>]*>\s*([^<>{}\n]+?)\s*</\1>",
    re.IGNORECASE,
)


class PublicHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []
        self.labels = []

    def handle_data(self, data):
        self.text.append(data)

    def handle_starttag(self, tag, attrs):
        self.labels.extend(value for name, value in attrs if value and (
            name in {"alt", "aria-label", "aria-description", "title", "placeholder"}
            or (tag == "meta" and name == "content")
        ))


def findings(content):
    matches = {match.group() for match in EDITORIAL_COPY.finditer(" ".join(unescape(content).split()))}
    matches.update(label for _, label in STATUS_ELEMENT.findall(content) if STATUS.fullmatch(label))
    return matches


def audit_public_copy(folder):
    issues = []
    for path in sorted(folder.rglob("*")):
        if path.suffix in TEXT_TYPES:
            content = path.read_text(encoding="utf-8")
            matches = findings(content)
            if path.suffix in {".html", ".svg"}:
                parser = PublicHTML()
                parser.feed(content)
                matches.update(findings(" ".join(parser.text)))
                matches.update(findings("\n".join(parser.labels)))
                matches.update(label for label in parser.labels if STATUS.fullmatch(label.strip()))
        elif path.suffix == ".xlsx":
            matches = set()
            with ZipFile(path) as workbook:
                for part in workbook.namelist():
                    if part.startswith("xl/") and part.endswith(".xml"):
                        root = ET.fromstring(workbook.read(part))
                        matches.update(findings(" ".join(root.itertext())))
        else:
            continue
        if matches:
            issues.append(f"{path.relative_to(folder)}: {', '.join(sorted(matches))}")
    if issues:
        raise ValueError("Internal editorial language in public output:\n" + "\n".join(issues))
