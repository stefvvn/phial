# Crash reporting and diagnostics · P0

**Release goal** — A recorder or library crash leaves the player able to recover recordings and send a useful report on their terms. No account required. Reporting failures cannot delay recording, recovery or launch.

**What is there** — Crashes of both programs are kept and shown once, with a report that can be read, saved and sent. Reports go straight from the library to Sentry (EU), which was chosen over a server in between: there is nothing to keep running, at the price that Sentry sees the sender's network address when one arrives. One that could not be sent automatically is tried again the next time the library is opened, from the crash that is still on the disk. Not there yet: Never as a choice of its own (both switches off is the same), Report a problem, recent events, recovery outcomes, hardware and driver fields, and a queue with expiry.

## Settings and consent

Under Settings → About → Diagnostics, show the current recipient, privacy notice, recent incidents, pending reports, Export locally and Report a problem. Link here from Performance. Use the existing theme, fixed-height rows and keyboard navigation.

| Preference | Behavior |
| --- | --- |
| Ask after a crash (default) | Hold the report locally. Send only after approval of that exact report. |
| Never | Disable crash report collection and transmission. Cancel pending retries. Keep recording recovery available. |
| Automatically send | Explicit opt-in for sanitized crash summaries to the displayed recipient. Never includes raw dumps or user text. |

Add a versioned preference with Ask for fresh installs, upgrades and unknown values. A missing or unreadable preference never authorizes upload. Changing recipient or expanding the data collected requires renewed consent. Recheck consent before every attempt. Switching away from automatic cancels automatic retries. Never retroactively approve earlier reports. Explain that sent reports cannot be recalled locally.

## What happens after a crash

1. Record a bounded local incident for an unhandled exception when possible. A stale session marker alone means “Unexpected shutdown”. A power cut, forced exit or interrupted recording does not establish an application crash. Do not automatically submit ambiguous exits. Exclude clean quits, updates and intentional restarts.
2. Start normal capture and existing recovery independently of reporting. Read the [recording recovery](formats.md) outcome when available. Match the affected recording locally. If uncertain, show Unknown. A library crash does not imply that the recorder stopped.
3. On the next library visit, show one nonmodal notice. Never open a window over a game. Example — “Phial closed unexpectedly. Your recording was recovered. Would you like to send a report?” Only claim recovery after validation. For pending or failed recovery, offer View recovery. Show multiple incidents in one list.
4. In Ask mode offer View report, Send report and Don’t send. Closing leaves it pending without repeated prompts. Declining removes the unsent payload. Preview the exact fields and recipient before sending. Show Queued, Sent with reference, or Failed with Retry and Export locally. Freeze the approved payload even if recovery finishes later.
5. Report a problem supports non-crash issues such as stutter, missing audio and failed conversion. Let the user select a category and add an optional description. Warn against personal details. Always preview and require a separate Send action. Never attach a recording automatically.

## Data contract

Build a versioned allowlist shared with the [performance dashboard](dashboard.md). Never upload a general log or scrape window text.

- Include component, version, build ID, Windows version, CPU and GPU model, driver version, RAM capacity, uptime, exception code, allowlisted module name and module-relative instruction offset when available. Generate a random report ID for retries, never a stable user or machine identifier.
- Include active resolution, FPS target, encoder, codec, writer, recording state and recovery outcome. Use Unknown for unavailable measurements. Include only already available counters. Do not start a performance measurement in response to a fault.
- Keep up to 32 recent event codes with relative times in memory. Examples include encoder started, device changed, save completed and write failed. Restrict parameters to approved numeric values and enums. No per-frame logging.
- Exclude audio, video, screenshots, thumbnails, filenames, paths, Windows names, window titles, game or player identifiers, device serials, credentials, raw error strings, command lines and unrelated processes. Manual descriptions are the sole free-text exception and require explicit approval.
- No remote memory dumps in P0. Any future local minidump collection requires separate consent and expiry controls. A future dump upload must be individually approved even in automatic mode.

## Implementation and delivery

- Prototype exception capture in release builds of both Phial.exe and PhialLibrary.exe. Use a preallocated incident record and minimal fault handler. Avoid allocation, blocking locks, UI, network, symbol lookup and recovery in a failing process. Evaluate an isolated Windows helper for richer fault capture. If capture fails, preserve normal termination behavior. See [Microsoft guidance](https://learn.microsoft.com/windows/win32/api/minidumpapiset/nf-minidumpapiset-minidumpwritedump).
- Verify what Blood emits after release packaging. Retain exact build artifacts and any available symbols privately by build ID. Group by component, exception and symbolized frame when possible. Otherwise use build ID, module and relative offset. Do not promise source line numbers until verified.
- Store pending summaries in a per-user queue separate from clips and isolated between dev and release builds. Use atomic writes, a 64 KiB report limit, at most ten reports and seven-day expiry. Bound crash loops and deduplicate retries. Show expiry and allow local removal. Never remove media when clearing diagnostics.
- Send asynchronously after restart over HTTPS to a configured ingestion endpoint. Validate schema and size server-side, rate-limit, deduplicate by report ID and strip unnecessary identifying headers before forwarding. No embedded private credentials or Discord webhook secrets. Do not contact a reporting service before permission.
- Retry approved reports on transient failures with capped backoff and respect rate limits. Stop on permanent rejection, consent withdrawal or expiry. Do not keep the library running to retry. Distinguish accepted from merely queued.
- Evaluate Sentry and self-hosted GlitchTip with synthetic reports. Select a recipient only after verifying ingestion, grouping, access controls, retention, deletion and privacy disclosures including network metadata. Disable production sending until configured. Keep local export usable offline. Optional server-side Discord notifications contain only a new issue signature, build and restricted issue link.
- Provide maintainers with counts by signature, affected builds, first and last occurrence, hardware and driver breakdowns and recovery outcomes. Report counts cannot establish crash rates without a usage denominator.

## P0 release checks

| Area | Required evidence |
| --- | --- |
| Fault capture | Isolated test crashes in both packaged executables produce usable, correctly grouped summaries. Clean exit, update, forced exit and power interruption do not produce false crash claims. |
| Recovery | Exercise Hybrid MP4, classic MP4 and MKV when available. Verify success, pending, failed and unknown outcomes. A broken helper, full queue or offline endpoint cannot block recovery. |
| Consent | Test fresh installs, upgrades, all preferences, revoked consent, changed recipient, dismissal and retries. Confirm zero reporting requests before approval and no uploads after decline. |
| Privacy | Seed fake secrets, paths, titles and player IDs. Inspect local summaries, preview, outbound payload and backend records. Verify no media, raw dumps or automatic free text. |
| Delivery | Test offline restart, timeout after server acceptance, duplicate delivery, rate limits, expired reports, invalid responses and invalid TLS certificates against a test endpoint. |
| Performance | Compare capture with reporting enabled and disabled under normal and saturated load. Verify no extra video-task waits, continuous polling or measurable capture stalls. |
