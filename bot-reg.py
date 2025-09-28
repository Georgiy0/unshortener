import sys
import argparse

from random import choice

from unshortener import read_bot_config
from unshortener.bot import AdminBot

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser("UNshortener admin bot user registration code generator")
    parser.add_argument("--config", required=True, help="Config file path")
    parser.add_argument("--alias", required=True, help="User alias")
    return parser.parse_args()

def main() -> int:
    args = parse_args()

    config = read_bot_config(args.config)

    bot = AdminBot(config)
    bot.initdb()

    code = ''.join([choice("abcdef0123456789") for _ in range(64)])

    bot.add_reg_code(code, args.alias)

    print(f"[+] Registration code: {code}")

    return 0

if __name__ == "__main__":
    sys.exit(main())