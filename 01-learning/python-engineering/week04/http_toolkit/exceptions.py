"""http_toolkit 异常体系。"""


class HttpToolkitError(Exception):
    """http_toolkit 所有业务异常的基类。"""


class RetryExhaustedError(HttpToolkitError):
    """可重试错误（网络异常 / 429 / 5xx）在用尽重试次数后仍失败时抛出。"""


class ClientRequestError(HttpToolkitError):
    """不可重试的客户端错误（如 400 / 401 / 403 / 404），立即失败、不浪费重试。"""

    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code


class InvalidResponseError(HttpToolkitError):
    """响应体不是合法 JSON 或结构不符合预期时抛出。"""
