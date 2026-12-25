import sys

from proper.PakKeyFinder import PakKeyFinder
from utils import key_to_hex

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("python main.py <game exe> [game title]")
        sys.exit(1)

    exe_path = sys.argv[1]
    game_name = sys.argv[2] if len(sys.argv) > 2 else None

    try:
        game, keys = PakKeyFinder(exe_path).find_keys(game_name)
    except ValueError as e:
        print(e)
        sys.exit(1)

    print(game.TITLE)
    for key in keys:
        print(key_to_hex(key))
