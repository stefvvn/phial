# Recording quality, Hybrid MP4, classic MP4 and MKV
Proposed product and engineering contract · v0.1.28 baseline

## What the player sees

Settings → Recording, directly below resolution and FPS. Keep the quality and encoding controls visible together for every preset in library/view.blood (quality). Show them in game overrides too.

| Control | Options | Initial value |
| --- | --- | --- |
| Quality | Low · Standard · High · Custom | Derive from current values |
| Resolution | 720p · 1080p · 1440p · 4K · Display | Preserve current |
| FPS | 30 · 60 · 120 | Preserve current |
| Bitrate | 8 · 15 · 20 · 30 · 50 · 80 Mbps · Custom 2–150 | Preserve current |
| Video encoder | GPU (recommended) · CPU (software, separate implementation) | GPU |
| Selected GPU | Automatic · named compatible adapters | Automatic |
| Video codec | H.264 · HEVC (H.265) · AV1 when implemented and supported | Keep existing choice, H.264 on fresh installs |
| File format | Hybrid MP4 (recommended) · MP4 (classic) · MKV | Hybrid MP4 |
| Summary | Example — HEVC · Hybrid MP4 · 1440p60 · 30 Mbps · about 13.5 GB/h before audio | Reflect pending and active values separately |

H.264 favors compatibility. HEVC targets better quality per byte. MKV packages the same encoded tracks differently. Switching containers alone should have little effect on performance or file size. At the same requested bitrate do not forecast storage savings for a different codec.

The format applies to new manual recordings, automatic sessions, hotkey clips and auto clips. Screenshots stay unchanged. Offer “Make MP4 copy” in the library. Discord output stays H.264/AAC MP4 where a conversion is needed. Keep originals untouched. Show an MKV compatibility hint before first use. Display the actual codec and container in clip details and Performance.

## Recording quality panel

Use four selectable tiles with the existing Phial values. Low is 720p60 at 8 Mbps, Standard is 1080p60 at 15 Mbps, High is 1440p60 at 30 Mbps. Custom preserves the current values. Keep the numeric fields editable below in a three-column row. Then show Video encoder, Selected GPU and Video codec in one row, with File format and the projected cost below. Wrap in fixed order at narrow widths. Use native themed controls, full GPU name on focus or hover, selected checkmark and keyboard navigation. The reference supplies the control grouping. Preserve Phial's seven themes and existing defaults.

Change clip/settings.blood Settings.preset and use_preset so neither reads nor resets hevc. Changing one numeric control selects Custom. Changing codec, GPU or container preserves the quality preset. Preserve older nonstandard numeric values verbatim until edited. A display smaller than the requested size shows the effective capture size. Stage edits together and apply once to prevent multiple encoder restarts. Back offers Apply or Discard for unsaved edits.

### Encoder and adapter behavior

- GPU uses the hardware encoder for the chosen adapter. Automatic keeps today's default device when compatible. Enumerate DXGI adapters off-thread, excluding software adapters. Match the live device to the hardware transform through its LUID. Persist a local device identity stable across reboot, never an enumeration index or LUID alone. On ambiguous matches ask for reselection. Show the actual adapter beside Automatic and in the dashboard.
- win/gpu.blood Gpu.open currently creates the device before reading its adapter. Accept an explicit adapter at creation, then pass its device and actual LUID through capture, scaler and win/encoder.blood. Validate window, monitor and hybrid GPU capture. If a cross-adapter path fails or requires unbounded copies, disable that combination with a reason. Do not copy full frames through system RAM in the hardware path.
- CPU means a real software encoder. The current hardware transform path cannot deliver that by changing a flag. Prototype a separate H.264 software backend first. Validate supported dimensions, latency, keyframe requests and timestamp parity. Use a bounded transfer queue and asynchronous GPU readback. Never wait in video_task. Report overload, count observed queue overflow and suggest lower settings. Do not silently activate CPU fallback. Disable GPU picker while retaining its selection. Only list other CPU codecs after verification.
- If an adapter disappears, keep the saved preference and explain the failure. Offer Use Automatic. On unattended startup allow a compatible automatic hardware adapter with a visible notice, preserving codec and privacy. Never record a desktop in place of an unavailable game window. Surface both preferred and effective settings.
- Delivery order — existing GPU path and independent controls, Hybrid MP4 as the default, explicit adapter selection, MKV, then optional CPU and AV1 backends. Mark unfinished choices unavailable with a reason in previews. Hide unimplemented backends in public builds.
- Checks — HEVC survives each preset and restart. Switching GPU changes the actual encoder device. Single-GPU machines show the resolved name. Two identically named adapters, driver reset, removal, pending edits, CPU saturation and GPU return all preserve a valid state. Run encoder tests on available hardware and record untested combinations explicitly.

