"""task_tracker 自定义异常体系。

工程原则：
- 定义一个领域基类异常（TaskTrackerError），方便调用方按需统一捕获或精细捕获子类异常。
"""


class TaskTrackerError(Exception):
    """task_tracker 包所有业务异常的基类。"""


class InvalidDirectoryError(TaskTrackerError):
    """目标扫描目录不存在或不是目录时抛出。"""


class InvalidTaskFileError(TaskTrackerError):
    """目标任务文件不存在、不是有效 Markdown 文件或无法以 UTF-8 解码时抛出。"""
