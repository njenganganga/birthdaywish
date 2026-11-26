# Birthday Wish 🎂

A small Python birthday-wish generator with a polished, responsive web interface and a collection of 55 wishes across five moods.

## Run the web app

Requires Python 3.8+ and no third-party packages:

```bash
python birthday.py --web
```

Open <http://127.0.0.1:8000> in your browser. To use a different port, run `python birthday.py --web --port 8080`.

## Run the command-line version

```bash
python birthday.py
```

The web interface gets randomized wishes from the Python backend at `/api/wish`; the CLI uses the same wish collection. Available styles are heartfelt, funny, inspiring, friendship, and celebration.
