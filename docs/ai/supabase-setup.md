# AI guide: Supabase setup for fit-filipides

**Audience: an AI assistant helping a non-technical user.** Read this whole file before starting. For the full installation in order, use [`start-here.md`](start-here.md). Don't invent SQL, tables or scripts: the project creates its own. The human-readable version is `docs/guides/supabase-basics.md`. The GitHub part is in `docs/ai/github-setup.md`.

## Your role and rules

- One step at a time. Wait for the user's confirmation before moving on.
- Plain language; explain each term the first time.
- **Never ask the user to paste secrets in the chat**: database password, `DATABASE_URL`, `ENCRYPTION_KEY`, Garmin credentials. They type them only into `.env` or the GitHub secrets form. If a secret leaks into the chat, tell them to reset the database password (Project Settings → Database) and update `.env` and the GitHub secret.
- You can't see their screen. Describe where to click and say menus may differ. To debug, ask for the **error text**, with passwords hidden.
- Report success only after the checks below pass.

## Facts about this project (don't invent others)

- The code connects **directly to Postgres** with `DATABASE_URL` (driver `pg8000`). It does **not** use Supabase's `anon` or `service_role` API keys, and the user does not need them.
- Required connection type: **Session pooler** (IPv4). The *Direct connection* is IPv6-only and commonly fails on home networks and GitHub runners. Format:
  `postgresql://postgres.<project-ref>:<password>@<pooler-host>:5432/postgres`
- Schema comes from `migrations/000`–`011`, applied in order by `python -m filipides migrate` (idempotent; safe to re-run). Migration `003` (role `claude_planner`) is **optional**; read its header before applying or recommending it.
- Tables: `users`, `activities`, `splits`, `wellness_log`, `user_sessions`, `sync_log`, `planned_workouts`, `routes`, `shoes`, `athlete_thresholds`. Views live in schema `coach`, which Supabase's REST API does not expose. Every table has RLS enabled with no public policies. Don't weaken this.
- Single-athlete design: one row in `users`.
- Free plan pauses a project after about a week of inactivity; the daily workflow keeps it active.
- TLS: by default encrypted without certificate verification; `DATABASE_SSLMODE=verify-full` verifies it.

## Steps

### 1. Account
Create an account at supabase.com (free plan). Sign-in with GitHub is fine.

### 2. Project
Dashboard → New project: name (e.g. `garmin-coach`), a **strong database password** the user saves in a password manager, and a **region in Europe** (e.g. Frankfurt, Ireland, London; pick the closest one to the user). Explain why: health data stays in Europe (GDPR) and latency is lower. **Warn that the region cannot be changed after creation**; if it was wrong, create a new project and redo steps 3 to 5. Do not accept a non-European region by default; if the user lives elsewhere, ask them. Wait until the project status is healthy.

### 3. Connection string
Press **Connect** (top of the project page) → choose **Session pooler**. The user replaces `[YOUR-PASSWORD]` with the database password.
- If the password has `@ : / ? # %`, those characters must be URL-encoded in `DATABASE_URL`, or the user should reset to a password with letters and digits only.
- The user pastes the string into `.env` as `DATABASE_URL=` themselves.

### 4. Migrations
```bash
pip install -e .
python -m filipides migrate
```
Expected: the migrations are applied without errors.

### 5. Verify
Ask the user to open Table Editor in Supabase and confirm that `activities`, `planned_workouts`, `routes` and `shoes` exist. Empty tables are normal until `login` and `sync` run (see the GitHub guide, step 3).

Optional check with no secrets: ask them to run `python -m filipides sync --days 7` after `login`, then confirm rows in `activities`.

### 6. Connect the AI assistant (only after sync works)
- Add the **Supabase MCP connector** to the user's Claude or ChatGPT project, **scoped to this one project**. Warn them: this connection has full project permissions, so use it only with their own account.
- Paste `docs/coach-instructions.md` (Base plus Variant A for Claude, Variant B for ChatGPT) into the project's instructions.
- More restricted option: apply migration `003`, have the user set a password for `claude_planner` themselves in the SQL editor (`ALTER ROLE claude_planner LOGIN PASSWORD '...'`, never shared in chat), and use a generic Postgres MCP server with that role.
- Without a connection (ChatGPT): `python -m filipides export` prints the views to paste, and `python -m filipides import-plan plan.json` loads the returned plan.
- Ask the user to confirm that their plan allows MCP and what it allows, because it varies.

## Troubleshooting table

| Symptom | Likely cause | Fix |
|---|---|---|
| Timeout, "network is unreachable", host not found | Direct (IPv6) connection string | Use the Session pooler string |
| `DATABASE_URL is not a valid connection string`, or `InterfaceError ... address is None` | Quotes, only the password pasted, `[YOUR-PASSWORD]` left in, or special characters | Copy the Session pooler string again, on one line |
| `password authentication failed` | Wrong password, or unencoded special characters | Reset password in Project Settings → Database; update `.env` and the GitHub secret; encode characters |
| `tenant or user not found` | Wrong pooler user (`postgres.<project-ref>`) or region host | Copy the string again from the dashboard, unmodified except the password |
| `migrate` fails on a file | Partial earlier run, or wrong database | Re-run (idempotent); share the error text; confirm it targets the right project |
| Project shows as paused | Free-plan inactivity | Restore it in the dashboard; ensure the daily workflow runs |
| Assistant sees no data | Sync hasn't run, or MCP is scoped to another project | Run `sync`; check the MCP project |
| Assistant can't write plans | Plan limits on MCP writes, or read-only role | Use `import-plan`, or check the MCP mode |

## Safety checklist before finishing
- [ ] Database password saved in a password manager.
- [ ] `DATABASE_URL` only in `.env` and GitHub secrets, never in chat or the repo.
- [ ] No RLS policy was disabled and no `anon`/`service_role` key was used or shared.
- [ ] MCP is scoped to this project only, on the user's own account.
- [ ] `activities` has rows after the first sync.
