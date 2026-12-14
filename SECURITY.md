# Security and Sensitive Data

- Never commit API keys, access tokens, passwords, SSH private keys, cookies, or `.env` files.
- Do not place private video, biometric data, faces, license plates, precise user locations, or other sensitive recordings in public repositories.
- Treat real-person motion/video datasets as potentially sensitive even when used for research. Follow the provider's terms, attribution, consent and redistribution limits.
- Keep credentials in local environment variables or approved secret stores. Do not place them in prompts, screenshots, issue reports, or experiment logs.
- If a dataset or model has unclear permission, mark it `LEGAL_REVIEW_REQUIRED` and do not use it in a public release or commercial workflow until resolved.
