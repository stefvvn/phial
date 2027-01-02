# Phial product roadmap
Planning draft · v0.1.28 baseline · 30 December 2026

## Delivery sequence

**P0 · [Crash reporting and diagnostics](crash-reporting.md)** ships alongside recording reliability and the dashboard snapshot in phase 1. Require local crash capture, recovery status, consent controls, reviewed delivery and privacy tests before public rollout. Automatic submission is opt-in.

1. Establish the reliability baseline and ship the read-only [performance dashboard](dashboard.md) snapshot. Separate [encoder, adapter, codec and container](formats.md) preferences. Make Hybrid MP4 the default for new recordings and clips, including upgrades without a saved format. Preserve explicit selections and classic MP4 recovery. Build per-game inheritance on those fields.
2. Deliver explicit GPU selection and direct MKV with library parity. Develop audio isolation separately. Give recordings stable identities and group them into sessions.
3. Ship ranked post-game playback using existing events. Reuse that playback plan for editing, montages and evening recaps. Expand supported games one verified integration at a time.
4. Add safer sharing, optional retention rules and migration. Complete the public launch gates before broad promotion. CPU encoding and AV1 can proceed independently when validated.

Each section below is independently releasable unless a dependency is stated. Preserve old settings and MP4s. Local playback, clipping and search require no account. New analysis and sharing features are opt-in. Keep existing hotkeys and Stream Deck message numbers. All thresholds below are proposed starting points.

## 1 · Recording confidence

**Player outcome** — Know what will be captured before playing. Settings shows active source, selected encoder, audio routes, replay readiness and hotkey conflicts. A user-initiated test records a short sample into isolated temporary storage, shows playback and lets the user keep or discard it. Never interrupt an active recording to run a test.

**Build** — Model source, encoder, replay, writer and recovery failures separately. Preserve the last good recording on restart. A disappeared game suspends automatic capture until a verified game returns. Expose a dated last failure with a relevant action and sanitized local diagnostics from the dashboard.

**Gate** — Exercise alt-tab, display changes, game crashes, device loss, long sessions, disk-full, interrupted finalization, simultaneous saves and audio at 30% system volume. Verify instant confirmation, no Phial sounds in clips, no desktop frames in automatic sessions, and correct playback from the first frame. Use matched game runs with recorder off/on and measure frame times separately from encoder FPS. Never infer game performance from GPU percentages.

## 2 · Per-game profiles

**Player outcome** — Settings → Auto & Games → Add game. Choose a detected game or executable, then override only what differs. Each field says Inherited or Custom. Reset one field or the entire profile. Show the effective configuration before saving. Example — League records matches, WoW records encounters, a sandbox game keeps a manual replay only.

**Build** — Introduce a versioned sparse override list keyed by integration ID or normalized executable identity. Resolve defaults → global preferences → explicit overrides. Missing means inherit, false means off. Include recording behavior, replay length, quality, encoder, format, event filters, pre/post-roll, limits, microphone and audio routing. Keep output folder, account credentials and disk ceiling global. Refused programs take precedence. Resolve once per stable game transition outside the video loop. Never merge games solely because their display names match.

**Transitions** — Pin active session settings until close. Defer incompatible edits, mark replay refill and never include the previous game's footage. A hotkey longer than available history saves the available duration and reports it. Unsupported match detection offers session capture with explicit consent. Disable automatic saves for excluded games even when a reaction fires.

**Gate** — Old settings resolve identically. Test launcher handoff, rapid switches, duplicate names, explicit off, profile deletion, unplugged GPU and changed global defaults. Alt-tab must not repeatedly reset the replay.

## 3 · Audio mixer and privacy

**Player outcome** — Settings → Audio offers System, Game only and Selected apps. Select game, voice chat, microphone and allowed applications independently. Show a test meter, per-source gain and a short playback check. Keep a mixed default track for common players. Optional separate stems allow changing levels or muting friends during export.

**Build** — Prototype Windows process-specific capture on supported systems. Resolve child processes and prevent overlapping captures. Treat voice detection and audio included in the file as separate permissions. Keep the existing system-volume compensation only where appropriate for that capture path. Align timestamps, fill gaps in place and handle a device change without moving later sound. Add push-to-talk with an explicit key, optional short release tail and local noise suppression after routing works.

**Failure rule** — Missing or ambiguous game audio yields silence for that route and a visible warning. Never fall back to desktop sound. A privacy exclusion wins over an inclusion. Offer “Exclude voice chat from share” only where a clean replacement mix can actually be built. Never label a mixed track as isolated.

