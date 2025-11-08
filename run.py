"""
Entry point for running the WhatsApp Bot application
"""
import uvicorn
from backend.app import app

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

