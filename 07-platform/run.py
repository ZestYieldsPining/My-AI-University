"""My-AI-University 2.0 Web 工作台启动入口。"""

from pathlib import Path
import sys

PLATFORM_DIR = str(Path(__file__).resolve().parent)
if PLATFORM_DIR not in sys.path:
    sys.path.insert(0, PLATFORM_DIR)

from app.config import load_platform_config  # noqa: E402
import uvicorn  # noqa: E402


def main() -> None:
    cfg = load_platform_config()
    print(f"启动 My-AI-University 2.0 工作台: http://127.0.0.1:{cfg.port}")
    uvicorn.run("app.main:app", host="127.0.0.1", port=cfg.port, reload=False)


if __name__ == "__main__":
    main()
