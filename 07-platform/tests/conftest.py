"""确保从仓库任意目录运行 pytest 时都能导入 07-platform/app。"""

from pathlib import Path
import sys

PLATFORM_DIR = str(Path(__file__).resolve().parents[1])
if PLATFORM_DIR not in sys.path:
    sys.path.insert(0, PLATFORM_DIR)
