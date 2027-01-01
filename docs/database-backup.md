# Database backup & expiry plan (HIGH priority)
Render free PostgreSQL `sera-db` expires **31 Jan 2027** unless upgraded.
Production data (users/conversations/uploads) lives there via DATABASE_URL.
No prod DB operation is done without owner approval.

## Weekly backup (owner runs, credentials stay private)
```bash
pg_dump "$DATABASE_URL" -Fc -f sera-backup-$(date +%F).dump
```
Store the dump outside Render (Drive/local). Test restore into a scratch DB:
```bash
pg_restore -d "$SCRATCH_DATABASE_URL" sera-backup-YYYY-MM-DD.dump
```
## Before 31 Jan 2027 choose one
1. Upgrade Render Postgres to paid (keeps data, simplest), or
2. Create new free Postgres, pg_dump old -> pg_restore new, update
   DATABASE_URL in Render env, redeploy, verify /api/auth/me db=postgresql, or
3. Move to another free Postgres (Neon/Supabase) the same way.
## Migrations (Alembic, Phase 2.5)
- `alembic.ini` + `migrations/` (initial revision 4a654edf3760).
- Dev verified: upgrade head -> 8 tables, downgrade base -> clean,
  upgrade head again (rollback procedure works on SQLite dev DB).
- Production was created by SQLAlchemy create_all, so FIRST run on prod
  must be `alembic stamp head` (marks current schema, changes nothing),
  only after a pg_dump backup and owner approval. Never `upgrade` blindly
  on prod, never hand-edit prod tables.
- New schema change flow: edit models -> `alembic revision --autogenerate`
  -> review file -> test upgrade/downgrade on dev -> backup prod ->
  `DATABASE_URL=<prod> alembic upgrade head` -> verify /api/health.

## Phase 5.6 readiness check (1 Jan 2027)
- Alembic initial revision + dev upgrade/downgrade verified (Phase 2.5).
- render.yaml declares sera-db (free) + DATABASE_URL fromDatabase.
- NOT yet done (owner action, before 31 Jan 2027): first pg_dump backup,
  restore test into scratch DB, then choose upgrade vs new free Postgres
  (Neon/Supabase/Render) and migrate. No automated backup exists on the
  free plan — data loss risk if expiry passes without action.
- Reminder cadence: backup weekly from now; decide provider by 20 Jan 2027.

## Phase 7 (v4.5): in-app backup endpoint
- `GET /api/account/backup` (logged-in only) downloads `sera-backup.json`:
  profile, conversations+messages, uploads (extracted text), projects,
  saved items, memories, notifications. Owner-only, no-store, no passwords.
- This is a USER-data backup, not a full DB dump. Owner still must do the
  pg_dump + restore test above before 31 Jan 2027 expiry and decide the
  next Postgres provider by ~20 Jan 2027.
- Recommended cadence: download backup weekly; pg_dump before any migration.
