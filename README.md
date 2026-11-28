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
