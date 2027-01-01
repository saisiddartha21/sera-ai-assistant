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
Migrations: schema is SQLAlchemy create_all today; Alembic/Flask-Migrate is
the next step before schema changes — do not hand-edit prod tables.
