"""Read selected local formats as bounded text plus reversible extraction locators."""

from contextlib import ExitStack
import csv
from hashlib import sha256
import io
import os
from pathlib import Path
import re
import stat
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from .evidence import can_use, fingerprint

MAX_INPUT = 25 * 1024 * 1024
MAX_XML_TOTAL = 64 * 1024 * 1024
SUPPORTED = {".txt", ".md", ".csv", ".tsv", ".json", ".vtt", ".docx", ".pptx", ".xlsx", ".pdf"}


def _local(element):
    return element.tag.rsplit("}", 1)[-1]


def _findall(tree, names):
    return (node for node in tree.iter() if _local(node) in names)


def _join_text(tree):
    return "".join(node.text or "" for node in _findall(tree, {"t"}))


def _xml(archive, name):
    member = archive.getinfo(name)
    if member.file_size > MAX_INPUT:
        raise ValueError("oversized XML component")
    raw = archive.read(member)
    if b"\x00" in raw or re.search(rb"<!\s*(DOCTYPE|ENTITY)\b", raw, re.I):
        raise ValueError("unsupported XML encoding or declarations")
    return ET.fromstring(raw)


def _word(archive):
    tree = _xml(archive, "word/document.xml")
    for index, paragraph in enumerate(_findall(tree, {"p"}), 1):
        content = []
        for node in paragraph.iter():
            tag = _local(node)
            if tag == "t":
                content.append(node.text or "")
            elif tag == "tab":
                content.append("\t")
            elif tag in {"br", "cr"}:
                content.append("\n")
        yield f"word/document.xml paragraph {index}", "".join(content)


def _slides(archive):
    presentation = _xml(archive, "ppt/presentation.xml")
    relationships = _relationships(archive, "ppt/_rels/presentation.xml.rels")
    for number, node in enumerate(_findall(presentation, {"sldId"}), 1):
        rel_id = next((value for key, value in node.attrib.items() if key.endswith("}id")), None)
        target = relationships.get(rel_id)
        if target is None or not re.fullmatch(r"(?:ppt/)?slides/slide\d+\.xml", target):
            raise ValueError(f"unresolved presentation slide {number}")
        part = target if target.startswith("ppt/") else f"ppt/{target}"
        slide = _xml(archive, part)
        for paragraph, value in enumerate(_findall(slide, {"p"}), 1):
            yield f"slide {number} ({part}) paragraph {paragraph}", _join_text(value)


def _relationships(archive, part):
    return {node.get("Id"): (node.get("Target") or "").lstrip("/")
            for node in _findall(_xml(archive, part), {"Relationship"})
            if node.get("TargetMode") != "External"}


def _sheets(archive):
    shared = []
    if "xl/sharedStrings.xml" in archive.namelist():
        shared = [_join_text(item) for item in _findall(_xml(archive, "xl/sharedStrings.xml"), {"si"})]
    workbook = _xml(archive, "xl/workbook.xml")
    relationships = _relationships(archive, "xl/_rels/workbook.xml.rels")
    for sheet in _findall(workbook, {"sheet"}):
        rel_id = next((value for key, value in sheet.attrib.items() if key.endswith("}id")), None)
        target = relationships.get(rel_id)
        if target is None or not re.fullmatch(r"(?:xl/)?worksheets/sheet\d+\.xml", target):
            raise ValueError(f"unresolved worksheet {sheet.get('name')!r}")
        part = target if target.startswith("xl/") else f"xl/{target}"
        for cell in _findall(_xml(archive, part), {"c"}):
            formula = next((node.text for node in _findall(cell, {"f"})), None)
            value = next((node.text for node in _findall(cell, {"v"})), None)
            if cell.get("t") == "s" and value is not None:
                if not value.isdecimal() or int(value) >= len(shared):
                    raise ValueError("unresolved spreadsheet shared string")
                value = shared[int(value)]
            if cell.get("t") == "inlineStr":
                value = _join_text(cell)
            if formula is not None:
                value = f"formula ={formula} | cached value: {value if value is not None else '[missing]'}"
            if value is not None:
                yield f"worksheet {sheet.get('name')} cell {cell.get('r')}", value


def _extract(raw, suffix):
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as error:
            raise ValueError("PDF extraction needs the optional pypdf dependency") from error
        reader = PdfReader(io.BytesIO(raw), strict=True)
        if reader.is_encrypted:
            raise ValueError("PDF is encrypted")
        return [(f"PDF page {number}", page.extract_text()) for number, page in enumerate(reader.pages, 1)]
    if suffix in {".docx", ".pptx", ".xlsx"}:
        with ZipFile(io.BytesIO(raw)) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)) or sum(item.file_size for item in archive.infolist()) > MAX_XML_TOTAL:
                raise ValueError("unsupported OOXML archive size or repeated members")
            parser = {".docx": _word, ".pptx": _slides, ".xlsx": _sheets}[suffix]
            return list(parser(archive))
    body = raw.decode("utf-8-sig")
    if suffix in {".csv", ".tsv"}:
        list(csv.reader(io.StringIO(body, newline=""), strict=True,
                        delimiter="\t" if suffix == ".tsv" else ","))
    return [("decoded text", body)]


