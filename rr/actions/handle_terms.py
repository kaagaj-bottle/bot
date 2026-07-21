from rr.action_args import ActionArgs
from rr.controls.shortcuts_web import click_on_rect


def handle_terms(action_args: ActionArgs) -> bool:
    web = action_args.web
    state = action_args.state
    if state.terms_accept:
        click_on_rect(web.ws, state.terms_accept)
        return True
    return False
