# Supabase basics for fit-filipides

Supabase is where your Garmin data is stored. This page explains the ideas you need. If you use an AI assistant, give it [`docs/ai/supabase-setup.md`](../ai/supabase-setup.md) and it will guide you through the steps.

## What Supabase does here

Supabase hosts a **PostgreSQL database**, the same kind of database used by many large applications, in a project that belongs to you. This project:

- **writes** your Garmin activities, sleep, HRV and so on into it (the sync);
- lets your **AI assistant read** it through ready-made views, and write training plans back.

There is no server run by this project. The data goes from Garmin to *your* Supabase project, nowhere else.

## Ideas you need

| Term | Plain meaning |
|---|---|
| **Project** | Your own database environment in Supabase. You create one. |
| **Database password** | Chosen when you create the project. It protects the database. Save it in a password manager; Supabase can reset it but not show it again. |
| **Connection string** | A single line that contains the address and password of your database. Here it is `DATABASE_URL`. Treat it like a password. |
| **Session pooler** | The connection type to use. It works over IPv4, which GitHub Actions and most home networks need. The "direct" connection is IPv6-only and often fails. |
| **Migration** | A numbered SQL file (in `migrations/`) that creates tables and views. `python -m filipides migrate` applies them in order, and is safe to repeat. |
| **Table / view** | A table stores data. A view is a ready-made summary. The `coach.*` views are what the AI reads. |
| **RLS (row-level security)** | A lock on each table. The project turns it on and adds no public rules, so the data is not reachable from the internet through Supabase's web API. |
| **MCP** | The connector that lets Claude or ChatGPT query your database. |

## The setup in five steps

1. **Create an account** at supabase.com (the free plan is enough). Sign-in with GitHub is fine.
2. **Create a new project.** Pick a name, a strong database password, and a **region in Europe** (for example Frankfurt, Ireland or London). That keeps your health data in the EU/Europe, which matters for privacy rules such as GDPR, and it is closer to you. **The region cannot be changed afterwards**: if you picked the wrong one, create a new project and run the setup again. A long password of letters and digits only avoids problems later. Save it. Wait a minute or two until the project is ready.
3. **Copy the session-pooler connection string.** In the project, press **Connect** (top of the page) and choose **Session pooler**. Replace `[YOUR-PASSWORD]` with your database password. If the password contains characters such as `@`, `:` or `/`, either choose a simpler one or URL-encode those characters.
4. **Put it in `.env`** as `DATABASE_URL=...` (and later in GitHub as a secret). Never in a chat.
5. **Create the tables.** On your computer: `python -m filipides migrate`. Supabase's *Table Editor* should now list `activities`, `planned_workouts` and others.

You do **not** need Supabase's API keys (`anon`, `service_role`). This project connects straight to Postgres with the connection string.

## Connecting your AI assistant

In your Claude or ChatGPT project, add the **Supabase MCP connector** and limit it to *this* project only. Then paste [`docs/coach-instructions.md`](../coach-instructions.md) into the project's instructions.

Be aware: the standard Supabase MCP connection has full permissions on the project. Use it only with your own account. For a more restricted option, apply migration `003` and use the `claude_planner` role, which can read the views and write only to the planning tables. Read its header first.

## Things that commonly go wrong

- **Connection errors.** Almost always the wrong connection type. Use *Session pooler*, not *Direct connection*.
- **"Password authentication failed".** The password is wrong or has special characters. Reset it in *Project Settings → Database* and update `.env` and the GitHub secret.
- **Project paused.** On the free plan, Supabase pauses a project after about a week of inactivity. The daily sync keeps it awake. If it is paused, press *Restore* in the dashboard.
- **Empty tables after `migrate`.** That is normal. Data appears after `login` and `sync`.

## Golden rules

- Save the database password in a password manager.
- `DATABASE_URL` is secret: only in `.env` and GitHub secrets.
- Don't enable public access or add policies to the tables unless you know why.
- Your training and health data is personal: think twice before connecting other tools to this database.
