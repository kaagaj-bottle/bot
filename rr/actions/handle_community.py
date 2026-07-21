import time

from rr import logger
from rr.action_args import ActionArgs
from rr.constants import COLLECT_BUTTON_COLOR, WHITE
from rr.controls.shortcuts_web import (
    click_on_rect,
    click_on_text,
    click_on_text_with_color,
)
from rr.labels import RECTANGLES
from rr.vision.texts import get_text_has_color


def handle_community_rewards(action_args: ActionArgs) -> bool:
    web = action_args.web
    config = action_args.config
    state = action_args.state
    ws = web.ws
    texts = state.texts
    img = state.img
    page = web.page_()

    # if there is notification in comminity in menu, open it
    community = [t for t in texts if t.value == "Community"]
    if state.community_notifs and community and not config.disable_rewards:
        logger.info("Opening Community tasks...")
        click_on_rect(ws, RECTANGLES["community_notification_badge"])
        return True

    community_screen = [t for t in texts if t.value == "our community!"]
    if not community_screen:
        return False

    rewards = [t for t in texts if t.value == "Collect"]
    if rewards and get_text_has_color(
        state.img,
        rewards[0],
        COLLECT_BUTTON_COLOR,
    ):
        # collect community reward
        logger.info("Collecting community reward...")
        click_on_text(ws, rewards)
        time.sleep(2)
        return True

    # if subscribe task is available, press it
    # ref [rr/assets/test_images/community.png]
    subscribe = [t for t in texts if t.value == "Subscribe"]
    if subscribe:
        # clicking on subscribe will create a new tab
        # close that tab before returning
        logger.info("Subscribing to community rewards...")
        with page.context.expect_page() as new_ws_info:
            click_on_text_with_color(ws, subscribe, img, WHITE)
        logger.info("Pressing back, without going to browser...")
        new_ws = new_ws_info.value
        time.sleep(2)
        if new_ws:
            logger.info("Closing new ws...")
            new_ws.close()
        return True

    logger.info("No rewards in community.Pressing back...")
    click_on_rect(ws, state.close_buttons[0][0])
    return False
