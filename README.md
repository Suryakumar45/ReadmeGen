# README Generator

A GitHub Profile README Generator. You fill in a simple form, and the app builds
a ready-to-use `README.md` for your GitHub profile. It runs fully in the browser:
the live Markdown preview, the Markdown export, and the download all happen in
the page.

The site is plain HTML, CSS, and JavaScript. Login accounts are stored in
Supabase.

## Features

- Login and registration backed by Supabase (passwords hashed with bcrypt)
- Dashboard-style builder with sections: Hero Banner, Profile, About Me, Social Links, Tech Stack, GitHub Stats, Education, Experience, Achievements, and Preview
- Searchable Tech Stack picker with 257 skills, each with a real logo
- GitHub widgets (stats, top languages, contribution streak, trophies, profile views, contribution graph) that use your real GitHub data
- Live Markdown preview that updates as you type
- Copy the Markdown or download `README.md`
- Colour themes and a responsive layout
- A Windows desktop app (Electron) in `desktop/`

## Run it locally

You need [Node.js](https://nodejs.org/) installed. No `npm install` is needed for
the website.

1. Set up the login database once. In your Supabase project, open
   **SQL Editor**, start a new query, paste the contents of
   [`supabase/sql/setup.sql`](supabase/sql/setup.sql), and press **Run**.
   This creates the `users` table and the `register_user` and `login_user`
   functions that login and registration call. Login does not work until you
   do this step.
2. Start the bundled static server from the project root:

   ```bash
   node serve.js
   ```

3. Open <http://127.0.0.1:5500/landing.html> in your browser. The root
   address <http://127.0.0.1:5500/> opens the same landing page first.
4. Press **Create README** to open the login page (`index.html`). Register a
   test account, log in, and the README builder opens.

Any static file server works too, for example `python -m http.server 5500` run
from the `frontend` folder.

### Desktop app (optional)

```bash
cd desktop
npm install
npm start
```

## Project layout

```
frontend/   Static website: HTML, CSS, JavaScript
backend/    Optional FastAPI backend for README generation
database/   SQL schema
supabase/   Supabase SQL setup scripts for accounts
desktop/    Electron desktop app
serve.js    Small static server for the frontend
```

## More details

The older, full README is kept in [`docs/README-full.md`](docs/README-full.md).
It has the database setup details, the full project tree, and the testing steps.
