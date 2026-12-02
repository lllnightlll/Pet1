/**
 * Статика + Set-Cookie для Docker (пакет serve оставляет только один Set-Cookie).
 * session — HttpOnly; ui-theme — читается из document.cookie.
 */
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const APP_PORT = Number(process.env.APP_PORT || 5500);
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const COOKIES = [
    "session=demo-httponly; Path=/; HttpOnly; SameSite=Lax",
    "ui-theme=light; Path=/; SameSite=Lax"
];
const TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".md": "text/markdown; charset=utf-8"
};

http.createServer((request, response) => {
    const urlPath = decodeURIComponent((request.url || "/").split("?")[0]);
    const relative = urlPath === "/" ? "index.html" : urlPath.replace(/^\/+/, "");
    const filePath = path.normalize(path.join(ROOT, relative));
    if (!filePath.startsWith(ROOT)) {
        response.writeHead(403);
        response.end();
        return;
    }

    fs.readFile(filePath, (error, data) => {
        response.setHeader("Set-Cookie", COOKIES);
        if (error) {
            response.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
            response.end("Not found");
            return;
        }
        const type = TYPES[path.extname(filePath)] || "application/octet-stream";
        response.writeHead(200, { "Content-Type": type });
        response.end(data);
    });
}).listen(APP_PORT, "0.0.0.0", () => {
    console.log(`Serving weather-pwa on http://0.0.0.0:${APP_PORT}/`);
});
