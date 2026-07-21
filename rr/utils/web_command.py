import json
import socket

from websocket import (
    WebSocket,
    WebSocketConnectionClosedException,
    WebSocketTimeoutException,
)

from rr.actions.exceptions import RRActionError

_cmd_id = 1


def send_command_web(
    ws: WebSocket,
    method: str,
    params: dict[str, str | int | float],
    timeout: float = 60.0,
):
    global _cmd_id
    message = {"id": _cmd_id, "method": method, "params": params or {}}
    _cmd_id += 1
    # first try sending the command
    try:
        ws.send(json.dumps(message))
    except ConnectionResetError as e:
        raise WebSocketConnectionClosedException(
            f"WebSocket connection lost: {e}"
        ) from e
    except Exception as e:
        raise RRActionError(f"Failed to send CDP command: {e}") from e

    # set new timeout
    # noticed that whenever browser is frozen
    # ws waits forever, this mean ws waiting forever can be
    # taken a effect for browser being frozen
    # so whenever timeout exception is raised by websocket
    # browser will be restarted

    old_timeout = ws.gettimeout()
    ws.settimeout(timeout)

    try:
        response = json.loads(ws.recv())
    except (WebSocketTimeoutException, socket.timeout) as e:
        raise WebSocketTimeoutException(
            f"CDP command timed out after {timeout} seconds"
        ) from e
    except ConnectionResetError as e:
        raise WebSocketConnectionClosedException(
            f"WebSocket connection lost while receiving: {e}"
        ) from e
    finally:
        ws.settimeout(old_timeout)

    if "error" in response:
        raise RRActionError(f"CDP command failed: {response} ")

    return response.get("result", {})
