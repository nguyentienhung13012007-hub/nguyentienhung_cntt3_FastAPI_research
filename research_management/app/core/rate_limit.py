import time
from collections import defaultdict


# =========================
# CONFIG
# =========================

MAX_LOGIN_ATTEMPTS = 5
BLOCK_TIME = 60  # giây


# Lưu số lần login sai
login_attempts = defaultdict(list)


# Lưu thời điểm bị block
blocked_ips = {}


def is_login_blocked(ip: str) -> bool:
    """
    Kiểm tra IP có đang bị khóa không.
    """

    if ip not in blocked_ips:
        return False

    blocked_until = blocked_ips[ip]

    # Hết thời gian block
    if time.time() >= blocked_until:
        del blocked_ips[ip]
        login_attempts[ip].clear()
        return False

    return True


def record_failed_login(ip: str):
    """
    Ghi nhận một lần login sai.
    """

    now = time.time()

    # Chỉ giữ các lần thử trong khoảng BLOCK_TIME
    login_attempts[ip] = [
        timestamp
        for timestamp in login_attempts[ip]
        if now - timestamp < BLOCK_TIME
    ]

    login_attempts[ip].append(now)

    # Đủ số lần sai → block
    if len(login_attempts[ip]) >= MAX_LOGIN_ATTEMPTS:
        blocked_ips[ip] = now + BLOCK_TIME


def reset_login_attempts(ip: str):
    """
    Login thành công → reset số lần sai.
    """

    login_attempts.pop(ip, None)
    blocked_ips.pop(ip, None)