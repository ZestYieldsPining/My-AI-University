"""http_toolkit 单元测试：使用 httpx.MockTransport 模拟服务端，全程不访问真实网络。"""

from collections.abc import Callable

from http_toolkit import (
    ClientRequestError,
    InvalidResponseError,
    JsonHttpClient,
    RepoSummary,
    RetryExhaustedError,
    RetryPolicy,
    build_auth_headers,
    fetch_repo_summary,
)
import httpx
import pytest

Handler = Callable[[httpx.Request], httpx.Response]


def make_client(handler: Handler, sleeps: list[float], max_attempts: int = 3) -> JsonHttpClient:
    return JsonHttpClient(
        base_url="https://api.example.com",
        retry_policy=RetryPolicy(max_attempts=max_attempts, backoff_base=0.5),
        transport=httpx.MockTransport(handler),
        sleep_func=sleeps.append,  # 记录退避时长而不真正等待
    )


def test_retry_policy_exponential_backoff_with_cap() -> None:
    policy = RetryPolicy(max_attempts=5, backoff_base=1.0, backoff_max=3.0)
    assert [policy.delay_for(i) for i in range(1, 5)] == [1.0, 2.0, 3.0, 3.0]
    with pytest.raises(ValueError):
        RetryPolicy(max_attempts=0)


def test_retries_on_503_then_succeeds() -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] < 3:
            return httpx.Response(503)
        return httpx.Response(200, json={"ok": True})

    sleeps: list[float] = []
    with make_client(handler, sleeps) as client:
        assert client.get_json("/status") == {"ok": True}
    assert calls["n"] == 3
    assert sleeps == [0.5, 1.0]  # 指数退避


def test_retries_on_timeout_then_exhausted() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("模拟读取超时", request=request)

    sleeps: list[float] = []
    with (
        make_client(handler, sleeps) as client,
        pytest.raises(RetryExhaustedError, match="ReadTimeout"),
    ):
        client.get_json("/slow")
    assert len(sleeps) == 2  # 3 次尝试之间等待 2 次，最后一次失败后不再等待


def test_does_not_retry_on_404() -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(404, json={"message": "Not Found"})

    sleeps: list[float] = []
    with make_client(handler, sleeps) as client, pytest.raises(ClientRequestError) as exc_info:
        client.get_json("/missing")
    assert exc_info.value.status_code == 404
    assert calls["n"] == 1
    assert sleeps == []


def test_invalid_json_raises() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="<html>not json</html>")

    with (
        make_client(handler, []) as client,
        pytest.raises(InvalidResponseError, match="不是合法 JSON"),
    ):
        client.get_json("/html")


def test_fetch_repo_summary_parses_github_payload() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/repos/fastapi/fastapi"
        assert request.headers["User-Agent"].startswith("My-AI-University")
        return httpx.Response(
            200,
            json={
                "full_name": "fastapi/fastapi",
                "description": None,
                "language": "Python",
                "stargazers_count": 90000,
                "forks_count": 7000,
                "open_issues_count": 100,
                "html_url": "https://github.com/fastapi/fastapi",
            },
        )

    with make_client(handler, []) as client:
        summary = fetch_repo_summary(client, "fastapi", "fastapi")
    assert summary.stars == 90000
    assert summary.description == "（无描述）"
    assert "Stars: 90,000" in summary.render_text()

    with pytest.raises(InvalidResponseError, match="缺少必要字段"):
        RepoSummary.from_api({"full_name": "x/y"})


def test_auth_header_only_from_env() -> None:
    assert build_auth_headers({}) == {}
    assert build_auth_headers({"GITHUB_TOKEN": "  abc  "}) == {"Authorization": "Bearer abc"}
