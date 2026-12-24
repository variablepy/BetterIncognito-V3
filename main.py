import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.ui.interface import BetterIncognitoInterface

if __name__ == "__main__":
    interface = BetterIncognitoInterface()
    interface.start()
