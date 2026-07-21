import re

from rr import logger
from rr.action_args import ActionArgs
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.exceptions import BrowserRestartRequired
from rr.labels import RECTANGLES


def handle_daily_rewards_screen(action_args: ActionArgs):
    config = action_args.config
    web = action_args.web
    state = action_args.state
    session = action_args.session
    storage = action_args.storage
    texts = state.texts
    ws = web.ws

    if state.is_daily_rewards_frozen:
        # ref:[rr\assets\test_images\daily_rewards_2.png]
        if session.rm_daily_rewards.exceeds(7, 60):
            raise BrowserRestartRequired(
                "Bot Stuck on frozen daily rewards screen, restarting..."
            )
        else:
            logger.info("Waiting in frozen daily rewards screen...")
            return False

    # ref:[rr\assets\test_images\daily_rewards_0.png]
    daily_reward_0 = {
        "Play the game every day\nand receive your reward!",
        "Jay\nFragment",
    }
    # ref:[rr\assets\test_images\daily_rewards_1.png]
    daily_reward_1 = re.compile(r"L.g into the game every.*")
    daily_rewards = [
        t
        for t in texts
        if t.value in daily_reward_0 or daily_reward_1.fullmatch(t.value)
    ]
    collect = [t for t in texts if t.value == "Collect"]
    watch = [t for t in texts if t.value == "Watch Ads"]
    if not daily_rewards:
        return False

    if collect:
        # ref [rr\assets\test_images\daily_rewards.png]
        logger.info("Collecting daily rewards...")
        click_on_text(ws, collect)
        return True

    if watch and not config.disable_ads and not storage.ads_disabled():
        logger.info("Watching daily rewards ads...")
        click_on_text(ws, watch)
        return True

    logger.info("Daily rewards not available, pressing back...")
    click_on_rect(ws, RECTANGLES["back_bottom_left"])
    return True
