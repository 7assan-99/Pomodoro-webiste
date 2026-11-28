# Flowlight website

The public pages for the Flowlight app: a home page, the **privacy policy** and the
**support page** that the App Store listing links to. Plain HTML and CSS, no scripts,
nothing loaded from anywhere else.

| Page | Address |
|---|---|
| Home | `https://7assan-99.github.io/Pomodoro-webiste/` |
| Privacy policy | `https://7assan-99.github.io/Pomodoro-webiste/privacy/` |
| Support | `https://7assan-99.github.io/Pomodoro-webiste/support/` |

## Publishing

GitHub Pages serves the `docs/` folder: **Settings → Pages → Build and deployment →
Source: Deploy from a branch → Branch: `main`, folder `/docs` → Save.** A push to
`main` publishes within a minute or two.

## Changing something

- The contact email is in `docs/privacy/index.html` and `docs/support/index.html`, and
  once in `tools/check_site.py` (`CONTACT`), which checks that every page still shows it.
- If the app ever changes what it does with information (analytics, sync, an account),
  update the privacy policy and its date **before** the app update is released, and
  update the app's App Privacy answers in App Store Connect to match.

## Checks

`python3 tools/check_site.py` fails on any script, anything loaded from another site, a
broken link, or a privacy page that has lost its date or contact address. It runs on
every push (`.github/workflows/check.yml`); its tests are `python3 -m unittest tools/test_check_site.py`.

## Security: who can change this site

Anyone can read or fork a public repository, but only people with **write access** can
change it, and the site only ever shows what is on `main`. To keep it that way:

- **Keep the collaborator list empty** (Settings → Collaborators) and never add secrets to this repository.
- **Turn on two-factor authentication** for the GitHub account. A stolen account is the realistic way in.
- **Protect `main` with a ruleset** (Settings → Rules → Rulesets → New branch ruleset): target the default
  branch; block deletions; block force pushes; require a pull request before merging; require the
  `check` status check to pass.
- **Settings → Actions → General**: set *Fork pull request workflows* to require approval for all outside
  collaborators, and *Workflow permissions* to read-only.
- `.github/CODEOWNERS` makes the owner the reviewer of every file. `.github/dependabot.yml` opens a
  pull request when a workflow's action has a new version.
- `.github/workflows/live-check.yml` fetches the published pages every Monday and fails, which emails
  the owner, if one stops loading, loses the policy or the contact address, or gains a script.
  GitHub pauses scheduled workflows after 60 days with no activity in the repository; run it by
  hand from the Actions tab now and then.
