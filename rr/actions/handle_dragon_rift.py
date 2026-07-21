from rr import logger
from rr.action_args import ActionArgs
from rr.constants import COLLECT_BUTTON_COLOR
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.labels import RECTANGLES
from rr.vision.texts import get_text_has_color


def handle_dragon_rift(action_args: ActionArgs):
    state = action_args.state
    ws = action_args.web.ws
    texts = state.texts
    img = state.img

    reward = state.get_is_text("2500")
    fight = [
        t
        for t in texts
        if t.value == "Fight!"
        and get_text_has_color(img, t, COLLECT_BUTTON_COLOR, threshold=5)
    ]
    if reward and fight and state.get_is_modal():
        # [ref: rr\assets\test_images\dragon2.png ]
        logger.info("Starting dragon rift fight...")
        click_on_text(ws, fight)
        return True

    if not state.is_dragon_rift:
        return False

    if state.is_wing_avail:
        if state.rift_level:
            logger.info("Playing lower levels..")
            click_on_rect(ws, state.rift_level[0][0])
            return True
        else:
            logger.info("Playing 3rd level...")
            click_on_rect(ws, RECTANGLES["rift_3"])
            return True
    else:
        logger.info("Wings not available, pressing back...")
        click_on_rect(ws, RECTANGLES["back_bottom_left"])
        return True
