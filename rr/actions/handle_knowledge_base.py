import re

from rr import logger
from rr.action_args import ActionArgs
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.events import EXIT_EVENT
from rr.labels import RECTANGLES


def handle_knowledge_base(action_args: ActionArgs) -> bool:
    web = action_args.web
    config = action_args.config
    state = action_args.state
    texts = state.texts
    ws = web.ws
    right_arrow = state.right_arrows

    knowledge_base_badge = [t for t in texts if t.value == "Knowledge Base"]
    # if there is notification in knowledge base in menu, open it
    if (
        state.knowledge_base_notifs
        and knowledge_base_badge
        and not config.disable_rewards
    ):
        logger.info("Opening knowledge base...")
        click_on_rect(ws, RECTANGLES["knowledge_base_notification_badge"])
        return True

    knowledge_base = [
        t for t in texts if re.search(r"Only new quests are shown here", t.value)
    ]
    # if we are in knowledge screen and have new knowledge, open first knowledge
    # ref [rr/assets/test_images/knowledge1.png]
    if state.new_knowledge and knowledge_base:
        logger.info("Opening new knowledges...")
        click_on_rect(ws, RECTANGLES["first_knowledge"])
        return True

    collect_reward = [t for t in texts if t.value == "Collect reward"]
    got_it = [t for t in texts if t.value == "Got it"]
    # if there is no more new knowledge available, return
    if not state.more_knowledge and right_arrow and (collect_reward or got_it):
        logger.info("No more new knowledge available.Pressing back..")
        click_on_rect(ws, state.close_buttons[0][0])
        return True

    # if there is a right arrow, it means that we are in knowledge base
    # ref [rr/assets/test_images/knowledge0.png]
    # if there is only one knowledge there willnot be right arrow
    # ref [rr/assets/test_images/knowledge2.png]
    if (state.more_knowledge or right_arrow) and collect_reward:
        logger.info("Collecting reward...")
        click_on_text(ws, collect_reward)
        EXIT_EVENT.wait(0.3)
        click_on_text(ws, collect_reward)
        EXIT_EVENT.wait(0.3)
        click_on_text(ws, collect_reward)
        return True
    if right_arrow and got_it:
        logger.info("Navigating to next reward...")
        click_on_rect(ws, right_arrow[0][0])
        return True

    knowledge_base = [t for t in texts if t.value == "Basics"]
    if knowledge_base and not state.new_knowledge:
        logger.info("Exiting knowledge base...")
        click_on_rect(ws, RECTANGLES["back_bottom_left"])
        return True

    return False
