"""Lancement : python run.py  →  http://127.0.0.1:5000"""
import logging
import os

from app import create_app

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
app = create_app()

if __name__ == "__main__":
    app.run(host=os.environ.get("EDGE_HOST", "127.0.0.1"), port=int(os.environ.get("EDGE_PORT", "5000")),
            debug=os.environ.get("EDGE_DEBUG") == "1", threaded=True)
