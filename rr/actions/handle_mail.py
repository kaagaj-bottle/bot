from rr import logger
from rr.action_args import ActionArgs
from rr.controls.shortcuts_web import click_on_rect, click_on_text


def handle_mail(action_args: ActionArgs):
    web = action_args.web
    state = action_args.state
    ws = web.ws
    if not state.get_is_mail_modal():
        return False
    if state.get_is_text("Mail"):
        if state.mail_badges:
            logger.info("Opening mail message...")
            click_on_rect(ws, state.mail_badges[0][0])
            return True
        else:
            logger.info("No new messages. Closing mail...")
            click_on_rect(ws, state.close_buttons[0][0])
            return True

    get = [t for t in state.texts if t.value == "Get"]
    if get:
        logger.info("Redeeming mail rewards...")
        click_on_text(ws, get)
        return True
    delete = [t for t in state.texts if t.value == "Delete"]
    if delete:
        logger.info("Closing mail message...")
        click_on_rect(ws, state.close_buttons[0][0])
        return True
    return True
