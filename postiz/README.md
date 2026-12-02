# Postiz in GitHub Codespaces (test deployment)

This Compose stack runs Postiz with PostgreSQL, Redis, and Temporal for testing inside the ClipForge-AI Codespace.

## Important limitations

- This is a temporary development/test deployment, not reliable always-on hosting.
- Codespaces can stop when idle or when its usage limit is reached. Scheduled publishing may not execute while the Codespace is stopped.
- Codespaces port forwarding must be set to **Public** if you need Postiz OAuth callbacks or external services to reach it. Only do this for a test instance; anyone with the URL may be able to reach the app.
- Use a strong unique JWT secret and database password. Never commit the real `.env`.
- Do not connect social accounts or enable automatic publishing until the instance is secured and the workflow has been tested.

## Setup

1. In the repository root, create `postiz/.env` by copying `postiz/.env.example`.
2. Set `POSTIZ_PUBLIC_URL` to the HTTPS URL GitHub Codespaces assigns to forwarded port `4007`. The URL format is typically `https://<codespace-name>-4007.app.github.dev`.
3. Replace both secret placeholders with long random values.
4. In the Codespaces terminal, run:

   ```bash
   docker compose --env-file postiz/.env -f postiz/docker-compose.yml up -d
   ```

5. In the **Ports** tab, find port `4007`, set its visibility to **Public** only if external OAuth callbacks are needed, then open the forwarded URL.
6. Check startup logs:

   ```bash
   docker compose --env-file postiz/.env -f postiz/docker-compose.yml logs -f postiz
   ```

7. When finished testing, stop the stack:

   ```bash
   docker compose --env-file postiz/.env -f postiz/docker-compose.yml down
   ```

The named Docker volumes retain the database and uploaded media while the Codespace storage remains available. Do not use `down -v` unless you intentionally want to delete that data.

## Next

First verify that Postiz opens and its background services become healthy. Social integrations require separate developer-app credentials for each platform; those should be configured only after the test instance is working.
