"""确保从仓库任意目录运行 pytest 时都能正常导入 week02 下的 task_tracker 包。"""

from pathlib import Path
import sys

WEEK02_DIR = str(Path(__file__).resolve().parents[1])
if WEEK02_DIR not in sys.path:
    sys.path.insert(0, WEEK02_DIR)