**Gate** — Test game, browser, music, Discord and microphone with distinct test signals, route changes, headset reconnect, mute, default-device change, delayed mic activation, 30% volume, separate-track exports and no echo. Verify excluded sound is absent from every exported track, including the default mix.

## 4 · Sessions, search and import

**Player outcome** — Keep the current grid. Add Sessions grouped by game and match with a hero thumbnail, duration, result when known and highlight count. Expand to clips, recordings and screenshots. Search combines date, game, champion, map, encounter, result, event, star and tag. Collections reference originals. Multi-select supports tagging, export and compression with progress and cancellation.

**Build** — Use embedded recording IDs for new media, local IDs for older files and explicit relationships for derived clips. Prefer authoritative match boundaries. Otherwise propose grouping adjacent activity in the same game within 15 minutes and allow split/merge. Keep a rebuildable local index for visible metadata and a separate durable store for user tags, edits and collections. Resolve moves conservatively. Load visible thumbnails only and reserve space before drawing.

**Migration** — Pick an existing Medal, Outplayed or ordinary video folder. Preview supported, duplicate and unreadable items. Default to reference in place. Optional copy checks available space, verifies the copy and never modifies the source. Compare size then file contents or a digest before calling duplicates identical. Do not invent events for imports. External files are ineligible for automatic cleanup.

**Gate** — Test 10,000 entries, offline drives, copied folders, collisions, renamed media, canceled imports and missing sources. No deletion from the origin during import. Preserve filtered navigation and full screen behavior.

## 5 · Ranked highlights and reactions

**Player outcome** — After a match, show result if known, top moments with reasons, total viewing time, Watch highlights, Edit selection and Full match. Respect the current preference about opening after a game. No interruption while another game is active.

**Build** — Extract pure event scoring shared with clip/auto.blood. Read existing embedded marks even when no auto clip was created. First pass uses confirmed events, bookmarks, streaks, objectives and existing laughter/excitement detections. No screen reading. Score complete event groups once. Proposed ordering is pinned moments first, decisive objectives or multikills next, then single events. A reaction within five seconds raises priority. Deduplicate repeated feed reports and avoid scoring both a streak and all its constituent kills.

**Selection** — Start with 10 seconds before and 5 seconds after. Clamp to available media and combine overlaps or gaps under two seconds. Split long chains at quiet gaps. Choose a diverse set targeting 90 seconds, then play chronologically. Pinned moments may exceed the budget. Prefer the full recording when a saved clip duplicates its interval. Jump between ranges using the existing player. Do not create files until Save or Export. Without marks, offer manual selection or saved clips.

**Reaction tuning** — Provide “Good pick” and “False reaction” feedback stored locally as event type and confidence, without raw audio. Compare precision and missed reactions on consented labeled examples including speech, breathing, music, laughter and excited teams. Keep mic and voice-chat baselines separate. Defer speaker-count claims until independently validated.

**Gate** — Deterministic fixtures for overlapping events, reaction-only games, late results, simultaneous objectives, very short media and missing files. Compare false positives per hour against the current detector before changing defaults. Feedback never deletes media.

## 6 · Editor, montages and evening recaps

**Player outcome** — Select multiple moments, reorder, trim, split, remove, undo and preview. “Tonight” proposes a chronological reel across sessions with adjustable dates and length. Show games, playtime and available moments. Never count overlapping clips twice. No overnight render.

**Build** — One versioned edit list holds source ID, in/out timestamps, order, gain by track and optional transforms. Highlight playback, match compilations and recaps share this model. Save edits atomically outside source files. First release supports cuts and order. Second adds vertical 9:16 crop with adjustable focus, fit/pad, text, zoom, slow sections, fades and audio mixing. Preview and export use identical coordinates and timing. Undo affects the project only.

**Export** — Offer Original, Discord target and Vertical MP4. Estimate bytes before starting. Copy compatible keyframe-aligned ranges when safe. Explain rounding or offer an exact render. Normalize mixed resolution, FPS, codec and track layouts through a common render path. Protect capture by limiting concurrent jobs to one, pausing optional work on contention and cleaning only owned partials. Missing media prompts relink or explicit removal. Never silently skip a segment.

**Gate** — Test mixed Hybrid MP4, classic MP4 and MKV inputs, portrait and ultrawide crops, off-keyframe cuts, variable frame timing, missing voice tracks, canceled jobs, low space and playback sync at every join. Original checksums must remain unchanged.

