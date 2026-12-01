"""Web 平台配置加载器：优先读取系统环境变量，其次读取 07-platform/.env。"""

from collections.abc import Mapping
from dataclasses import dataclass
import os
from pathlib import Path


def _parse_dotenv(env_path: Path) -> dict[str, str]:
    if not env_path.is_file():
        return {}
    result: dict[str, str] = {}
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, raw_val = line.split("=", 1)
        key = key.strip()
        val = raw_val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in {"'", '"'}:
            val = val[1:-1]
        if key:
            result[key] = val
    return result


@dataclass(frozen=True)
class PlatformConfig:
    """平台运行配置（不可变）。"""

    repo_root: Path
    port: int = 8000
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"

    @property
    def llm_enabled(self) -> bool:
        return bool(self.llm_api_key.strip())


def load_platform_config(
    *,
    repo_root: Path | None = None,
    env_file: Path | None = None,
    environ: Mapping[str, str] | None = None,
) -> PlatformConfig:
    """加载平台运行配置。"""
    resolved_root = (repo_root or Path(__file__).resolve().parents[2]).resolve()
    target_env_file = env_file or (Path(__file__).resolve().parents[1] / ".env")
    dotenv = _parse_dotenv(target_env_file)
    sys_env = os.environ if environ is None else environ

    def get_val(key: str, default: str = "") -> str:
        if key in sys_env and sys_env[key].strip():
            return sys_env[key].strip()
        if key in dotenv and dotenv[key].strip():
            return dotenv[key].strip()
        return default

    raw_port = get_val("MYAIU_PORT", "8000")
    try:
        port = int(raw_port)
    except ValueError:
        port = 8000

    base_url = get_val("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    return PlatformConfig(
        repo_root=resolved_root,
        port=port,
        llm_api_key=get_val("LLM_API_KEY", ""),
        llm_base_url=base_url,
        llm_model=get_val("LLM_MODEL", "gpt-4o-mini"),
    )
