"""Main entry point for the Telegram bot."""

import logging
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from app.telegram.bot import create_bot
from app.utils.config import Config, ConfigError


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("bot.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Minimal HTTP health-check server
# Render (and similar PaaS) requires at least one open port for Web Services.
# We bind to $PORT so the port-scanner succeeds while the bot polls Telegram.
# ---------------------------------------------------------------------------

class _HealthHandler(BaseHTTPRequestHandler):
    """Serves a simple 200 OK for any GET request."""

    def do_GET(self) -> None:  # noqa: N802
        body = b"OK"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args) -> None:  # silence access logs
        pass


def _start_health_server() -> None:
    """Start the health-check HTTP server in a background daemon thread."""
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), _HealthHandler)
    logger.info(f"Health-check server listening on port {port}")
    server.serve_forever()


def _keep_alive() -> None:
    """Periodically ping the external URL to prevent Render from pausing the service."""
    import time
    import urllib.request
    import urllib.error
    
    # Render automatically sets RENDER_EXTERNAL_URL for web services
    external_url = os.environ.get("RENDER_EXTERNAL_URL") or os.environ.get("KEEP_ALIVE_URL")
    
    if not external_url:
        logger.info("No RENDER_EXTERNAL_URL found, skipping keep-alive ping.")
        return
        
    logger.info(f"Starting keep-alive ping to {external_url} every 14 minutes")
    
    while True:
        try:
            # Sleep 14 minutes (Render pauses after 15 minutes of inactivity)
            time.sleep(14 * 60)
            
            logger.info("Sending keep-alive ping to prevent Render pause...")
            req = urllib.request.Request(external_url, headers={'User-Agent': 'KeepAlive/1.0'})
            with urllib.request.urlopen(req, timeout=10) as response:
                logger.info(f"Keep-alive ping successful: {response.status}")
                
        except urllib.error.URLError as e:
            logger.warning(f"Keep-alive ping failed: {e}")
        except Exception as e:
            logger.warning(f"Unexpected error in keep-alive ping: {e}")


def main() -> None:
    """Run the Telegram bot."""
    try:
        logger.info("=" * 60)
        logger.info("Starting Practical File Generator Telegram Bot")
        logger.info("=" * 60)

        # Start health-check server so Render's port scanner is satisfied.
        health_thread = threading.Thread(target=_start_health_server, daemon=True)
        health_thread.start()

        # Start keep-alive thread to prevent Render from sleeping
        keep_alive_thread = threading.Thread(target=_keep_alive, daemon=True)
        keep_alive_thread.start()

        logger.info("Loading configuration...")
        config = Config()

        if not config.validate():
            logger.error("Configuration validation failed!")
            sys.exit(1)

        logger.info("Configuration loaded successfully")

        logger.info("Initializing bot...")
        bot = create_bot(config)
        app = bot.create_app()

        logger.info("Bot initialized successfully")
        logger.info("Bot is ready to accept connections")
        logger.info("-" * 60)

        # python-telegram-bot manages its own event loop; set one explicitly
        # for Python 3.14+ compatibility.
        import asyncio
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        logger.info("Bot is running. Press Ctrl+C to stop.")
        app.run_polling(
            allowed_updates=[
                "message",
                "callback_query",
            ]
        )

    except ConfigError as e:
        logger.error(f"Configuration Error: {e}")
        logger.info("\nPlease set up your .env file:")
        logger.info("   BOT_TOKEN=your_telegram_bot_token")
        logger.info("   GROQ_API_KEY=your_groq_api_key")
        sys.exit(1)

    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
        sys.exit(0)

    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)

    finally:
        logger.info("Bot shutdown complete")
        logger.info("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        sys.exit(0)