## 7 · More games

**Player outcome** — A compatibility list explains available capture, match boundaries, events and required setup separately. Show the last received event and any integration outage. A match-only preference must never silently broaden capture.

**Build** — Normalize each permitted integration into capability flags, health, session phase, stable event ID, source timestamp and optional summary. Reuse current CS, League and WoW adapters as initial fixtures. Handle delayed, duplicated and missing events. Keep credentials and player IDs out of logs. Preserve the game's clock mapping to video and existing lead-in and tail behavior.

**Priorities** — Dota 2 and Rocket League are there. Overwatch tells nothing of itself, so its [finished recordings are looked through](overwatch.md), off at first; [other games that tell nothing](../looking-through.md#another-game) can follow the same way. Assess Valorant and Fortnite next, then Apex, PUBG, Siege, Marvel Rivals and Path of Exile 2. These are candidates pending supported data access. Record source terms, events actually available, timing accuracy and maintenance burden before committing to any integration. Unsupported games retain manual replay and permitted reaction support.

**Gate** — Require replayable fixtures and a real session for every advertised event category. Verify feed loss, recovery, launcher exit and no invented outcomes.

## 8 · Sharing and redaction

**Player outcome** — Share opens a preview with range, audio tracks, optional rectangular masks, destination, visibility and estimated size. Keep Copy for Discord first. Offer YouTube Unlisted by default on each open. Add optional Drive, OneDrive or user-hosted destinations individually. Copy a link only after successful upload and confirmed permissions.

**Build** — Separate render, provider authorization, transfer and link creation. Simplify YouTube sign-in once application registration is ready. Store credentials using existing encrypted Windows storage. Use minimal permissions, resumable transfers where available and explicit cancel/retry. Never publish automatically. Explain provider limits and expiry. Offer restricted links by default and require confirmation for broader access.

**Privacy** — Apply masks after crop and scaling using the same preview geometry. Render every affected frame. Remove excluded tracks and private metadata from the share copy. Do not send source media as a fallback when redaction fails. If chat is baked into mixed audio, offer full mute or cancel. Show whether cancellation left a remote item and provide a deletion action with confirmation.

**Gate** — Verify masked frames across edits, missing authentication, quota errors, expired permissions, network interruption and clipboard failure. A failed link operation must not automatically upload duplicates.

## 9 · Storage intelligence

**Player outcome** — Show bytes by game, protected media, reclaimable auto sessions and estimated growth. Preview exactly which files a rule affects. Optional rules offer compression while idle or preserving highlights before eligible sessions expire. Disabled by default.

**Build** — Reuse recorder/tidy.blood eligibility. Never expand automatic deletion to imports, user-started recordings, manual clips, renamed or starred files, unknown sessions or unreadable star state. Protect sources referenced by edits. Recheck eligibility immediately before cleanup. A user-driven deletion requires confirmation and the Recycle Bin.

**Example policy** — Keep originals for seven days, then offer extraction of pinned and ranked moments. Build outputs to unique temporary files, validate playback, duration, required tracks and metadata, then commit them. Skip and protect the original on failure, absent highlights or insufficient staging space. A completed extraction alone grants no new authority to delete. Show how deferring cleanup affects disk headroom. Stop safely at the protected floor.

**Gate** — Dry-run and actual results agree for unchanged inputs. Exercise stars added mid-job, rename races, interrupted conversions, duplicate stems across containers, unavailable drives and low disk. Never remove the sole verified copy during compression.

## 10 · Onboarding and public launch

First run offers a short path through capture source, recommended quality, location, privacy and a working hotkey. Detect supported hardware locally, explain the recommendation and show predicted replay and storage costs. Retain existing users' settings. Offer optional test playback and import. Verify all flows without microphone access, network or a supported game.

Before public distribution, sign and verify installers and updates, test upgrade and rollback on clean machines, publish privacy and compatibility pages, finish provider registrations, document known issues and offer sanitized diagnostics. The site should demonstrate a real capture-to-share flow and publish reproducible measurements with hardware, settings, version and limitations. Avoid unverified competitor claims.

## Cross-feature release criteria

Every slice needs pure logic tests, relevant UI tests, legacy settings and file fixtures, and a focused end-to-end check. Measure sustained capture when adding any background work. Use controlled dev folders and never modify the released library during testing. No passive benchmark service, mandatory account, social feed or overlay is required.