## State transitions

- Codec is fixed for one encoder generation. Container belongs to an output file. A format-only change applies to the next file without flushing replay. A codec change requires a fresh replay buffer. Show the lost history duration and offer “Apply now” or “After this game”. Never splice two codecs into a file.
- During recording, queue incompatible changes until the file closes. Keep pending saves bound to their original format and codec. Disallow simultaneous conflicting replay history. Show “Finishing recording” while draining. A failed reopen restores the last working combination and reports the reason.
- Set global file_format to hybrid_mp4 for fresh installs, reset to defaults and upgrades without a format field. Preserve explicit mp4 (classic), mkv and hybrid_mp4 choices. Missing per-game values inherit the global choice. Retain hevc for old settings. Resolve absent video_codec from hevc, migrate to an explicit enum and synchronize the legacy boolean on writes. Unknown values fall back safely with a visible warning. An old build reads AV1 as H.264. Avoid two independent sources of truth.
- Probe the active adapter, requested size, FPS and hardware encoder profile outside the capture task. Cache by adapter, driver and format. Invalidate on device change. Distinguish encoder unavailable, decoder unavailable and transient resource exhaustion. A capability listing is provisional until actual initialization succeeds. No silent software encoding. Keep current capture running if a preference cannot be applied.
- AV1 is an independent later milestone. Do not expose a functioning selector until hardware encode, bitstream parsing, keyframe detection, codec configuration, both muxers, playback and share conversion pass. A decoder alone never qualifies. No assumption about this PC's encoder support.

## Hybrid MP4 · default

Show “Hybrid MP4 (recommended)” first. Explain it as “Saves recoverable sections while recording. Finishes as a standard MP4 for playback and editing.” Offer “MP4 (classic)” for the existing Phial writer with its own repair path and “MKV” for Matroska. Both MP4 choices produce .mp4 files and use the same codec options. Existing files and export presets stay unchanged.

