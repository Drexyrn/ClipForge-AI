# Integration plan

## Phase 1 — Repository foundation

- Establish this orchestration repository.
- Keep each upstream project independent.
- Document setup and environment requirements.

## Phase 2 — Download adapter (yt-dlp)

- Accept a supported video URL.
- Download to the ignored `downloads/` directory.
- Capture metadata and report download errors clearly.

## Phase 3 — Clip generation (ClipsAI)

- Verify the source media is suitable for ClipsAI's audio-centric workflow.
- Transcribe and identify candidate moments.
- Generate vertical 9:16 reframes.
- Record candidate timestamps and output paths.

ClipsAI may require additional system dependencies and model credentials for speaker-aware reframing. These will be documented before installation.

## Phase 4 — Review gate

- Present candidate clips for human review.
- Do not send rejected or unreviewed clips to publishing.

## Phase 5 — Postiz adapter

- Configure Postiz only after the user chooses hosted or self-hosted deployment.
- Connect social channels only with the user's explicit authorization.
- Create scheduled posts only after the user approves the clips, captions, channels, and schedule.

## Decisions still required

- Whether to use Postiz Cloud or self-host Postiz.
- Which social channels to connect.
- Whether the first version should process one URL at a time or a batch.
