"""确保从仓库任意目录运行 pytest 时都能正常导入 week03 下的 task_cli 包。"""

from pathlib import Path
import sys

WEEK03_DIR = str(Path(__file__).resolve().parents[1])
if WEEK03_DIR not in sys.path:
    sys.path.insert(0, WEEK03_DIR)
