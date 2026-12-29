# README Generator

A GitHub Profile README Generator built with **HTML, CSS and vanilla JavaScript**.
The app is a static website; the only server it uses is **Supabase**, and that is
just for the login accounts.

The app has a simple **login and registration** that reads and writes the
`public.users` table in your Supabase project, then opens the README builder.

## Features

- Professional landing page (black + violet theme, six colour themes)
- Dashboard-style README builder with sidebar navigation
- Sections: Hero Banner, Profile, About Me, Social Links, Tech Stack, GitHub Stats, Education, Experience, Achievements, Preview
- Searchable multi-select Tech Stack with 257 skills across 15 categories, each with a real logo
- GitHub widgets (Stats, Top Languages, Contribution Streak, Trophies, Profile Views, Contribution Graph) — all real data, no fake metrics
- Live Markdown preview that updates as you type
- Markdown generated in the browser (no server round-trip)
- Copy Markdown + Download README.md
- Login and registration backed by Supabase, with bcrypt-hashed passwords
- Responsive layout (works from 1920px down to 390px)

## Tech Stack

| Layer    | Technology                                        |
|----------|---------------------------------------------------|
| Frontend | HTML, CSS, JavaScript (no build step, no npm)    |
| Login    | Supabase (Postgres) via its REST API              |
| Data     | GitHub REST API (public read-only)                |

There is **no custom backend**. The website is plain static files; Supabase only
stores the login accounts. The README itself is built in the browser, and your
profile is kept in the browser's `localStorage`.

## One-time database setup

The `users` table has Row Level Security switched on, so the browser cannot
write to it directly. Two small database functions do the work instead, so the
password is hashed inside Postgres and the table stays closed to the browser.

1. Open your Supabase project → **SQL Editor** → **New query**
2. Paste the contents of [`supabase/sql/setup.sql`](supabase/sql/setup.sql)
3. Press **Run**

That script:

- creates the `pgcrypto` extension (for bcrypt)
- creates `public.users` (`id`, `email`, `password`) if it is missing
- adds `register_user(email, password)` and `login_user(email, password)`
- lets the browser call only those two functions
- blocks direct access to the table
- reloads the PostgREST schema so the functions work immediately

Until that script has been run, the login page says so plainly instead of
failing silently.

## Project Structure

```
minorproject/
├── frontend/
│   ├── index.html            # Login page
│   ├── register.html         # Registration page
│   ├── builder.html          # README builder (the dashboard, login required)
│   ├── landing.html          # Landing page — the first screen when the project runs
│   ├── css/
│   │   ├── themes.css        # Colour theme tokens
│   │   ├── landing.css       # Landing page
│   │   ├── auth.css          # Login / registration pages
│   │   └── builder.css       # Builder
│   └── js/
│       ├── supabase-config.js # Project URL + anon key + REST helper
│       ├── auth.js            # Login, registration, session
│       ├── auth-pages.js      # Login / registration form wiring
│       ├── auth-guard.js      # Protects the builder, logout button
│       ├── builder.js         # Builder state and UI
│       ├── readme-render.js   # Markdown generator
│       ├── markdown.js        # Markdown -> HTML preview
│       ├── tech-library.js    # Skill library and logo mapping
│       ├── widget-themes.js   # Per-widget theming
│       ├── github-profile.js  # Loads a public GitHub profile
│       ├── banner-data.js     # Hero banner pool
│       ├── themes.js          # Theme provider
│       └── landing.js         # Landing page behaviour
├── desktop/                # Windows desktop app (Electron)
│   ├── main.js             # Local server + the app window
│   ├── build/icon.png      # App icon
│   └── package.json        # electron-builder configuration
├── dist/
│   └── README-Generator.exe # The built Windows app
├── serve.js            # Tiny static server for the frontend
├── supabase/
│   └── sql/
│       ├── setup.sql              # Run once in the Supabase SQL Editor
│       └── cleanup_test_accounts.sql # Removes the accounts the test runs created
└── README.md
```

## How to Run

The project is plain static files, so any static file server works.

**The app starts on the landing page.** `serve.js` maps the root URL `/` to
`landing.html`, so opening the server address shows the landing page first.
The **Create README** button opens the login page (`index.html`), which is also
served directly at `/index.html`. A successful login opens the builder; a
failed one shows the reason on the page.