1. Follow the [OBS Hybrid MP4 approach](https://obsproject.com/kb/hybrid-mp4). Write a distinct Phial-owned .hybrid.part file with MP4 initialization data and movie fragments (moof and mdat). Start fragments at video keyframes, targeting about one second where possible. Preserve timestamps, separate audio tracks and silence placement. Keep writes and flushes on the writer task.
2. Checkpoint marks, reactions, waveforms, match data and session identity alongside complete fragments. Protect uncertain files from cleanup. Saved clips use the selected writer too. Unsaved replay still lives only in RAM.
3. On clean stop build ordinary MP4 sample tables over existing media and hide fragmentation through a soft remux without re-encoding or copying the full recording. Preserve a recoverable layout until the final index is durable. Journal header edits for restart. Verify track bounds, duration and seeking before publishing the final name.
4. On startup distinguish hybrid partials from classic .mp4.part and .mkv.part files by ownership and validated structure. Recover complete fragments only, including after interrupted finalization. Make retries idempotent. Preserve the partial on failure or low disk space. Show recovered duration or a retry action. Never silently switch formats.
5. Verify independent decoding of completed fragments before Phial repair. Interrupt initialization, media writes, metadata, final index, header updates and rename. Validate clean and recovered files with ffprobe and Windows playback, including seeking, multi-track sync, events and files over 4 GB. Measure actual lost footage. Unflushed data may be lost.

## Shared recording model and direct MKV

1. Extract an encoded track description, timestamped sample and metadata model from clip/tape.blood, clip movie code and recorder/tape.blood. Include track identity, timebase, configuration bytes, keyframe flag, presentation and decode timestamps, duration, payload and discontinuities. Keep existing MP4 alignment, indexes and recovery intact. Capture still feeds the same ring. Only the save and writer tasks select a muxer.
2. Start with a constrained Matroska writer in clip. Emit EBML header, streaming Segment, Info, track definitions and bounded timestamped Clusters to a unique .mkv.part. Start clusters at video keyframes where practical, respect signed block time limits and maintain sparse seek entries. Write interleaved mixed AAC first among audio tracks, then optional Game and Voice, preserving silence placement and a common origin. Use the official [codec mappings](https://www.matroska.org/technical/codec_specs.html) and [element definitions](https://www.matroska.org/technical/elements.html). Verify configuration records and NAL framing against independent readers.
3. On normal close write Cues, duration, searchable metadata and seek information. Flush and close before atomic rename. Keep memory proportional to a bounded write batch and sparse index. Do not write a full MP4 first or re-encode during recording.
4. Store portable chapter labels for major moments plus a versioned Phial metadata payload in Matroska Tags or Attachments. Freeze the representation after a round-trip prototype. Preserve marks, reactions, match summary, waveform, source basename, automatic reason and session ownership. Checkpoint metadata incrementally in a private recovery journal if necessary. No credentials, full paths or player identifiers. Match enrichment must continue to work after a late result.
5. On restart recover only Phial-owned, inactive partials. Validate lengths, track settings and timestamps, salvage complete blocks to a new output, rebuild cues, verify readability and preserve the original partial on failure. No automatic cleanup eligibility if ownership or stars are uncertain. Bound recovery reads on malformed files.
6. Centralize file recognition for listing, search, metadata, rename, stars, thumbnails, skimming, frame stepping, trim, playback, upload, disk accounting and recovery. Cover uppercase extensions and equal basenames with different extensions. Preserve old MP4 keys. Never broaden recorder/tidy.blood to arbitrary MKVs. Require the existing session, as-saved name and readable-star protections plus known writer provenance.
7. Prefer direct playback. Probe Windows playback and seeking with real fixtures. Where the container alone blocks playback, offer a local remux with size and destination shown first. A missing decoder requires a separate explanation. For sharing, remux compatible streams to MP4 without generation loss. Transcode only for incompatible tracks, exact edits or size limits. Delete only owned temporary intermediates. Cancellation leaves the source and existing destinations intact.

## Delivery and acceptance

| Slice | Must pass before moving on |
| --- | --- |
| Controls and MP4 refactor | Old settings, H.264 and HEVC MP4 regression fixtures, live switch deferral, no buffer loss on format-only edits |
| Hybrid MP4 default | Verify fresh install, upgrade, reset, inheritance and explicit choices across restart. Pass interruption and playback checks above before release. |
| MKV clips | Both codecs, mixed and separate tracks, metadata round-trip, seeking, thumbnails, same-name files, MP4 copy with matching decoded content |
| Long sessions | Direct writer, concurrent replay save, multi-hour and over-4-GB fixture, low disk, forced termination mid-block, finalization retry, correct cleanup exclusions |
| Public toggle | Full library flow, Discord and upload preparation, Windows playback or explicit compatibility path, independent ffprobe and MKVToolNix validation, privacy checks |
| AV1 | Separate supported and unsupported adapter tests plus feature parity across the pipeline |

Test audio/video start and end against known flash/tone fixtures to within one video frame plus one AAC packet, with no accumulating drift. Compare Hybrid MP4, classic MP4 and MKV on the same input under normal and saturated CPU load. Reject additional reproducible capture stalls. A crash may lose the incomplete tail. Never promise a completely lossless recovery.

For all three writers, expose validated recovery outcomes to [P0 crash reporting](crash-reporting.md). Recovery proceeds independently of consent and connectivity. Correlate incidents locally and omit filenames from reports. An unfinished file alone does not establish a crash.
