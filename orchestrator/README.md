# Orchestrator

This directory will contain the application that coordinates the three tools.

## Planned responsibilities

1. Accept and validate a source video URL.
2. Invoke yt-dlp to download the source.
3. Pass the downloaded file to ClipsAI for moment detection and vertical reframing.
4. Store candidate clips for review.
5. After explicit approval, hand approved clips to Postiz for scheduling.

## Current state

Documentation only. No dependencies have been installed and no external services have been connected.

## Planned configuration

Configuration will be read from environment variables. Do not hard-code tokens or commit secrets.
