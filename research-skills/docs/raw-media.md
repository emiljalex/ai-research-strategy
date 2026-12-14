# R010 paired-media landmark verification

The local reader checks prearranged synchronization markers in two explicitly
authorized files. Give a mono, 16-bit integer PCM WAV with loud, sustained
bursts and a progressive, monochrome YUV4MPEG2 stream with full-frame bright
flashes. The supplied audio reader handles sample rates from 8 to 192 kHz. The
video reader accepts constant frame rates up to 240 fps and dimensions up to
4096 by 4096. Each file is limited to 25 MiB. The reader uses Python's
standard library and needs a host with descriptor-relative, no-follow file
opening. [Python WAV interface](https://docs.python.org/3/library/wave.html),
[MJPEGtools YUV4MPEG2 format](https://manpages.debian.org/unstable/mjpegtools/yuv4mpeg.5.en.html)

Point the manifest at existing files below its own directory. Supply
`purpose`, `principal`, and two source records named `audio` and `video`.
Each record needs `id`, `version`, `file` and an explicit allowlist in
`policy`. Supply `expected_sha256` where an existing custody record fixes the
file bytes. The helper checks both use policies before opening either file.

Supply at least two ordered, nonoverlapping `landmarks` for shared events.
Each row needs an `id`, an `audio_window_ms` and a `video_window_ms`. The
half-open windows identify where to look for each event on each source
timeline. Keep each window entirely within the supplied recording. Supply `tolerance_ms` for the largest permitted residual in the
constant-offset estimate. Nominal WAV time comes from the sample rate.
Nominal video time comes from the constant frame rate. The observed onset
resolution is bounded by those sampling intervals. Clock accuracy and events
between samples or frames require separate evidence.

| What the reader finds | What to do |
|---|---|
| Exactly one burst and one flash per window, with residuals within tolerance | Use `r010_alignment` with the same authorized source IDs and versions. Review the byte hashes, zero-based sample/frame indices and sampling intervals. |
| Missing or ambiguous marker, or a window beyond available media | Keep alignment unresolved. Confirm the event against the source files and correct the windows only if there is independent evidence. |
| Residual above tolerance | Keep the tested windows and the observed residual. Investigate drift, edits or a clock change before trying another alignment method. |
| Unsupported, corrupt or changed source | Preserve the original and investigate format, truncation or custody before reuse. |

The current detector evaluates sustained WAV amplitude and average frame luma.
It is suited to prepared synchronization markers. Speech transcription, speaker
attribution, on-screen action interpretation, edited or variable-rate footage,
and timing verification against a physical capture device remain separate review
tasks. An R010 quote or speaker cannot inherit verification from a timing match.

Run `python3 -m research_skills inspect-media manifest.json` from the library root
to inspect a declared pair. Run the fixture tests from the collection root. They construct actual WAV and
YUV4MPEG2 bytes in a disposable directory using an explicit sample schedule
and an explicit frame schedule, then exercise the local reader.

```sh
python3 -m unittest discover -s evals -p test_media.py -v
```

The observed run recovered three +200 ms offsets and rejected a changed third
frame with 120 ms residual at a 50 ms gate. A separate Core Audio probe confirmed
the synthetic WAV's format and duration. The host file identifier returned
generic data for YUV4MPEG2, so the raw video observation rests on its stream
header and decoded frame bytes. Human listening or capture-device calibration
is still needed where the source claim depends on either. [Observed results](../evals/results/media-observations.json)
