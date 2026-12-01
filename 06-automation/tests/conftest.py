"""确保从仓库任意目录运行 pytest 时都能导入 06-automation/myaiu_auto。"""

from pathlib import Path
import sys

AUTO_DIR = str(Path(__file__).resolve().parents[1])
if AUTO_DIR not in sys.path:
    sys.path.insert(0, AUTO_DIR)
