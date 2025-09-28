import sys
import argparse

from unshortener import read_bot_config
from unshortener.bot import AdminBot

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser("UNshortener admin bot runner")
    parser.add_argument("--config", required=True, help="Bot configuration file path")
    return parser.parse_args()

def main() -> int:
    args = parse_args()

    config = read_bot_config(args.config)

    bot = AdminBot(config)
    bot.build()
    bot.run()

    return 0

if __name__ == "__main__":
    sys.exit(main())