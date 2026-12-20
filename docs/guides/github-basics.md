# GitHub basics for fit-filipides

You don't need to be a developer to use this project, but you do need a GitHub account. This page explains the few ideas you need. If you use an AI assistant, give it [`docs/ai/github-setup.md`](../ai/github-setup.md) and it will walk you through the steps.

## What GitHub does here

GitHub plays two roles for you:

1. **It holds a copy of the code.** The project lives in a *repository* (repo): a folder of files with a full history of changes.
2. **It runs the daily sync for you.** A feature called *GitHub Actions* runs the Garmin sync every day on GitHub's servers, so your computer doesn't have to be on.

## Ideas you need

| Term | Plain meaning |
|---|---|
| **Repository (repo)** | A project folder stored on GitHub. |
| **Fork / copy** | Your own copy of someone else's repo. Changes in your copy don't affect the original. |
| **Public / private** | Public: anyone can see it. Private: only you (and people you invite). |
| **GitHub Actions** | Automatic tasks that run on GitHub's servers, on a schedule or when you press a button. |
| **Workflow** | One of those tasks, defined in a file under `.github/workflows/`. Here it is called **Sync Garmin**. |
| **Secret** | A private value (like your database address) that Actions can use but nobody can read back, not even you. |
| **Variable** | A non-secret setting, such as `PUSH_PLANS=true`. |
| **Pull request (PR)** | A proposal to merge changes. Only needed if you want to contribute back. |

## Public or private copy?

Use a **private** copy. The sync job writes logs, and your training is personal data. A fork of a public repo is public and cannot be made private, so the safer route is to create a new private repo from the project's files (GitHub's *Import repository* page, or download the ZIP and upload it to a new private repo). Private repos have a free monthly allowance of Actions minutes that is more than enough for one daily sync.

## The setup in six steps

1. **Create a GitHub account** (free) at github.com. Turn on two-factor authentication.
2. **Create your private copy** of the project, as above.
3. **Do the Supabase setup first** (see [`supabase-basics.md`](supabase-basics.md)). You need the `DATABASE_URL` it produces.
4. **Run the one-time steps on your own computer**: install, `migrate`, and `login` with your Garmin MFA code. The login must be done locally, because it needs your Garmin password and a code sent to you. They never go into GitHub.
5. **Add secrets to your repo.** In your repo: *Settings → Secrets and variables → Actions → New repository secret*. Create:
   - `DATABASE_URL`: your Supabase connection string.
   - `ENCRYPTION_KEY`: the same value that is in your local `.env`.
   - `ATHLETE_USER_ID`: only if your database has more than one user.
6. **Run it once by hand.** Open the *Actions* tab, choose **Sync Garmin**, press **Run workflow**. A green tick means it works. After that it runs daily.

Optional: to let the job also send your plans to the watch, create a *variable* (not a secret) named `PUSH_PLANS` with value `true`.

## Optional: connect your repo to Claude or Codex

If you want an AI to help you change the project (add a feature, fix an error, update the code), you can connect your **private repo** to a coding assistant:

- **Claude**: install the Claude GitHub app (github.com/apps/claude) or connect GitHub from your Claude account settings. Claude can then read the repo and propose changes as pull requests.
- **ChatGPT Codex**: in ChatGPT, connect your GitHub account to Codex and choose the repo. Availability depends on your ChatGPT plan.

Safe way to do it:

- Give access to **only this one repo**, not "all repositories".
- You review and merge every pull request yourself. The assistant should never push straight to your main branch.
- Don't give the assistant your secrets. It doesn't need `DATABASE_URL`, `ENCRYPTION_KEY` or your Garmin password to edit code. Secrets stay in GitHub's secrets and your local `.env`.
- You can revoke access at any time in GitHub: *Settings → Applications*.

Menus and plan requirements change often, so check the current instructions of each product.

## Things that commonly go wrong

- **The *Actions* tab says workflows are disabled.** On a new copy, press the green button that enables them.
- **The job stops running after a while.** GitHub pauses scheduled workflows in repos with no activity for about two months. Open the Actions tab and re-enable it.
- **"Session is no longer valid".** Garmin logged you out. Run `python -m filipides login` again on your computer.
- **Garmin blocks GitHub's servers.** Garmin rejects some data-centre addresses. If so, run the sync from your own computer or an always-on machine instead.

## Golden rules

- Never commit your `.env` file. It is already in `.gitignore`; leave it there.
- Never paste passwords, `DATABASE_URL` or `ENCRYPTION_KEY` into a chat, an issue or a commit. Type them only into `.env` or the GitHub secrets form.
- Keep the repo private unless you are sure nothing personal is in it.
