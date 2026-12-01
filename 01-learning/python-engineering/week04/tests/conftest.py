"""确保从仓库任意目录运行 pytest 时都能导入 week04 下的 http_toolkit 包。"""

from pathlib import Path
import sys

WEEK04_DIR = str(Path(__file__).resolve().parents[1])
if WEEK04_DIR not in sys.path:
    sys.path.insert(0, WEEK04_DIR)
