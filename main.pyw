import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.update.native import ensure_luau

if __name__ == "__main__":
    ensure_luau()
    from src.ui.interface import BetterIncognitoInterface

    interface = BetterIncognitoInterface()
    interface.start()
