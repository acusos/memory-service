cat << 'EOF' > scripts/openwebui_integration.py
"""
Open WebUI Integration Script
Mount this into Open WebUI container and inject via startup command.
"""
import os
import requests
from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

AMS_URL = os.getenv("AMS_URL", "http://192.168.20.112:8001/api")

class AMSMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = call_next(request)
        
        # Record chat completions
        if request.url.path == "/api/chat/completions" and request.method == "POST":
            try:
                body = await request.body()
                # Record will happen via event handler, not here
            except Exception as e:
                logger.error(f"Error in AMS middleware: {e}")
        
        return response

def setup_ams(app: FastAPI):
    """Hook into Open WebUI's FastAPI app."""
    app.add_middleware(AMSMiddleware)
    logger.info("AMS Integration loaded")
EOF

