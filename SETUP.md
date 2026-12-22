# SETUP: deploy the CD-DVD profile to GitHub

A GitHub profile README lives in a special repository whose **name is exactly your GitHub username**. Follow these steps once.

## 1. Create the profile repository

1. Sign in to GitHub and open <https://github.com/new>.
2. **Repository name:** your exact username (for example, if your profile is `github.com/octocat`, the repository is `octocat`). GitHub shows a notice that this is a special repository.
3. Set it to **Public** (a private profile repository is not shown on your profile).
4. Leave "Add a README" **unchecked**, and don't add a `.gitignore` or license (this project already has a `LICENSE`).
5. Click **Create repository**.

## 2. Upload the files

Upload the **contents** of the `cd-dvd-github-profile` folder, not the folder itself. `README.md` must sit at the repository root.

**Option A: web upload (no git needed)**
1. On the new repository page click **uploading an existing file**.
2. Drag in `README.md`, `SETUP.md`, `LICENSE`, and the `assets`, `projects` and `scripts` folders.
3. The hidden `.github` folder is often skipped by drag-and-drop in file pickers. If it is missing, use Option B, or create the file by hand: **Add file → Create new file**, type `.github/workflows/snake.yml` as the name and paste the contents of `.github/workflows/snake.yml` from this project.
4. Commit directly to `main`.

**Option B: git**
```bash
unzip cd-dvd-github-profile.zip
cd cd-dvd-github-profile
git init -b main
git add .
git commit -m "Add CD-DVD profile"
git remote add origin https://github.com/CD-DVD/CD-DVD.git
git push -u origin main
```

## 3. Replace the placeholders

Search all files for `CD-DVD` and replace it with your username. It appears in:

| File | Where |
| :-- | :-- |
| `README.md` | the optional statistics cards and the four project "placeholder" links |
| `projects/PROJECTS.md` | the four project repository links |

When you create a real repository for a project (for example `reconx`), its link already points to the right address once the username is replaced. Change its status badge in `README.md` from `status-planned.svg` to `status-in-progress.svg` or `status-completed.svg` only when that is true.

## 4. Enable the contribution snake (GitHub Actions)

The workflow is `.github/workflows/snake.yml`. It needs no secrets.

1. Open the repository **Settings → Actions → General**.
2. Under **Workflow permissions** choose **Read and write permissions** and save. (The workflow commits the generated SVG back to the repository.)
3. Open the **Actions** tab. If asked, click **I understand my workflows, go ahead and enable them**.
4. Select **Generate contribution snake → Run workflow**.
5. When the run turns green, `assets/contribution-snake.svg` is replaced with your real contribution graph. It then refreshes daily.

Until the first run, the README shows a **placeholder grid** (labelled as such) rather than invented activity.

If the run fails, open its log. The snake step uses the public `Platane/snk` action (`svg-only@v3`). If the action's options ever change, the fix is in the `outputs:` block of the workflow.

## 5. Verify that everything renders

Open your profile page `https://github.com/CD-DVD` in a normal browser tab.

| Check | Expected |
| :-- | :-- |
| Banner | Dark cemetery scene with the CD-DVD title and black ravens flying across it |
| Terminal | Lines type out one by one, then fade and loop |
| Divider | Thin line with a small flapping bird in the middle |
| Status badges | Small rounded labels in the Practical Labs and Projects tables |
| Snake | Placeholder grid, then your real graph after step 4 |

Do a hard refresh (Ctrl/Cmd + Shift + R) if you see an old version. GitHub caches images for a short time after you change them.

### If the animation does not play

Animated SVG support varies by viewer (GitHub in a desktop browser, the mobile app, email clients, social previews and image proxies all behave differently). Fallbacks, in order:

1. **Nothing to do.** `ravens-animated.svg` contains its own fallback: where SMIL animation is not run, a frozen frame of the same artwork is shown instead of an empty scene.
2. **Use the static SVG.** In `README.md` change `assets/ravens-animated.svg` to `assets/ravens-static.svg`.
3. **Use the GIF.** Change it to `assets/ravens-animated.gif`. It is a 12-second seamless loop (about 2.8 MB, 760 px wide).

The same applies to `terminal-animation.svg`: in a viewer that does not run SVG animation it simply shows the finished terminal with all lines already typed.

### Dark and light mode

The artwork is dark by design and carries its own dark backgrounds, so the banner and terminal look the same in either GitHub theme. The thin divider and badges are designed to read on both.

## 6. Optional: the third-party statistics cards

The cards inside the collapsed "Optional live statistics" block are loaded from `github-readme-stats.vercel.app`, a public community service that can be slow or rate-limited. They show your real account data once the username is set. If they ever break, delete that `<details>` block; nothing else depends on it.

## Repository layout

```
cd-dvd-github-profile/
├── README.md                 the profile page
├── SETUP.md                  this guide
├── LICENSE                   MIT
├── assets/                   all images (SVG, PNG, GIF)
├── projects/PROJECTS.md      detail on planned projects
├── scripts/                  optional: the Python that generated the artwork
└── .github/workflows/snake.yml
```

`scripts/` is not needed for the profile to work. It is kept so the artwork can be regenerated or tweaked: `build_assets.py` writes the SVGs, `render_assets.py` renders the PNGs and GIF. They need Python 3 with `fonttools` and `playwright`, plus `ffmpeg`, and the font paths at the top of `scripts/lib.py` point at the machine they were built on. Delete the folder if you don't want it in your profile repository.

## What was and wasn't tested

Tested while building: every SVG parses as valid XML; the animated SVG and the terminal were played and captured frame by frame in headless Chrome; the GIF and PNGs were rendered from those; the workflow YAML parses; every local file the README references exists.

**Not tested** (no access from the build environment): rendering on github.com itself, the GitHub mobile app, and an actual run of the snake workflow. Use section 5 to confirm those on your account.
