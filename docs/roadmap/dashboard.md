# Phial performance dashboard
Product and engineering proposal · baseline v0.1.28 · 30 December 2026

## Purpose

Answer four questions within a glance. Is capture working? How much does it cost? How long can I keep recording? What would changing quality do? A player should never have to alt-tab into Task Manager to find out whether a replay is ready.

## Experience

Open Settings → Recording → Performance, beside the existing size estimate. Use a full-width detail view with Back, preserving the tab and scroll position. Avoid squeezing a seventh chip onto the tab strip. Keyboard traversal follows reading order. Escape returns to Recording. Closing Settings releases the sampler. No game overlay.

On entry show a timestamped snapshot. Obtain a second sample one second later to fill the rates, then stay still. Refresh repeats this. **Measure 60 s** explicitly starts a bounded live session. Stop freezes the last result. The last 60 samples live in memory only. Leaving or minimizing ends the run. Returning shows a dated result with Refresh. An uninterrupted 60-second run is optional.

### Example screen copy and order

Illustrative values, decimal units. The process and buffer figures are from a previous game recording. Other values illustrate the design.

| Section | Primary line | Secondary line or action |
| --- | --- | --- |
| Capture | Recording game · 12 min 08 s | 2560 × 1440 · H.264 · target 60 FPS |
| Replay | 120 s ready of 120 s | 666 MB encoded video and audio |
| Memory | Recorder 792 MB · Library 155 MB | Replay data is already held by the recorder |
| Processing | Recorder CPU 0.3% · Library CPU 0.1% | Video encode engine 32% · Details |
| Delivery | 59.9 encoded FPS | 2 repeated inputs · last 10 s |
| Recording drive | 5.7 MB/s writing · about 20.5 GB/h | 42 GB until cleanup · about 2 h at this rate |
| Last export | 30 s → 9.4 MB in 6.2 s | Library peak 384 MB · View details |

Show the current state first, then a single compact warning if action is needed. Keep every row at a stable height. Use existing glass panels, themed accents, tabular figures, a labeled capacity bar and no decorative animation. Provide textual equivalents for graphs and buttons for every hover detail. At narrow widths stack label and value in predefined rows. Test all seven themes and 100–200% scaling.

During measurement, show one selectable 60-second plot for FPS, CPU, RAM or writes. Fixed time axis, explicit units, gaps for missing samples, no smoothing. FPS has a labeled target line. Stop shows duration, average, peak and valid sample count. Only redraw for changed visible values or a new measurement point. No continuous animation.

## Measurement contract

| Field | Definition and caveats |
| --- | --- |
| State | Distinguish offline, starting, buffering, replay ready, writing a recording, finalizing and failed. A manual or scheduled start request alone does not prove a file is growing. Use writer acknowledgement. Keep replay readiness independent of file state. |
| Current format | Active encoder dimensions, codec, target FPS and writer (Hybrid MP4 by default, classic MP4 or MKV). Show pending settings separately until acknowledged. |
| Replay | Existing Seconds and Bytes report held media and summed encoded tracks. Never add these bytes to working set or subtract them to claim exact overhead. Mark a missed ring snapshot as stale. |
| RAM | Process working set from Windows for recorder and library separately. Explain shared pages. Private commit is optional in Details and is not physical RAM. Do not sum process peaks recorded at different times. |
| CPU | 100 × delta(user + kernel process time) / (elapsed wall time × active logical processors), same time units. Use monotonic timestamps and actual elapsed intervals. Show one decimal, under 0.1% where appropriate. |
| FPS | Existing Frames counts successful encoder submissions, including repeats. Label it Submitted FPS. Count completed video access units separately after packet parsing, excluding configuration-only packets. Validate one count per picture against saved samples before labeling Encoded FPS. Neither measures game FPS. |
| Repeats and gaps | Count deliberate resubmissions on the repeat branch. Track longest interval between new source pictures and encoder output separately. Static desktops, low-FPS games, minimization and switching can all cause gaps. Never derive “dropped frames” from target minus actual. Report only explicitly observed losses by stage, otherwise show unavailable. |
| Video rate | Delta of cumulative encoded video payload bytes × 8 / seconds / 1,000,000. Ring size changes cannot measure throughput after it fills. |
| Recording writes | Successful recording writer bytes across all three formats / elapsed seconds. Exclude replay buffering, clip saves, exports and unrelated I/O. Label as application writes, not physical disk throughput. Use a separate cumulative counter for completed clip saves if needed. |
| GPU | Optional Details. Resolve recorder/library PID and adapter, then sample Windows GPU Engine counters only on demand. Separate Video Encode, Video Decode and 3D. Report busiest matching engine with adapter name. Never sum percentages across engines. Missing or contradictory VRAM accounting suppresses that figure. |
| Export | Worker records path type (copy, trim, encode), duration selected, actual output bytes, elapsed time including retries, attempts, outcome, source/output dimensions and audio selection. Show whole-library sampled peak working set and CPU during job, separately from recorder. No claim of isolated encoder RAM. Direct copy needs no invented speed figure. |

### Storage and settings preview

