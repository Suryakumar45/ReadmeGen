/* ============================================================
   main.js - the desktop shell for the README Generator
   ------------------------------------------------------------
   The app is the same static website that lives in ../frontend.
   It is served from a tiny local http server on 127.0.0.1 and
   shown in a single window, so every page behaves exactly as it
   does on a normal web host:

     double click the .exe
        -> index.html  (the login page)
           -> correct email + password
              -> builder.html  (the dashboard)

   Nothing is bundled into the exe by hand: the frontend folder is
   copied next to the app by electron-builder, and this file only
   decides where to find it.
   ============================================================ */

'use strict';

const { app, BrowserWindow, shell, Menu } = require('electron');
const http = require('http');
const fs = require('fs');
const path = require('path');

const TYPES = {
    '.html': 'text/html; charset=utf-8',
    '.js': 'text/javascript; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.json': 'application/json',
    '.svg': 'image/svg+xml',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.gif': 'image/gif',
    '.webp': 'image/webp',
    '.ico': 'image/x-icon',
    '.svgz': 'image/svg+xml',
    '.woff': 'font/woff',
    '.woff2': 'font/woff2',
    '.ttf': 'font/ttf',
    '.otf': 'font/otf',
    '.txt': 'text/plain; charset=utf-8',
    '.md': 'text/markdown; charset=utf-8',
};

let server = null;
let mainWindow = null;

/* Where the frontend lives.
   - packaged:  process.resourcesPath/frontend  (copied in by electron-builder)
   - run from source:  ../frontend  next to this file */
function frontendDir() {
    const packaged = path.join(process.resourcesPath, 'frontend');
    if (fs.existsSync(packaged)) return packaged;
    return path.join(__dirname, '..', 'frontend');
}

/* The app icon, when it can be found. */
function iconPath() {
    const candidates = [
        path.join(__dirname, 'build', 'icon.png'),
        path.join(__dirname, '..', 'build', 'icon.png'),
    ];
    for (const file of candidates) {
        if (fs.existsSync(file)) return file;
    }
    return undefined;
}

/* A very small static file server. Only ever listens on 127.0.0.1. */
function startServer() {
    return new Promise((resolve, reject) => {
        const root = path.resolve(frontendDir());

        server = http.createServer((req, res) => {
            let requestPath;
            try {
                requestPath = decodeURIComponent(req.url.split('?')[0]);
            } catch (e) {
                requestPath = '/';
            }

            /* The app starts on the login page, which is index.html. */
            if (requestPath === '/' || requestPath === '') requestPath = '/index.html';

            const file = path.resolve(path.join(root, requestPath));
            if (file !== root && !file.startsWith(root + path.sep)) {
                res.writeHead(403, { 'Content-Type': 'text/plain' });
                return res.end('forbidden');
            }

            fs.readFile(file, (err, buffer) => {
                if (err) {
                    res.writeHead(404, { 'Content-Type': 'text/plain' });
                    return res.end('not found');
                }
                const type = TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream';
                res.writeHead(200, { 'Content-Type': type });
                res.end(buffer);
            });
        });

        server.on('error', reject);
        server.listen(0, '127.0.0.1', () => resolve(server.address().port));
    });
}

async function createWindow() {
    const port = await startServer();

    mainWindow = new BrowserWindow({
        width: 1320,
        height: 880,
        minWidth: 940,
        minHeight: 620,
        backgroundColor: '#060b09',
        title: 'README Generator',
        icon: iconPath(),
        autoHideMenuBar: true,
        webPreferences: {
            contextIsolation: true,
            nodeIntegration: false,
            sandbox: true,
        },
    });

    Menu.setApplicationMenu(null);
    mainWindow.removeMenu();

    /* The login page. The site takes over from here: a successful login
       goes to builder.html, a failed one shows the reason on the page. */
    await mainWindow.loadURL(`http://127.0.0.1:${port}/index.html`);

    /* The window is shown straight away, and is put in front of whatever
       the user was doing. */
    mainWindow.show();
    mainWindow.focus();

    /* Links that leave the app open in the normal browser. */
    mainWindow.webContents.setWindowOpenHandler(({ url }) => {
        shell.openExternal(url);
        return { action: 'deny' };
    });
    mainWindow.webContents.on('will-navigate', (event, url) => {
        if (!url.startsWith(`http://127.0.0.1:${port}/`)) {
            event.preventDefault();
            shell.openExternal(url);
        }
    });

    mainWindow.on('closed', () => {
        mainWindow = null;
    });
}

/* Only one copy of the app at a time. */
if (!app.requestSingleInstanceLock()) {
    app.quit();
} else {
    app.on('second-instance', () => {
        if (!mainWindow) return;
        if (mainWindow.isMinimized()) mainWindow.restore();
        mainWindow.focus();
    });

    app.whenReady().then(createWindow).catch((err) => {
        console.error('Could not start the app:', err);
        app.quit();
    });

    app.on('window-all-closed', () => app.quit());

    app.on('before-quit', () => {
        if (server) {
            server.close();
            server = null;
        }
    });
}
