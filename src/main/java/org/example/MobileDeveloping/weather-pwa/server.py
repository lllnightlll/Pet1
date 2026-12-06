"""
Локальная раздача weather-pwa.
Cookie ставит только сервер через Set-Cookie. JS и Service Worker это сделать не могут.
Secure / __Host- не используем: страница открыта по http://127.0.0.1 (не HTTPS).
"""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

APP_PORT = 5500

# HttpOnly — видна в Application, не видна в document.cookie.
SESSION_COOKIE = "session=demo-httponly; Path=/; HttpOnly; SameSite=Lax"
# Без HttpOnly — видна и в Application, и в document.cookie.
THEME_COOKIE = "ui-theme=light; Path=/; SameSite=Lax"


class WeatherPwaHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Set-Cookie", SESSION_COOKIE)
        self.send_header("Set-Cookie", THEME_COOKIE)
        super().end_headers()


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", APP_PORT), WeatherPwaHandler)
    print(f"Serving weather-pwa on http://127.0.0.1:{APP_PORT}/")
    server.serve_forever()
