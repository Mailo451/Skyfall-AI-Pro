from loguru import logger
from pathlib import Path

# Create logs directory
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

# Configure logger
logger.remove()

logger.add(
    "logs/forex_ai.log",
    rotation="10 MB",
    retention="30 days",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
)

logger.add(
    lambda msg: print(msg, end=""),
    level="INFO",
    format="{time:HH:mm:ss} | {level} | {message}"
)

if __name__ == "__main__":
    logger.info("ForexAI Logger Started")
    logger.warning("This is a warning")
    logger.error("This is an error")