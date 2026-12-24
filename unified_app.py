"""Unified ASGI gateway: STARK SOLUTIONS at root, DOOM UNIFIED AI under /doom."""
from app_v5 import app as stark_app
from doom_ai.main import app as doom_app

# Keep routers, lifecycle, settings and data domains separate.
stark_app.mount("/doom", doom_app)
app = stark_app
