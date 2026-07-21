import re

from rr import logger
from rr.action_args import ActionArgs


def handle_loading_screen(action_args: ActionArgs):
    web = action_args.web
    state = action_args.state
    session = action_args.session
    texts = state.texts

    loading = [t for t in texts if re.fullmatch(r".*Loading", t.value)]
    if loading:
        # restart app if loading screen appears continuously for 3 minutes
        # checked every 2 seconds
        if session.rm_loading.exceeds(threshold=40, interval=180):
            logger.info("Loading for way too long. Restarting rush royale...")
            web.launch_game()
            return True
