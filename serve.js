/* ============================================================
   serve.js - a tiny static server for the frontend.

   The project is plain static files, so it only needs something
   to hand them to the browser. This does that and nothing else.

   Usage:
       node serve.js            -> http://127.0.0.1:5500/landing.html
       node serve.js 8080       -> a different port
   ============================================================ */

const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, 'frontend');
const PORT = parseInt(process.argv[2], 10) || 5500;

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
    '.ico': 'image/x-icon',
    '.woff': 'font/woff',
    '.woff2': 'font/woff2',
};

http.createServer((req, res) => {
    let urlPath = decodeURIComponent(req.url.split('?')[0]);
    if (urlPath === '/') urlPath = '/landing.html';

    const file = path.join(ROOT, urlPath);
    if (!path.resolve(file).startsWith(path.resolve(ROOT))) {
        res.writeHead(403);
        return res.end('forbidden');
    }

    fs.readFile(file, (err, buf) => {
        if (err) {
            res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
            return res.end('not found: ' + urlPath);
        }
        const type = TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream';
        res.writeHead(200, { 'Content-Type': type, 'Cache-Control': 'no-cache' });
        res.end(buf);
    });
}).listen(PORT, '127.0.0.1', () => {
    console.log('README Generator is running');
    console.log('  ->  http://127.0.0.1:' + PORT + '/landing.html');
    console.log('  (the landing page) press Ctrl+C to stop');
});
