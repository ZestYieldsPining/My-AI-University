"""带超时、指数退避重试与日志的 JSON HTTP 客户端。

核心工程规则：
1. 所有请求必须设置超时（httpx 默认虽有 5 秒，但显式声明是工程规范）。
2. 只重试“可能自愈”的错误：网络异常、超时、429 限流、5xx 服务端错误。
3. 4xx 客户端错误立即失败——重试一个 404 永远不会成功，只会浪费时间和配额。
4. 退避等待使用可注入的 sleep 函数，单元测试中无需真的等待。
"""

from collections.abc import Callable
from dataclasses import dataclass
import logging
from typing import Any

import httpx

from .exceptions import ClientRequestError, InvalidResponseError, RetryExhaustedError

RETRYABLE_STATUS_CODES: frozenset[int] = frozenset({429, 500, 502, 503, 504})
DEFAULT_USER_AGENT = "My-AI-University-http-toolkit/0.1"


@dataclass(frozen=True)
class RetryPolicy:
    """重试策略（不可变）。"""

    max_attempts: int = 3
    backoff_base: float = 0.5
    backoff_max: float = 8.0

    def __post_init__(self) -> None:
        if self.max_attempts < 1:
            raise ValueError("max_attempts 至少为 1")
        if self.backoff_base < 0 or self.backoff_max < 0:
            raise ValueError("退避时间不能为负数")

    def delay_for(self, attempt: int) -> float:
        """第 attempt 次失败后的等待秒数：base * 2^(attempt-1)，并封顶 backoff_max。"""
        return min(self.backoff_base * (2 ** (attempt - 1)), self.backoff_max)


class JsonHttpClient:
    """面向 JSON API 的同步 HTTP 客户端，内置超时、重试与日志。

    支持 with 语句，确保底层连接池被正确关闭。
    """

    def __init__(
        self,
        *,
        base_url: str = "",
        timeout: float = 10.0,
        retry_policy: RetryPolicy | None = None,
        headers: dict[str, str] | None = None,
        transport: httpx.BaseTransport | None = None,
        sleep_func: Callable[[float], None] | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        merged_headers = {"User-Agent": DEFAULT_USER_AGENT, "Accept": "application/json"}
        if headers:
            merged_headers.update(headers)

        self.retry_policy = retry_policy or RetryPolicy()
        self._sleep = sleep_func or _default_sleep
        self._logger = logger or logging.getLogger("myaiu.http_toolkit")
        self._client = httpx.Client(
            base_url=base_url,
            timeout=timeout,
            headers=merged_headers,
            transport=transport,
        )

    def __enter__(self) -> "JsonHttpClient":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    def close(self) -> None:
        self._client.close()

    def get_json(self, url: str, *, params: dict[str, Any] | None = None) -> Any:
        """GET 请求并解析 JSON；可重试错误按策略指数退避重试。"""
        policy = self.retry_policy
        last_error: str = ""

        for attempt in range(1, policy.max_attempts + 1):
            try:
                response = self._client.get(url, params=params)
            except httpx.TransportError as exc:  # 包含超时、连接失败等网络层异常
                last_error = f"{type(exc).__name__}: {exc}"
                self._logger.warning(
                    "第 %d/%d 次请求网络异常: %s", attempt, policy.max_attempts, last_error
                )
            else:
                status = response.status_code
                if status in RETRYABLE_STATUS_CODES:
                    last_error = f"HTTP {status}"
                    self._logger.warning(
                        "第 %d/%d 次请求返回可重试状态码 %d",
                        attempt,
                        policy.max_attempts,
                        status,
                    )
                elif 400 <= status < 500:
                    raise ClientRequestError(
                        status, f"客户端错误 HTTP {status}，不进行重试: {response.request.url}"
                    )
                else:
                    response.raise_for_status()  # 兜底处理其他非 2xx 异常状态
                    self._logger.info("请求成功 HTTP %d: %s", status, response.request.url)
                    try:
                        return response.json()
                    except ValueError as exc:
                        raise InvalidResponseError(
                            f"响应不是合法 JSON: {response.request.url}"
                        ) from exc

            if attempt < policy.max_attempts:
                delay = policy.delay_for(attempt)
                self._logger.info("等待 %.2f 秒后重试", delay)
                self._sleep(delay)

        raise RetryExhaustedError(
            f"已重试 {policy.max_attempts} 次仍失败，最后错误: {last_error}"
        )


def _default_sleep(seconds: float) -> None:
    import time

    time.sleep(seconds)
