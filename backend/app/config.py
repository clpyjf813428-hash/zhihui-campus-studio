"""Runtime configuration loader for ZhiHui Campus Studio.

Loads environment settings from local `.env.local` or the main repository
`C:\\Users\\Administrator\\projects\\zhihui-campus-studio\\.env.local` when present.
Secrets are never logged, serialized to API responses, or written to disk.
"""

from __future__ import annotations

import importlib.util
import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import dotenv_values

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
MAIN_REPO_ENV_PATH = Path(r"C:\Users\Administrator\projects\zhihui-campus-studio\.env.local")
FRONTEND_DIST_DIR = WORKSPACE_ROOT / "frontend" / "dist"
RENDERS_DIR = WORKSPACE_ROOT / "renders"


@dataclass(frozen=True)
class RuntimeLLMConfig:
    base_url: str
    api_key: str
    model: str
    tts_voice: str
    source: str  # "session_header" | "local_env" | "main_repo_env" | "process_env" | "demo_mode"

    @property
    def is_live(self) -> bool:
        return bool(self.api_key.strip() and self.base_url.strip() and self.model.strip())

    def safe_public_dict(self) -> dict[str, str | bool]:
        """Return non-sensitive metadata safe for UI display and compliance reports."""
        return {
            "llm_configured": self.is_live,
            "mode": "live_llm" if self.is_live else "zero_key_demo",
            "source": self.source,
            "base_url": self.base_url if self.is_live else "内置确定性演练引擎（零密钥本地模式）",
            "model": self.model if self.is_live else "zhihui-studio-deterministic-v1",
            "tts_voice": self.tts_voice,
        }


def _read_env_layers() -> tuple[dict[str, str], str]:
    """Read `.env.local` from workspace root or main repo without mutating secrets to disk."""
    local_env = WORKSPACE_ROOT / ".env.local"
    if local_env.is_file():
        vals = {k: (v or "").strip() for k, v in dotenv_values(local_env).items()}
        return vals, "local_env"
    if MAIN_REPO_ENV_PATH.is_file():
        vals = {k: (v or "").strip() for k, v in dotenv_values(MAIN_REPO_ENV_PATH).items()}
        return vals, "main_repo_env"
    return {}, "process_env"


def resolve_llm_config(
    header_base_url: Optional[str] = None,
    header_api_key: Optional[str] = None,
    header_model: Optional[str] = None,
) -> RuntimeLLMConfig:
    """Resolve effective LLM configuration with per-session header override support."""
    file_vals, file_source = _read_env_layers()

    def _pick(key: str, default: str = "") -> str:
        env_val = os.environ.get(key, "").strip()
        if env_val:
            return env_val
        file_val = file_vals.get(key, "").strip()
        if file_val:
            return file_val
        return default

    base_url = _pick("LLM_API_BASE_URL", "https://api.deepseek.com/v1")
    api_key = _pick("LLM_API_KEY", "")
    model = _pick("LLM_MODEL", "deepseek-chat")
    tts_voice = _pick("TTS_VOICE", "zh-CN-YunxiNeural")
    source = file_source if api_key else "demo_mode"

    # Optional per-session UI override (in memory only, never written to disk)
    if header_api_key and header_api_key.strip():
        api_key = header_api_key.strip()
        if header_base_url and header_base_url.strip():
            base_url = header_base_url.strip()
        if header_model and header_model.strip():
            model = header_model.strip()
        source = "session_header"

    return RuntimeLLMConfig(
        base_url=base_url,
        api_key=api_key,
        model=model,
        tts_voice=tts_voice,
        source=source if api_key else "demo_mode",
    )


def get_system_capabilities() -> dict[str, bool]:
    """Inspect local rendering capabilities."""
    return {
        "ffmpeg": shutil.which("ffmpeg") is not None,
        "ffprobe": shutil.which("ffprobe") is not None,
        "resvg": importlib.util.find_spec("resvg_py") is not None,
        "pillow": importlib.util.find_spec("PIL") is not None,
        "edge_tts": importlib.util.find_spec("edge_tts") is not None,
    }
