"""Exercise R010 against actual PCM WAV samples and YUV4MPEG2 frame bytes."""

from hashlib import sha256
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import wave

from research_skills.foundation import multimodal
from research_skills.media import inspect_media


AUDIO_TIMES_MS = (400, 1200, 2000)
VIDEO_TIMES_MS = (600, 1400, 2200)
DURATION_MS = 2600
POLICY = {"purposes": ["synthetic_validation"], "principals": ["evaluator"]}


def write_capture(base, audio_times=AUDIO_TIMES_MS, video_times=VIDEO_TIMES_MS):
    """Create independent sample and frame schedules with known physical offsets."""
    audio_rate = 8000
    frames_per_second = 25
    samples = [0] * (DURATION_MS * audio_rate // 1000)
    for milliseconds in audio_times:
        start = milliseconds * audio_rate // 1000
        for index in range(start, start + audio_rate * 45 // 1000):
            samples[index] = 24000 if (index - start) % 8 < 4 else -24000
    with wave.open(str(base / "take.wav"), "wb") as output:
        output.setparams((1, 2, audio_rate, 0, "NONE", "not compressed"))
        output.writeframes(struct.pack(f"<{len(samples)}h", *samples))

    width, height = 32, 24
    flash_frames = {ms * frames_per_second // 1000 for ms in video_times}
    with (base / "view.y4m").open("wb") as output:
        output.write(f"YUV4MPEG2 W{width} H{height} F{frames_per_second}:1 Ip A1:1 Cmono\n".encode("ascii"))
        for frame in range(DURATION_MS * frames_per_second // 1000):
            luma = 235 if frame in flash_frames else 16
            output.write(b"FRAME\n" + bytes([luma]) * (width * height))


def make_manifest():
    return {
        "purpose": "synthetic_validation", "principal": "evaluator",
        "audio": {"id": "capture-audio", "version": "1", "file": "take.wav", "policy": dict(POLICY)},
        "video": {"id": "capture-video", "version": "1", "file": "view.y4m", "policy": dict(POLICY)},
        "landmarks": [
            {"id": "start", "audio_window_ms": [280, 540], "video_window_ms": [460, 740]},
            {"id": "middle", "audio_window_ms": [1080, 1340], "video_window_ms": [1260, 1540]},
            {"id": "end", "audio_window_ms": [1880, 2140], "video_window_ms": [2060, 2340]},
        ],
        "tolerance_ms": 50,
    }


class MediaCases(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.base = Path(scratch.name)
        self.manifest = make_manifest()
        write_capture(self.base)

    def test_reads_raw_bytes_and_measures_known_offset(self):
        result = inspect_media(self.manifest, self.base)
        self.assertEqual(result["status"], "aligned")
        self.assertEqual(result["alignment"]["offset_ms"], 200)
        self.assertEqual(result["alignment"]["max_residual_ms"], 0)
        self.assertEqual(result["alignment"]["verified_anchors"], 3)
        self.assertEqual(result["sources"]["video"]["grid_ms"], 40)
        self.assertEqual(result["sources"]["audio"]["grid_ms"], 0.125)
        self.assertEqual([row["audio"]["index"] for row in result["landmarks"]], [3200, 9600, 16000])
        self.assertEqual([row["video"]["index"] for row in result["landmarks"]], [15, 35, 55])
        for modality in ("audio", "video"):
            data = (self.base / self.manifest[modality]["file"]).read_bytes()
            self.assertEqual(result["sources"][modality]["sha256"], sha256(data).hexdigest())

    def test_observed_anchors_reject_drift(self):
        write_capture(self.base, video_times=(600, 1400, 2320))
        result = inspect_media(self.manifest, self.base)
        self.assertEqual(result["status"], "unresolved")
        self.assertEqual(result["alignment"]["reason"], "anchor_residual_exceeds_tolerance")
        self.assertEqual(result["alignment"]["max_residual_ms"], 120)
        self.assertIsNone(result["alignment"]["offset_ms"])
        self.assertIsNone(result["r010_alignment"])

    def test_missing_and_multiple_markers_cannot_silently_disappear(self):
        write_capture(self.base, audio_times=(400, 500, 1200, 2000), video_times=(600, 1400))
        result = inspect_media(self.manifest, self.base)
        self.assertEqual(result["status"], "unresolved")
        self.assertEqual(result["reason"], "missing_or_ambiguous_prepared_marker")
        self.assertEqual(result["landmarks"][0]["audio"]["candidate_count"], 2)
        self.assertEqual(result["landmarks"][2]["video"]["candidate_count"], 0)
        self.assertIsNone(result["r010_alignment"])

    def test_window_partly_outside_capture_cannot_verify_uniqueness(self):
        self.manifest["landmarks"][-1]["video_window_ms"] = [2060, 2700]
        result = inspect_media(self.manifest, self.base)
        self.assertEqual(result["status"], "unresolved")
        self.assertEqual(result["landmarks"][-1]["video"]["reason"], "window_outside_capture")
        self.assertIsNone(result["r010_alignment"])

    def test_policy_denial_precedes_all_media_reads(self):
        self.manifest["video"]["policy"] = {"purposes": ["other"], "principals": ["evaluator"]}
        self.manifest["video"]["file"] = "../undisclosed.y4m"
        with patch("research_skills.media._read_file", side_effect=AssertionError("read attempted")):
            result = inspect_media(self.manifest, self.base)
        self.assertEqual(result["reason"], "policy_not_authorized")
        self.assertEqual(result["excluded"], [{"id": "capture-video", "version": "1"}])

    def test_unsafe_path_symlink_and_expected_hash_mismatch(self):
        self.manifest["audio"]["file"] = "../take.wav"
        with self.assertRaisesRegex(ValueError, "root-relative"):
            inspect_media(self.manifest, self.base)
        (self.base / "alias.wav").symlink_to("take.wav")
        self.manifest["audio"]["file"] = "alias.wav"
        with self.assertRaisesRegex(ValueError, "could not be read"):
            inspect_media(self.manifest, self.base)
        self.manifest["audio"]["file"] = "take.wav"
        self.manifest["audio"]["expected_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "expected_sha256"):
            inspect_media(self.manifest, self.base)

    def test_truncated_video_and_audio_reject_before_alignment(self):
        video = self.base / "view.y4m"
        video.write_bytes(video.read_bytes()[:-5])
        with self.assertRaisesRegex(ValueError, "incomplete YUV4MPEG2"):
            inspect_media(self.manifest, self.base)
        write_capture(self.base)
        audio = self.base / "take.wav"
        audio.write_bytes(audio.read_bytes()[:-1])
        with self.assertRaisesRegex(ValueError, "incomplete WAV"):
            inspect_media(self.manifest, self.base)

    def test_machine_alignment_does_not_make_an_overlapped_quote_verified(self):
        timing = inspect_media(self.manifest, self.base)
        annotation = "I clicked Submit."
        source = self.manifest["audio"] | {"text": annotation, "modality": "audio"}
        output = multimodal({
            "purpose": self.manifest["purpose"], "principal": self.manifest["principal"],
            "sources": [source, self.manifest["video"]],
            "alignments": [timing["r010_alignment"]],
            "segments": [
                {"id": kind, "kind": kind, "source_id": source["id"], "source_version": "1",
                 "text": annotation, "start": 0, "end": len(annotation), "speaker": "speaker-uncertain",
                 "overlap": True}
                for kind in ("observation", "quote")
            ],
        })
        self.assertEqual(output["alignments"][0]["status"], "aligned")
        self.assertEqual(len(output["evidence"]), 1)
        self.assertEqual(output["evidence"][0]["kind"], "reported_action")
        self.assertIsNone(output["evidence"][0]["speaker"])
        self.assertIn({"id": "quote", "reason": "quote_unverified"}, output["unresolved"])


if __name__ == "__main__":
    unittest.main()