### Option 1 — The bundled server (easiest)

```bash
node serve.js
```

Then open <http://127.0.0.1:5500/landing.html> (or <http://127.0.0.1:5500/>,
which serves the same landing page). The server prints the landing page address
when it starts. Use `node serve.js 8080` for a different port.

### Option 2 — VS Code Live Server

1. Open the `frontend` folder in VS Code.
2. Right-click `landing.html` → **Open with Live Server**.
3. The browser opens at `http://127.0.0.1:5500/landing.html`.

### Option 3 — Python's built-in server

```bash
cd frontend
python -m http.server 5500
```

Then open <http://127.0.0.1:5500/landing.html>.

> Opening the files directly with `file://` also works, but a local server is
> more reliable across browsers.

## The desktop app (Windows `.exe`)

The same website is also packaged as a standalone Windows app.

**`dist/README-Generator.exe`** — double click it and a window opens on the
login page. A correct email and password opens the README builder (the
dashboard); a wrong one leaves you on the login page with the reason shown.
The `.exe` is portable: it needs no installation and no Node.js, and it
unpacks itself into a temporary folder the first time it runs (that first
start takes a few seconds).

It is an [Electron](https://www.electronjs.org/) app: the `frontend` folder is
served from a tiny local web server on `127.0.0.1` and shown in one window, so
every page behaves exactly as it does in a browser.

### Building the `.exe` yourself

```bash
cd desktop
npm install          # once
npm run dist         # writes ../dist/README-Generator.exe
```

`npm start` runs the app straight from the source without building.

### How it is put together

```
desktop/
├── main.js           # Electron main process: local server + the window
├── build/
│   └── icon.png      # the app icon
└── package.json      # build configuration (electron-builder)
```

`main.js` serves the `frontend` folder over `http://127.0.0.1` and opens
`index.html`, which is the login page. The renderer runs sandboxed, with no
Node.js access, and the database is still Supabase — the app needs an internet
connection to log in.

## How to Test

1. **Open the app** — with `node serve.js`, the landing page (`landing.html`)
   appears first; press **Create README** to reach the login page
   (`index.html`). The desktop app opens the login page directly.
2. **Register** — open `register.html`, fill in email + password + confirm
   password, press **Create Account**. You are sent to the login page.
3. **Duplicate email** — register the same email again: *"An account with this
   email already exists."*
4. **Login** — enter the email and password you registered: the builder opens.
5. **Wrong password** — enter the right email with a wrong password:
   *"Incorrect email or password. Please try again."*
6. **Password mismatch** — on the registration page, make the two passwords
   differ: *"Passwords do not match."*
7. **Logout** — press **Logout** in the builder header: you land back on
   `index.html` (the login page). Opening `builder.html` while signed out also
   redirects you to the login page.
8. **The builder still works** — fill the Profile section, press **Save**
   (saved in this browser), open **Preview**, then **Copy Markdown** and
   **Download README.md**.

## How the Login Works

| Piece          | Where it lives                                              |
|----------------|-------------------------------------------------------------|
| Account list   | `public.users` table in Supabase                            |
| Password store | bcrypt hash, made by `pgcrypto` inside the database         |
| Registration   | `register_user(email, password)` database function          |
| Login check    | `login_user(email, password)` database function             |
| Session        | `localStorage` key `readme_generator_session`               |
| Browser code   | `frontend/js/auth.js` and `frontend/js/supabase-config.js`  |

The browser hashes nothing itself: the typed password goes to Postgres over
HTTPS, Postgres compares it against the stored bcrypt hash, and only a
successful match returns the account id and email. The password hash is never
sent to the browser and the plain password is never stored anywhere.

### About the anon key

`frontend/js/supabase-config.js` holds the project URL and the **anon** key.
That key is designed to be public — it is the same key every visitor's browser
gets. What it can actually do is decided by the database, and in this project
it is limited to calling `register_user` and `login_user`. The `users` table
itself is not readable or writable with it. The `service_role` key is the one
that must never go into frontend code, and it is not in this repository.

> **Still a student project.** There is no password reset, no email
> verification and no rate limiting on the login function. Add those before
> this is used for anything real.
