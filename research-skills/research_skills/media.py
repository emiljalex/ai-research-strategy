"""Inspect prepared timing markers in scoped WAV and YUV4MPEG2 sources."""

from contextlib import ExitStack
from fractions import Fraction
from hashlib import sha256
import io
import os
from pathlib import Path
import re
import stat
import struct
import wave

from .evidence import can_use
from .foundation import _policy_date, _scope_restriction, multimodal

MAX_MEDIA_BYTES = 25 * 1024 * 1024
AUDIO_AMPLITUDE = 16384
AUDIO_MINIMUM_MS = 5
VIDEO_LUMA = 200


def _identifier(record, field):
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a nonempty string")
    return value


def _read_file(base, relative, suffix):
    """Read one explicitly named regular file without following symlinks."""
    if not isinstance(relative, str) or not relative or "\\" in relative or "\x00" in relative:
        raise ValueError("media file must be a root-relative local path")
    path = Path(relative)
    if path.is_absolute() or not path.parts or ".." in path.parts:
        raise ValueError("media file must be a root-relative local path")
    if path.suffix.lower() != suffix:
        raise ValueError(f"media file must have suffix {suffix}")
    if os.open not in os.supports_dir_fd or not hasattr(os, "O_NOFOLLOW"):
        raise ValueError("scoped media reading requires directory handles with no-follow support")
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    file_flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
    with ExitStack() as stack:
        directory = os.open(base, directory_flags)
        stack.callback(os.close, directory)
        for part in path.parts[:-1]:
            directory = os.open(part, directory_flags, dir_fd=directory)
            stack.callback(os.close, directory)
        descriptor = os.open(path.name, file_flags, dir_fd=directory)
        stack.callback(os.close, descriptor)
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > MAX_MEDIA_BYTES:
            raise ValueError("media file must be regular and no larger than 25 MiB")
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            payload = stream.read(MAX_MEDIA_BYTES + 1)
        if len(payload) > MAX_MEDIA_BYTES:
            raise ValueError("media file exceeds 25 MiB")
        return payload


def _onsets(states, minimum_units):
    """Require a preceding low-value unit and a sustained high-value run."""
    onsets = []
    start = 0
    duration = 0
    for index, active in enumerate(states):
        if active:
            duration += 1
            if duration == 1:
                start = index
            if duration == minimum_units and start > 0:
                onsets.append(start)
        else:
            duration = 0
    return onsets


def _wave_markers(raw):
    try:
        with wave.open(io.BytesIO(raw)) as recording:
            rate = recording.getframerate()
            count = recording.getnframes()
            if (recording.getnchannels() != 1 or recording.getsampwidth() != 2
                    or recording.getcomptype() != "NONE" or not 8000 <= rate <= 192000):
                raise ValueError("audio must be mono 16-bit PCM at 8–192 kHz")
            if hasattr(recording, "getformat") and recording.getformat() != wave.WAVE_FORMAT_PCM:
                raise ValueError("audio must use integer PCM")
            if count == 0 or count * 2 > len(raw):
                raise ValueError("invalid WAV sample count")
            samples = recording.readframes(count)
    except (EOFError, struct.error, wave.Error) as error:
        raise ValueError("invalid PCM WAV stream") from error
    if len(samples) != count * 2:
        raise ValueError("incomplete WAV sample data")
    states = (abs(value) >= AUDIO_AMPLITUDE for (value,) in struct.iter_unpack("<h", samples))
    minimum = (rate * AUDIO_MINIMUM_MS + 999) // 1000
    return _onsets(states, minimum), Fraction(1000, rate), {
        "format": "wave_pcm_s16le_mono", "sample_rate_hz": rate, "samples": count,
    }


def _video_markers(raw):
    stream = io.BytesIO(raw)
    line = stream.readline(513)
    if not line.endswith(b"\n") or not line.startswith(b"YUV4MPEG2 "):
        raise ValueError("invalid YUV4MPEG2 header")
    fields = line[len(b"YUV4MPEG2 "):-1].split(b" ")
    tags = {field[:1]: field[1:] for field in fields}
    if (len(tags) != len(fields) or set(tags) - {b"W", b"H", b"F", b"I", b"A", b"C"}
            or tags.get(b"I") != b"p" or tags.get(b"C") != b"mono"):
        raise ValueError("video must use explicit progressive monochrome YUV4MPEG2")
    width, height = (tags.get(name, b"") for name in (b"W", b"H"))
    rate = re.fullmatch(rb"([0-9]{1,7}):([0-9]{1,7})", tags.get(b"F", b""))
    if not width.isdigit() or not height.isdigit() or rate is None:
        raise ValueError("video needs valid dimensions and a constant frame rate")
    width, height = int(width), int(height)
    numerator, denominator = (int(part) for part in rate.groups())
    if (not 0 < width <= 4096 or not 0 < height <= 4096 or not denominator
            or not denominator <= numerator <= denominator * 240):
        raise ValueError("video dimensions or frame rate exceed inspection bounds")
    frame_size = width * height
    active_frames = []
    while marker := stream.readline(7):
        if marker != b"FRAME\n":
            raise ValueError("ambiguous or invalid YUV4MPEG2 frame header")
        frame = stream.read(frame_size)
        if len(frame) != frame_size:
            raise ValueError("incomplete YUV4MPEG2 frame")
        active_frames.append(sum(frame) >= VIDEO_LUMA * frame_size)
    if not active_frames:
        raise ValueError("video needs at least one frame")
    return _onsets(active_frames, 1), Fraction(1000 * denominator, numerator), {
        "format": "yuv4mpeg2_8bit_mono_progressive", "width": width, "height": height,
        "frame_rate": f"{numerator}:{denominator}", "frames": len(active_frames),
    }