def _read_source(base, parts, path, require_scoped_reads):
    """Use descriptor-relative opens on supported hosts to avoid path races."""
    scoped = os.open in os.supports_dir_fd and hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY")
    if not scoped:
        if require_scoped_reads:
            raise ValueError("approved archive requires descriptor-relative no-follow reads")
        if not path.is_file():
            raise ValueError("source is not a regular file")
        with path.open("rb") as handle:
            return handle.read(MAX_INPUT + 1)

    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as stack:
        parent = os.open(base, directory_flags)
        stack.callback(os.close, parent)
        for part in parts[:-1]:
            parent = os.open(part, directory_flags, dir_fd=parent)
            stack.callback(os.close, parent)
        descriptor = os.open(parts[-1], os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=parent)
        handle = stack.enter_context(os.fdopen(descriptor, "rb"))
        before = os.fstat(handle.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("source is not a regular file")
        raw = handle.read(MAX_INPUT + 1)
        after = os.fstat(handle.fileno())
        if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
            after.st_size, after.st_mtime_ns, after.st_ctime_ns
        ):
            raise ValueError("source changed during reading")
        return raw

def import_manifest(manifest, base):
    purpose, principal = manifest.get("purpose"), manifest.get("principal")
    sources, exceptions, seen = [], [], set()
    if not isinstance(manifest.get("entries"), list):
        raise ValueError("import manifest must list entries")
    for entry in manifest["entries"]:
        if not isinstance(entry, dict):
            raise ValueError("import entries must be objects")
        source_id, version = entry.get("id"), entry.get("version")
        if not all(isinstance(value, str) and value.strip() for value in (source_id, version)):
            raise ValueError("import requires source IDs and versions")
        key = (source_id, version)
        if key in seen:
            raise ValueError(f"duplicate source version {key!r}")
        seen.add(key)
        reference = {"id": source_id, "version": version}
        if not can_use(entry, purpose, principal):
            exceptions.append({**reference, "reason": "not_authorized"})
            continue
        if (entry.get("kind") not in {"primary", "historical_report", "synthetic"}
            or not isinstance(entry.get("study_id"), str) or not entry["study_id"].strip()):
            raise ValueError("authorized import entries require known layer and study ID")
        candidate = Path(entry.get("file", ""))
        parts = candidate.parts
        if not parts or candidate.is_absolute() or ".." in parts:
            raise ValueError(f"file must stay below the manifest directory for {key!r}")
        path = base
        for part in parts:
            path = path / part
            if path.is_symlink():
                raise ValueError(f"symlink in import path for {key!r}")
        if not path.resolve().is_relative_to(base.resolve()):
            raise ValueError(f"file outside manifest directory for {key!r}")
        suffix = path.suffix.lower()
        if suffix not in SUPPORTED:
            exceptions.append({**reference, "reason": "unsupported_format"})
            continue
        expected = entry.get("expected_original_sha256")
        if expected is not None and (
            not isinstance(expected, str) or not re.fullmatch(r"[a-f0-9]{64}", expected)
        ):
            raise ValueError("expected_original_sha256 must be a lowercase SHA-256 digest")
        try:
            raw = _read_source(base, parts, path, manifest.get("require_scoped_reads") is True)
            if len(raw) > MAX_INPUT:
                raise ValueError("input exceeds 25 MiB")
            original_digest = sha256(raw).hexdigest()
            if expected is not None and expected != original_digest:
                exceptions.append({**reference, "reason": "source_bytes_changed"})
                continue
            sections = _extract(raw, suffix)
        except (ValueError, OSError, KeyError, UnicodeError, csv.Error, ET.ParseError) as error:
            exceptions.append({**reference, "reason": "extraction_failed",
                               "detail": type(error).__name__})
            continue
        except Exception as error:
            # Optional readers report malformed containers using their own exception types.
            if suffix != ".pdf" and type(error).__name__ != "BadZipFile":
                raise
            exceptions.append({**reference, "reason": "reader_failed", "detail": type(error).__name__})
            continue
        text_parts, locators, offset = [], [], 0
        for original_locator, text in sections:
            if not text.strip():
                continue
            locators.append({"original": original_locator, "start": offset, "end": offset + len(text)})
            text_parts.append(text)
            offset += len(text) + 1
        if not text_parts:
            exceptions.append({**reference, "reason": "text_unavailable"})
            continue
        body = "\n".join(text_parts)
        source = {name: value for name, value in entry.items() if name != "file"}
        source.update(text=body, sha256=fingerprint(body), original_sha256=original_digest,
                      format=suffix[1:], text_format={".csv": "csv", ".json": "json", ".vtt": "vtt",
                                                    ".md": "markdown"}.get(suffix, "text"),
                      extraction_status="text_only", original_locators=locators)
        sources.append(source)
    return {"sources": sources, "exceptions": exceptions}