- In Recording settings, update a lightweight estimate directly from draft settings. Video MB = Mbps × replay seconds / 8. GB/h = Mbps × 0.45. At 30 Mbps and 120 s that gives 450 MB and 13.5 GB/h before audio. The encoder requests a peak rate of 1.5 times target. Describe this as possible variation, never a guaranteed bound.
- While writing, use a rolling 30-second byte rate after at least 10 seconds of valid samples. Show the actual interval. Before that use “Estimating…” or the clearly labeled target. A stalled writer must never yield infinite remaining time.
- Reuse the disk policy and drive snapshot behind Settings. For automatic recordings, compute both free bytes above the protected floor and remaining allowance under the effective cap, counting the in-progress file once. Divide the smaller nonnegative value by the rate for time until cleanup pressure. Refresh drive free space off-thread. Do not rescan the library each second.
- Manual recordings show drive headroom only. An automatic cap is not reserved space. If cleanup can reclaim older files, label the forecast “until cleanup”, never “recording stops”. Unknown space, stale snapshots or unavailable stars warrant an explanation.
- Example action under high buffer usage — “60 seconds instead of 120 would save about 225 MB at your target rate.” Open Recording with the control focused. Never silently change a setting or invalidate a hotkey.

## Engineering plan

1. Add pure sample, delta, forecast and state functions under clip. Represent missing values explicitly. Reject mismatched process identities, generation changes, zero intervals, reversed counters and long pauses. Start a new series after restart, format, destination or recording change.
2. Extend the Settings reader in library/state.blood (State.look_at_recorder) and reuse State.ask_disk. Keep chart history outside global Recorder equality to avoid unrelated repaints. Render a separate library/performance.blood view through library/view.blood. No OS calls in draw.
3. In win, resolve the recorder PID from its window and verify creation time. Open read-only process handles off the UI thread. Use GetProcessTimes and GetProcessMemoryInfo. Keep one outstanding sample, discard late results by request ID, release handles on exit. Avoid the worker queue that runs Discord exports.
4. For metrics absent from v0.1.28, append optional extension data in win/ipc.blood. Preserve all 15 existing numeric slots, text offsets and 4096-byte mapping. Reserve bytes 3584–4095 after the three text regions. Define magic, version, length, instance ID and independent capture/writer blocks. Verify unused space and alignment in tests. Older readers ignore the tail. Missing magic or unknown schema falls back to existing fields.
5. Each producer owns its block. Publish bounded snapshots with aligned atomic sequence counters and acquire/release ordering. Readers check even and unchanged sequence before/after, retry at most once and retain the last good result as stale. No waiting on the producer. If Blood cannot guarantee ordering, add a tested Win32 interlocked wrapper before enabling the extension.
6. recorder/video.blood counts sends, intentional repeats, valid output pictures and bytes locally. Publish on the existing periodic status tick. Preserve ring.try_with and queued packets. No new locks, per-frame allocations, file I/O, logging or Windows performance queries in capture. recorder/tape.blood publishes writer generation, phase, timestamp and cumulative bytes after successful writes.
7. For the last conversion, bracket library/worker.blood and library/files.blood export_discord, including cancellation and retry. Sample library memory independently every 250 ms only during a transcode. Include start/end samples, mark subinterval jobs as too short for a reliable peak. Store only the last sanitized result in library memory, even when Settings was closed. Never retain filenames, paths, titles or audio.
8. Optional Copy diagnostics shows the exact text first. Include version, active format, counters, missing fields and durations. Omit identifiers, paths, process IDs, tokens, clip names and raw errors. No network or persistent log. Offer a separate link to [P0 crash reporting](crash-reporting.md) under About. Copy diagnostics stays local. Share only allowlisted fields through the reporting flow, without starting a measurement or attaching chart history.

## Failure policy and verification

Failures outrank warnings. Give explicit recorder or writer errors first, then low disk space, then stale data. When a source is actively supplying new pictures but encoder output has stopped for three consecutive seconds, show “No encoded frames for 3 s” and a check-source action. Clear after two valid updates. This threshold is provisional. No generic health score and no warnings solely from CPU, RAM, a quiet desktop or a single late sample.

| Increment | User outcome | Release gate |
| --- | --- | --- |
| A · Snapshot | State, held replay, RAM, CPU, target estimates, disk policy, refresh | Works with unmodified v0.1.28 recorder. No new background polling when closed. |
| B · Recording | 60-second measurement, real encoding and writer rates, warnings | Old/new reader and recorder combinations, restart, ring contention, stale and torn samples, static desktop, recording rollover and failed writes tested. |
| C · Export and GPU | Last conversion report, optional engine counters and diagnostics | Verify copy, trim, retry, cancellation, short jobs and concurrent playback. Missing GPU counters never block use. |

Proposed acceptance targets, not benchmark results. Compare matched dashboard closed, snapshot and measuring runs at 1080p60 and 1440p60 on the same moving source. Use at least three paired runs, normal and under CPU load, including clip saves. Check tools/smooth.py, audio sync and save latency. Reject reproducible extra capture stalls. Aim for under 0.1 percentage point additional recorder CPU and under 5 MB additional recorder working set. Record variance before concluding. Compare timed readings with Windows counters using the same definitions. Verify zero dashboard timer wakeups after leaving, bounded history, no resource growth after 100 opens and accessible frozen views using library/drawn.blood. Interactive and load tests require a free PC.

## Out of scope

No FPS overlay, gameplay FPS claim, always-on telemetry, background benchmarking, automatic quality changes or driver tuning. The first release needs no recorder restart for inspection, no new settings fields and no cloud service.
