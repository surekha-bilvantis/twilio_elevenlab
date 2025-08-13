# logger.py
import logging
import os
from logging.handlers import TimedRotatingFileHandler

def setup_logger(
    level: int = logging.INFO,
    log_format: str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    log_file: str = 'logs/app.log',
    backup_count: int = 7
    ) -> logging.Logger:
    """Configures and returns a logger instance for the application."""
    
    os.makedirs('logs', exist_ok=True)
    
    logger = logging.getLogger('app')
    logger.setLevel(level)
    logger.propagate = False
    
    if not logger.handlers:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter(log_format))
        
        rotating_file_handler = TimedRotatingFileHandler(
            log_file, when="midnight", interval=1, backupCount=backup_count, encoding='utf-8'
        )
        rotating_file_handler.setFormatter(logging.Formatter(log_format))

        logger.addHandler(console_handler)
        logger.addHandler(rotating_file_handler)

    return logger