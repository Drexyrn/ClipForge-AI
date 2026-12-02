# ClipForge AI

A modular video-clipping workflow that brings together:

1. **yt-dlp** — download source videos from supported URLs.
2. **ClipsAI** — identify candidate moments and create vertical 9:16 clips.
3. **Postiz** — prepare and schedule approved clips to connected social accounts.

## Project status

This repository currently contains the orchestration plan and starter structure. The upstream projects are intentionally kept separate; their source code has not yet been copied into this repository.

## Planned workflow

```text
Video URL
   |
   v
yt-dlp download
   |
   v
ClipsAI moment detection + vertical reframing
   |
   v
Review / approval
   |
   v
Postiz scheduling
   |
   v
Connected social channels
```

## Important safety defaults

- No social account is connected by this repository.
- No clip is published automatically without an explicit approval step.
- Credentials and API tokens must be supplied through environment variables or a secrets manager. Never commit them.
- Downloads and generated clips are local working files and should not be committed.

## Planned layout

- `orchestrator/` — workflow coordination and configuration.
- `downloads/` — downloaded source media (git-ignored).
- `clips/` — generated vertical clips (git-ignored).
- `docs/` — setup and integration notes.

## Upstream projects

- yt-dlp: https://github.com/yt-dlp/yt-dlp
- ClipsAI: https://github.com/ClipsAI/clipsai
- Postiz: https://github.com/gitroomhq/postiz-app

See [docs/INTEGRATION_PLAN.md](docs/INTEGRATION_PLAN.md) for the integration sequence.
