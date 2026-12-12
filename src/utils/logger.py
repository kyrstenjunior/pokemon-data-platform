import logging
from rich.logging import RichHandler

def get_logger(name: str = "pokemon-pipeline") -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(rich_tracebacks=True, show_path=False)]
    )
    logger = logging.getLogger(name)
    return logger