from typing import Any


def success_response(
    data: Any = None,
    message: str = "Success"
):
    return {
        "success": True,
        "message": message,
        "data": data
    }


def error_response(
    status_code: int,
    message: str,
    detail: Any = None
):
    return {
        "success": False,
        "status_code": status_code,
        "message": message,
        "detail": detail
    }