def _windows(landmarks):
    previous_ends = {"audio": 0, "video": 0}
    identifiers = set()
    for landmark in landmarks:
        if not isinstance(landmark, dict):
            raise ValueError("landmarks must contain records")
        identifier = _identifier(landmark, "id")
        if identifier in identifiers:
            raise ValueError("landmark identifiers must be unique")
        identifiers.add(identifier)
        for modality in previous_ends:
            field = f"{modality}_window_ms"
            window = landmark.get(field)
            if (not isinstance(window, list) or len(window) != 2
                    or any(type(time) is not int for time in window)
                    or not previous_ends[modality] <= window[0] < window[1]):
                raise ValueError(f"{field} must be an ordered, disjoint positive-duration window")
            previous_ends[modality] = window[1]


def inspect_media(data, base):
    """Return observed marker locators and an R010 cross-source timing check."""
    purpose, principal = (_identifier(data, field) for field in ("purpose", "principal"))
    tracks = {name: data.get(name) for name in ("audio", "video")}
    if any(not isinstance(track, dict) for track in tracks.values()):
        raise ValueError("audio and video must contain versioned source records")
    identities = {
        name: {field: _identifier(source, field) for field in ("id", "version")}
        for name, source in tracks.items()
    }
    if identities["audio"]["id"] == identities["video"]["id"]:
        raise ValueError("media sources require distinct source IDs")
    denied = [
        identities[name] for name, source in tracks.items() if not can_use(source, purpose, principal)
    ]
    if denied:
        return {"status": "unresolved", "reason": "policy_not_authorized", "excluded": denied}

    landmarks = data.get("landmarks")
    tolerance = data.get("tolerance_ms")
    if not isinstance(landmarks, list) or len(landmarks) < 2:
        raise ValueError("provide at least two independent incident landmarks")
    if type(tolerance) is not int or tolerance < 0:
        raise ValueError("tolerance_ms must be a nonnegative integer")
    _windows(landmarks)
    observations, sources = {}, {}
    parsers = {"audio": (".wav", _wave_markers), "video": (".y4m", _video_markers)}
    for name, (suffix, parser) in parsers.items():
        track = tracks[name]
        try:
            raw = _read_file(base, track.get("file"), suffix)
        except OSError as error:
            raise ValueError(f"{name} media could not be read within the supplied root") from error
        digest = sha256(raw).hexdigest()
        expected = track.get("expected_sha256")
        if expected is not None and expected != digest:
            raise ValueError(f"{name} media does not match expected_sha256")
        onsets, period, metadata = parser(raw)
        units = metadata["samples"] if name == "audio" else metadata["frames"]
        captured_duration = units * period
        observations[name] = (onsets, period, captured_duration)
        sources[name] = identities[name] | metadata | {
            "sha256": digest, "grid_ms": float(period), "duration_ms": float(captured_duration),
        }

    rows, anchors = [], []
    for landmark in landmarks:
        row = {"id": landmark["id"]}
        for name, (indices, period, duration) in observations.items():
            start, end = landmark[f"{name}_window_ms"]
            if end > duration:
                row[name] = {"window_ms": [start, end], "reason": "window_outside_capture"}
                continue
            found = [index for index in indices if start <= index * period < end]
            row[name] = {"window_ms": [start, end], "candidate_count": len(found)}
            if len(found) == 1:
                row[name].update({"index": found[0], "onset_ms": round(found[0] * period)})
        if all("onset_ms" in row[name] for name in observations):
            anchors.append({"local_ms": row["audio"]["onset_ms"],
                            "reference_ms": row["video"]["onset_ms"], "verified": True})
            row["status"] = "observed_pair"
        else:
            row["status"] = "unresolved_marker"
        rows.append(row)

    result = {"sources": sources, "landmarks": rows, "alignment": None, "r010_alignment": None,
              "method": "prepared_amplitude_and_full_frame_luma_onsets",
              "thresholds": {"audio_amplitude": AUDIO_AMPLITUDE,
                             "audio_minimum_ms": AUDIO_MINIMUM_MS, "video_mean_luma": VIDEO_LUMA},
              "interpretation": "Prepared marker timing only. Speech and speaker identity remain for review."}
    if len(anchors) != len(landmarks):
        return result | {"status": "unresolved", "reason": "missing_or_ambiguous_prepared_marker"}
    plan = {"source_id": identities["audio"]["id"], "reference_id": identities["video"]["id"],
            "tolerance_ms": tolerance, "anchors": anchors}
    scope = {"purpose": purpose, "principal": principal, "sources": list(tracks.values())}
    alignment = multimodal(scope | {"alignments": [plan]})["alignments"][0]
    if alignment["status"] == "aligned":
        result["r010_alignment"] = plan
    return result | {"status": alignment["status"], "alignment": alignment}


