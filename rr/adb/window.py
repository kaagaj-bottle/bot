from playwright.sync_api import TimeoutError

from rr import logger
from rr.web import Web


def get_window_type_web(web: Web):
    page = web.page_()
    ads = page.locator("iframe#ads_frame")
    try:
        ads.first.wait_for(timeout=1500)
        if ads.count() > 0:
            return "ad"
    except TimeoutError:
        return ""
    except Exception as e:
        logger.error(f"get_window_type_web failed: {e}")
        return ""
    return ""
