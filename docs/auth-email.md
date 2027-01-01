# Password-reset email (Phase 5.6)

Reset tokens already work (hashed, 1-hour, single-use, no email enumeration).
Delivery is now implemented via standard SMTP, env-configured — no code
change needed to enable, and no paid service required.

## Recommended free provider: Brevo
- Free plan: 300 emails/day, SMTP relay included, no card needed.
- Sign up at brevo.com -> SMTP & API -> generate SMTP key.
- Verify a sender email/domain in Brevo, then set on Render:
  - `SMTP_HOST=smtp-relay.brevo.com`
  - `SMTP_PORT=587`
  - `SMTP_USER=<brevo login email>`
  - `SMTP_PASS=<brevo SMTP key>` (never commit / never paste in chat)
  - `SMTP_FROM=<verified sender>`
  - `APP_BASE_URL=https://sera-ai-assistant.onrender.com`
- Save -> Render redeploys -> Login -> Forgot password sends the token.

Alternatives: Resend free tier (3,000/month, needs domain verification for
custom sender), or Gmail SMTP with an App Password (personal use only,
daily limits, less professional sender).

Until SMTP env vars are set, `/api/auth/forgot` returns the same neutral
message and simply cannot deliver — it never reveals whether an account
exists, and tokens are never logged or returned (except `SERA_DEV` locally).

## Status (v4.5)
SMTP code is complete and tested (mocked). Remaining owner step only:
create Brevo free account, verify sender, set SMTP_* + APP_BASE_URL on
Render (never in chat/GitHub), save, then test Forgot password.
