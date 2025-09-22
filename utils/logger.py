import logging
from config import config
from colorama import init, Fore, Style

init(autoreset=True)  # 自动重置颜色

class Logger:
    COLOR_MAP = {
        "DEBUG": Fore.CYAN,
        "INFO": Fore.GREEN,
        "WARNING": Fore.YELLOW,
        "ERROR": Fore.RED,
        "CRITICAL": Fore.MAGENTA + Style.BRIGHT,
    }

    def __init__(self, name: str = __name__):
        log_level_str = config.config.get("log_level", "DEBUG").upper()
        self.log_level = getattr(logging, log_level_str, logging.DEBUG)

        self.logger = logging.getLogger(name)
        self.logger.setLevel(self.log_level)

        # 避免重复添加 handler
        if not self.logger.handlers:
            self._set_handler()

    def _set_handler(self):
        console_handler = logging.StreamHandler()
        console_handler.setLevel(self.log_level)

        console_handler.setFormatter(self.ColoredFormatter())

        self.logger.addHandler(console_handler)

    class ColoredFormatter(logging.Formatter):
        def format(self, record):
            color = Logger.COLOR_MAP.get(record.levelname, "")
            message = super().format(record)
            return f"{color}{message}{Style.RESET_ALL}"

        def __init__(self):
            super().__init__(
                fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S"
            )

    def get_logger(self):
        return self.logger
