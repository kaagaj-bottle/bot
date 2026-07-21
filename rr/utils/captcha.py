import httpx

from rr import logger
from rr.events import wait
from rr.exceptions import TwoCaptchaError


def get_captcha_response(key: str):
    logger.info("Solving captcha from 2captcha...")
    res = httpx.post(
        "https://api.2captcha.com/createTask",
        json={
            "clientKey": key,
            "task": {
                "type": "RecaptchaV2TaskProxyless",
                "websiteURL": "https://account.my.games/oauth2/login/",
                "websiteKey": "6LdZVPAjAAAAAGdVWG9hWGIUpP6M5SlUOL0nwT5R",
                "isInvisible": True,
            },
        },
    )
    res.raise_for_status()
    data = res.json()
    if data["errorId"] > 0:
        raise TwoCaptchaError(data)
    task_id = data["taskId"]
    logger.info(f"Task created successfully, id={task_id}")
    while True:
        logger.info("Waiting for 60s...")
        wait(60)
        res = httpx.post(
            "https://api.2captcha.com/getTaskResult",
            json={"clientKey": key, "taskId": task_id},
        )
        res.raise_for_status()
        data = res.json()
        if data["errorId"] > 0:
            raise TwoCaptchaError(data)
        if data["status"] == "ready":
            logger.info("Successfully solved the captcha.")
            return data["solution"]["gRecaptchaResponse"]
        if data["status"] == "processing":
            logger.info("2captcha is still processing the request.")
