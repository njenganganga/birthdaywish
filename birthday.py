"""Birthday wish generator with a command-line and local web interface.

Run ``python birthday.py`` for the command-line prompt, or
``python birthday.py --web`` to start the local web app at http://127.0.0.1:8000.
"""

import argparse
import json
import random
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse


# Wishes are grouped so both the CLI and web UI can offer different moods.
_WISHES = {
    "heartfelt": [
        "May your birthday be filled with sunshine and smiles, laughter, love, and cheer.",
        "Wishing you a day filled with happiness and a year filled with joy.",
        "Hope your special day brings you all that your heart desires!",
        "May all your wishes come true today and always.",
        "On your special day, may you be surrounded by the people who love and cherish you.",
        "Your kindness makes the world brighter. May this year return that brightness to you tenfold.",
        "May the year ahead bring you peaceful moments, meaningful memories, and all the love you deserve.",
        "Today we celebrate the wonderful person you are and all the joy you bring to others.",
        "May you always find reasons to smile and people who remind you how deeply you are loved.",
        "Wishing you a birthday as warm, generous, and beautiful as your heart.",
        "May every candle remind you of a life filled with people who are grateful for you.",
        "You make ordinary days feel special. Today, may the world make your day feel extraordinary.",
        "May your birthday be wrapped in love and your new year of life in possibility.",
        "I hope you feel celebrated today, not just for what you do, but for exactly who you are.",
        "May the memories you make today become some of your favorite stories tomorrow.",
    ],
    "funny": [
        "You are not getting older; you are just becoming a limited-edition classic.",
        "Happy Birthday! May your cake be sweet and your responsibilities mysteriously disappear.",
        "Another year wiser—and still young enough to pretend you did not see that candle count.",
        "Age is just a number. Cake, however, is a very important number of slices.",
        "Congratulations on leveling up! Your reward: cake and absolutely no tutorial.",
        "May your birthday be full of presents, snacks, and people who laugh at your jokes.",
        "You have officially reached the age where a good nap counts as a party plan. Enjoy!",
        "Happy Birthday! Remember: calories do not count when someone else brings the cake.",
        "You are aging like a fine cheese: more interesting, and best enjoyed with crackers.",
        "Wishing you a day so fun that your phone's photo memories need a day off afterward.",
    ],
    "inspiring": [
        "Here's to a bright, healthy, and exciting future. Your best chapters are still ahead.",
        "May this new year of life give you courage to chase what sets your heart alight.",
        "Another trip around the sun is another chance to grow, explore, and begin again.",
        "May you trust your journey, celebrate your progress, and make room for big dreams.",
        "Your presence is a gift to the world. Keep sharing your light wherever you go.",
        "May this year bring brave beginnings, unexpected opportunities, and well-earned victories.",
        "Keep becoming the person you are proud to be. The world is better with your ideas in it.",
        "May every challenge teach you something and every success remind you how capable you are.",
        "A new year is a fresh page. Fill it with adventures that feel true to you.",
        "May your next year be full of purpose, joyful surprises, and dreams turning into plans.",
    ],
    "friendship": [
        "Happy Birthday to a friend who makes every day brighter. I am lucky to know you.",
        "Cheers to all our laughter, adventures, and memories—and to many more to come.",
        "May your day be surrounded by your favorite people, your favorite songs, and your favorite cake.",
        "Thanks for being the kind of friend who makes life more fun. Today is all about you!",
        "Wishing you a year of spontaneous plans, long laughs, and friendships that feel like home.",
        "You deserve a birthday as wonderful as the friendship you give so freely.",
        "Here's to celebrating you today and making even more unforgettable memories together.",
        "May your birthday be full of good company and all the little things that make you happy.",
        "Friends like you make every year better. Have the happiest birthday yet!",
        "I hope today brings you the same comfort and joy you bring to everyone around you.",
    ],
    "celebration": [
        "May your birthday sparkle with laughter, delicious treats, and moments worth dancing for.",
        "Wishing you a day full of happy surprises and a year packed with reasons to celebrate.",
        "Let the candles shine, the music play, and the good times roll. Happy Birthday!",
        "May today be the start of a year filled with good luck, good health, and great memories.",
        "Here's to a birthday full of joy and a future brighter than every candle on your cake.",
        "May your day be as colorful as confetti and as sweet as your favorite dessert.",
        "Celebrate every little win today—you have earned a whole day of feeling amazing.",
        "Wishing you a birthday filled with laughter, love, and everything that makes you happiest.",
        "May your special day be the opening scene of your most joyful year yet.",
        "Today is your reminder that the world is better with you in it. Celebrate big!",
    ],
}


def get_categories():
    """Return the available wish categories."""
    return list(_WISHES)


def generate_birthday_quote(category=None):
    """Return a random birthday wish, optionally from a category."""
    wishes = _WISHES.get(category, []) if category else []
    if not wishes:
        wishes = [wish for category_wishes in _WISHES.values() for wish in category_wishes]
    return random.choice(wishes)


def create_birthday_message(name, category=None):
    """Build a personalized birthday message."""
    name = name.strip() or "you"
    quote = generate_birthday_quote(category)
    return f"Celebrating you today and always, {name}! 🎉🎂 {quote} Have a fabulous birthday."


class BirthdayHandler(BaseHTTPRequestHandler):
    """Serve the front end and a small JSON wish-generation endpoint."""

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/wish":
            params = parse_qs(parsed.query)
            name = params.get("name", [""])[0][:80]
            category = params.get("category", [""])[0]
            if category not in _WISHES:
                category = None
            quote = generate_birthday_quote(category)
            self._send_json({
                "name": name.strip() or "you",
                "category": category or "surprise",
                "quote": quote,
                "message": create_birthday_message(name, category),
            })
        elif parsed.path == "/api/categories":
            self._send_json({"categories": get_categories()})
        elif parsed.path in ("/", "/index.html"):
            index_path = Path(__file__).with_name("index.html")
            try:
                content = index_path.read_bytes()
            except OSError:
                self.send_error(404, "Front end not found")
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_error(404, "Not found")

    def _send_json(self, payload):
        content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format_string, *args):
        # Keep the local server output concise.
        print(f"[{self.log_date_time_string()}] {args[0]}")


def run_web_server(host="127.0.0.1", port=8000):
    """Start the local birthday-wish web app."""
    server = ThreadingHTTPServer((host, port), BirthdayHandler)
    print(f"Birthday Wish is running at http://{host}:{port} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBirthday Wish stopped.")
    finally:
        server.server_close()


def main():
    parser = argparse.ArgumentParser(description="Create a personalized birthday wish.")
    parser.add_argument("--web", action="store_true", help="start the local web interface")
    parser.add_argument("--host", default="127.0.0.1", help="web server host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="web server port (default: 8000)")
    args = parser.parse_args()

    if args.web:
        run_web_server(args.host, args.port)
    else:
        name = input("What is your name? ")
        print(create_birthday_message(name))


if __name__ == "__main__":
    main()