def inspect_screenshots(data, base):
    """Extract text candidate regions from independently authorized local images."""
    import json
    import platform
    import subprocess
    from tempfile import TemporaryDirectory

    purpose, principal = (_identifier(data, field) for field in ("purpose", "principal"))
    images = data.get("images")
    if not isinstance(images, list) or not 1 <= len(images) <= 16 or any(not isinstance(row, dict) for row in images):
        raise ValueError("provide 1–16 image source records")
    identities = [(_identifier(row, "id"), _identifier(row, "version")) for row in images]
    if len(set(identities)) != len(identities):
        raise ValueError("duplicate image source version")
    audience = _identifier(data, "audience") if "audience" in data else None
    as_of = _policy_date(data["as_of"], "as_of") if "as_of" in data else None
    prepared = []
    for identity, row in zip(identities, images):
        if not can_use(row, purpose, principal):
            continue
        policy = row["policy"]
        if ("audiences" in policy and audience is None) or _scope_restriction(policy, audience, as_of):
            continue
        stamp = row.get("timestamp_ms")
        if stamp is not None and (type(stamp) is not int or stamp < 0):
            raise ValueError("timestamp_ms must be a nonnegative integer")
        suffix = Path(_identifier(row, "file")).suffix.lower()
        if suffix not in {".png", ".jpg", ".jpeg"}:
            raise ValueError("screenshot adapter supports PNG and JPEG")
        try:
            raw = _read_file(base, row["file"], suffix)
        except OSError as error:
            raise ValueError("image could not be read within the supplied root") from error
        digest = sha256(raw).hexdigest()
        if row.get("expected_sha256", digest) != digest:
            raise ValueError("screenshot fingerprint changed")
        valid_header = (raw.startswith(b"\x89PNG\r\n\x1a\n") if suffix == ".png" else raw.startswith(b"\xff\xd8\xff"))
        if not valid_header:
            raise ValueError("screenshot bytes disagree with image type")
        prepared.append((*identity, stamp, digest, raw))
    output = {"method": "apple_vision_local_ocr", "sources": [], "excluded_count": len(images) - len(prepared)}
    if not prepared:
        return output | {"status": "unavailable"}
    swift = Path("/usr/bin/swiftc")
    if platform.system() != "Darwin" or not swift.is_file():
        return output | {"status": "adapter_unavailable"}
    with TemporaryDirectory(prefix="rsl-screenshot-ocr-") as temp:
        binary = Path(temp) / "vision-reader"
        adapter = Path(__file__).parent / "adapters/screenshot_vision.swift"
        try:
            built = subprocess.run([str(swift), "-module-cache-path", str(Path(temp) / "modules"), str(adapter),
                                    "-o", str(binary)], capture_output=True, check=False, timeout=45)
        except (OSError, subprocess.TimeoutExpired):
            return output | {"status": "adapter_unavailable"}
        if built.returncode:
            return output | {"status": "adapter_unavailable"}
        for ident, version, stamp, digest, raw in prepared:
            try:
                read = subprocess.run([str(binary)], input=raw, capture_output=True, check=False, timeout=20)
                if read.returncode:
                    raise ValueError("OCR operation returned a failure")
                lines = json.loads(read.stdout)
            except (OSError, ValueError, subprocess.TimeoutExpired):
                output["sources"].append({"source_id": ident, "source_version": version, "sha256": digest,
                                          "status": "extraction_failed"})
                continue
            rows = [{
                "locator": {"coordinate_system": "normalized_oriented_image_lower_left",
                            "bounds_xywh": line["bounds"], "index": index, "timestamp_ms": stamp},
                "text": line["text"], "recognition_confidence": line["confidence"],
                "layer": "machine_extraction", "review": "verify_against_original_pixels",
            } for index, line in enumerate(lines)]
            output["sources"].append({"source_id": ident, "source_version": version, "sha256": digest,
                                      "status": "extracted" if rows else "no_text_recognized", "lines": rows})
    status = "partial" if any(row["status"] == "extraction_failed" for row in output["sources"]) else "inspected"
    return output | {"status": status}
