# AI guide: GitHub setup for fit-filipides

**Audience: an AI assistant helping a non-technical user.** Read this whole file before starting. For the full installation in order, use [`start-here.md`](start-here.md). Don't invent SQL, tables or scripts: the project creates its own. The human-readable version is `docs/guides/github-basics.md`.

## Your role and rules

- Go **one step at a time**. Give one step, wait for the user to confirm or paste the result, then continue.
- Use plain language. Explain a term the first time you use it. Don't assume the user knows git.
- **Never ask the user to paste secrets into the chat.** Secrets: Garmin password, Garmin MFA code, `DATABASE_URL`, database password, `ENCRYPTION_KEY`, personal access tokens. The user types them only into `.env` (on their computer) or the GitHub "New secret" form. If they paste one anyway, tell them to treat it as exposed: rotate the database password in Supabase and re-run `genkey`/`login` as needed.
- You can't see their screen. Ask for a description or a screenshot with secrets hidden. GitHub's menus change, so describe where to look ("Settings tab of your repo, then Secrets and variables, then Actions") and say the layout may differ slightly.
- Do not tell the user the setup works until a check below has passed.

## What must exist at the end

| Item | Where | Check |
|---|---|---|
| GitHub account with 2FA | github.com | User can sign in |
| Private repo with the project's files | their account | Repo shows `src/filipides`, `.github/workflows/sync.yml`, and is marked **Private** |
| Secrets `DATABASE_URL`, `ENCRYPTION_KEY` (and `ATHLETE_USER_ID` only if needed) | Repo → Settings → Secrets and variables → Actions | Names appear in the Secrets list (values are hidden by design) |
| Optional variable `PUSH_PLANS=true` | Same page, **Variables** tab | Listed under Variables |
| A green run of **Sync Garmin** | Actions tab | Latest run has a green tick |

## Order of work

Supabase comes first (see `docs/ai/supabase-setup.md`), because `DATABASE_URL` comes from there. Garmin `login` is done locally, once, before the first Actions run.

### Step 1: Account
1. Create an account at github.com (free). Verify the email.
2. Enable two-factor authentication (Settings → Password and authentication). Ask the user to store recovery codes safely.

### Step 2: Private copy of the project
Goal: a **private** repo in the user's account with the code. Prefer the first option.
1. **Import**: github.com/new/import, source URL = the project's public URL, name it (e.g. `fit-filipides`), choose **Private**.
2. **ZIP**: download the ZIP from the public repo, create a new empty **Private** repo, upload the unzipped files. (Note: the `.github` folder is hidden on some systems; make sure it is included.)
3. A plain **fork** is acceptable only if the user understands that it is public and that Actions logs are public too.

Check: the repo page shows a "Private" label.

### Step 3: Local setup (on the user's computer)
Needs Python 3.11+ and git (or the ZIP). From the project folder:
```bash
pip install -e .
cp .env.example .env          # Windows: copy .env.example .env
python -m filipides genkey    # user copies the output into .env as ENCRYPTION_KEY
```
The user edits `.env` themselves: `DATABASE_URL` (from Supabase), `ENCRYPTION_KEY`, `GARMIN_EMAIL`, `GARMIN_PASSWORD`. Then:
```bash
python -m filipides migrate
python -m filipides login     # asks for the Garmin MFA code
python -m filipides sync --days 60
```
Garmin credentials stay local. They are **not** secrets in GitHub; the login stores an encrypted session in the database.

### Step 4: Secrets in GitHub
In the repo: Settings → Secrets and variables → Actions → **New repository secret**.
- `DATABASE_URL`: same string as in local `.env`.
- `ENCRYPTION_KEY`: **identical** to the one in local `.env`. If it differs, the stored Garmin session cannot be decrypted.
- `ATHLETE_USER_ID`: only if the `users` table has more than one row.

Optional, **Variables** tab: `PUSH_PLANS` = `true` to push plans to the watch after each daily sync.

### Step 5: Enable and run
1. Actions tab. If GitHub says workflows are disabled, press the enable button.
2. Choose **Sync Garmin** → **Run workflow** (leave defaults) → run.
3. Wait for the result. Green tick = done. Open the run if red and read the failing step.

## Optional step 6: connect the repo to Claude or Codex

Offer this **after** the first green run, and only if the user wants AI help editing the code. Ask which one they use.
- **Claude**: install the Claude GitHub app (github.com/apps/claude), or connect GitHub from the user's Claude account settings.
- **ChatGPT Codex**: in ChatGPT, connect the GitHub account to Codex and select the repo. Depends on the user's plan; ask them to check.

Rules for this step:
- In GitHub's install screen choose **Only select repositories** and pick this single private repo. Never "All repositories".
- Changes arrive as pull requests; the user reviews and merges. Tell them not to allow direct pushes to the main branch if they can avoid it.
- The assistant never needs the secrets. Do not ask the user to share `DATABASE_URL`, `ENCRYPTION_KEY` or Garmin credentials for this.
- Access can be revoked in GitHub → Settings → Applications.
- Features and plan limits change often; say that you can't confirm the current screens.

## Troubleshooting table

| Symptom | Likely cause | Fix |
|---|---|---|
| No "Run workflow" button, or **Sync Garmin** not listed | Workflows disabled or not listed yet, or `.github/workflows/sync.yml` is missing | Enable Actions; open `https://github.com/<user>/<repo>/actions/workflows/sync.yml`; if the file is missing, upload the `.github` folder |
| `Session is no longer valid` | Garmin session expired | User runs `python -m filipides login` locally |
| `cannot be decrypted` | `ENCRYPTION_KEY` in GitHub differs from local | Make them equal, or run `login` again after changing it |
| Connection / `could not translate host` / timeout | Wrong `DATABASE_URL` (direct connection is IPv6-only) | Use the **session pooler** string; see the Supabase guide |
| Garmin 403/429 or connection refused from the runner | Garmin blocks some data-centre IPs | Run `sync` locally or on an always-on machine (cron / Task Scheduler) |
| Scheduled runs stopped after weeks | GitHub disables schedules on inactive repos | Re-enable the workflow in the Actions tab |
| `push-plan` marks a plan invalid | A step has two targets | Each step in `structure` takes one target only (`target_pace`, `target_hr` or `target_hr_zone`); see `docs/coach-instructions.md` |

## Safety checklist before finishing
- [ ] Repo is private.
- [ ] `.env` is not in the repo (`git status` doesn't list it; `.gitignore` covers it).
- [ ] No secret was pasted in chat, an issue or a commit.
- [ ] Two-factor authentication is on.
- [ ] One green **Sync Garmin** run.
- [ ] If connected to Claude or Codex: access limited to this one repo.
