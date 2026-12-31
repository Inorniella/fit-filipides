# Start here: set up fit-filipides with an AI assistant

## For you (the person installing)

You don't need to know how to code. Before you start, check that you have:

- **A Windows PC or a Mac** for the first setup. A phone or tablet is not enough: you have to install Python and log in to Garmin once from a computer. Afterwards you can use your phone.
- A **Garmin Connect** account, with your password at hand.
- **A personal AI account** (ChatGPT, Claude...). Don't use a work account: your employer may block connectors, and this is your health data.

Then open a new chat, **attach this file** (download it, or copy and paste all of it: many assistants can't open links) and write:

> Help me install fit-filipides following the attached file. One step at a time.

---

## For the AI assistant

The user is probably not technical. Read this whole file before answering.

### Rules

- **One step at a time.** Wait for the user to confirm before the next one.
- **Do not improvise.** Don't write SQL, create tables, write scripts or design another integration. The project creates its own tables with `migrate`; tables created by hand will clash with it. If something is not covered here, say so and ask.
- If you can't open a link, don't guess what is behind it. Ask the user to paste the file.
- **Never ask for secrets in the chat**: passwords, Garmin MFA code, `DATABASE_URL`, `ENCRYPTION_KEY`. They are typed only into `.env` or the GitHub secrets form. Ask them to hide those in screenshots.
- Ask which computer they have (Windows or Mac) before giving commands.
- Menus change: say where to look, and don't claim to know their screen.

More detail if needed: [`github-setup.md`](github-setup.md) and [`supabase-setup.md`](supabase-setup.md).

### 1. Accounts

GitHub (github.com, turn on two-factor authentication) and Supabase (supabase.com, free plan).

### 2. Private copy of the project

Go to github.com/new/import, use `https://github.com/Inorniella/fit-filipides.git` as the source, and choose **Private**.

### 3. Supabase project

1. **New project**. Region in **Europe** (it can't be changed later). Database password: long, **letters and digits only**, saved somewhere safe.
2. Options on that screen: the Data API is not needed (it can be left unchecked), automatic RLS can stay on, and advanced settings can be left as they are.
3. When it is ready, press **Connect** (top of the page) and copy the **Session pooler** string. Not "Direct connection".
4. Replace `[YOUR-PASSWORD]`, brackets included, with the password. Do not run any SQL.

### 4. Install on the computer

**Windows**

1. In a Command Prompt, run `python --version`, or `py --version`. It must be 3.11 or newer. If it is missing, download a 3.12 or 3.13 "Windows installer (64-bit)" from python.org, tick **Add python.exe to PATH**, install, and open a **new** Command Prompt.
2. In their private repo on GitHub: **Code → Download ZIP**, then right click → **Extract all**.
3. Open the extracted folder until `pyproject.toml` is visible (there is often a second folder with the same name inside). Click the address bar, type `cmd` and press Enter.
4. Run, one by one:
   ```bat
   py -m venv .venv
   .venv\Scripts\activate.bat
   python -m pip install -e .
   copy .env.example .env
   python -m filipides genkey
   notepad .env
   ```

**Mac** (same steps in Terminal, opened in the project folder)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
cp .env.example .env
python -m filipides genkey
open -e .env
```

If they close the window, they must go back to the folder and activate `.venv` again.

### 5. Fill in `.env`

The user types, after each `=`, with no spaces or quotes:

- `DATABASE_URL`: delete the example after the `=` and paste the full string from step 3.
- `ENCRYPTION_KEY`: the line that `genkey` printed (ends in `=`).
- `GARMIN_EMAIL` and `GARMIN_PASSWORD`.
- `ATHLETE_USER_ID`: leave empty.

Save and close.

### 6. Tables, Garmin login and history

```bash
python -m filipides migrate
python -m filipides login
python -m filipides sync --days 365 --wellness-days 90
```

`login` may ask for a code Garmin sends them. The first `sync` can take many minutes: don't close the window until the prompt comes back. Check: `activities` has rows in Supabase's Table Editor.

### 7. Daily sync on GitHub

1. In their repo: **Settings → Secrets and variables → Actions → New repository secret**. Create `DATABASE_URL` and `ENCRYPTION_KEY`, **copied from `.env`**, only the part after `=`. Don't generate a new key.
2. **Actions** tab (if GitHub asks, enable workflows) → **Sync Garmin** → **Run workflow**. If Sync Garmin is not listed, open `https://github.com/<their-user>/<their-repo>/actions/workflows/sync.yml`.
3. A green tick means it works. If it is red, ask for the error text of the failed step.

### 8. Connect the assistant

Only after step 7 is green. Paste [`coach-instructions.md`](../coach-instructions.md) (ask the user to copy it into the chat) into a new project.

- **With the Supabase connector (MCP):** Base + Variant A. Limit it to this project. Some plans, including free ones, may not show it or may not allow writing: see [`chatgpt.md`](../chatgpt.md).
- **Without it:** Base + Variant B. Run `python -m filipides export --out training.md`, attach that file to the chat and ask for a plan. The user saves the JSON that comes back as `plan.json` in the project folder, checks it with `python -m filipides import-plan plan.json --dry-run`, and loads it with the same command without `--dry-run`.

### 9. Send the plans to the watch

`python -m filipides push-plan --dry-run` shows what would be sent; without `--dry-run` it sends the running and cycling sessions of the next 7 days to Garmin Connect, and the watch gets them when it syncs. To do it every day, in GitHub: **Settings → Secrets and variables → Actions → Variables** tab, create `PUSH_PLANS` with value `true`.

### If something fails

| Message or symptom | What to do |
|---|---|
| `python` is not recognised | Try `py`; reinstall ticking **Add python.exe to PATH**; open a new window |
| `No module named filipides` | Activate `.venv`, and check that the window is in the folder with `pyproject.toml` |
| `DATABASE_URL is not a valid connection string`, or `InterfaceError ... address is None` | Copy the Session pooler string again: one line, no quotes, no `[YOUR-PASSWORD]` |
| `password authentication failed` | Reset the database password in Supabase and update `.env` and the secret |
| Garmin login fails | Check the password by signing in at connect.garmin.com, fix `.env`, run `login` again |
| `No Garmin session stored` on GitHub | Run `login` locally; check both secrets are copied from the same `.env` |
| `cannot be decrypted` | `ENCRYPTION_KEY` differs: make the secret equal to `.env` |
| `ENCRYPTION_KEY is not a valid key` | Copy the whole line `genkey` printed, with the final `=` |
