import re
from typing import List

from rr import logger
from rr.action_args import ActionArgs
from rr.controls.shortcuts_web import click_on_rect, click_on_text
from rr.labels import RECTANGLES
from rr.vision.types import Text

# bot should press click on text when it sees these texts
CLICK_ON_TEXT_PATTERNS = [
    (["Equip", "your", "hero!", "Collect"], "Collect"),
    (["Attention!", "Watch"], "Watch"),
    (["Attention!", "Watch Ads"], "Watch Ads"),
    (["Attention!", "Continue"], "Continue"),
    (["Attention!", "Restart"], "Restart"),
    # in this case, there is a screen with an option
    # to watch an ad for an increased reward
    # but watch ad is buggy, so we click on common
    # check rr/assets/test_images/increaed_reward0.png
    ([r"Bonus for\s+ads", "Increased", "reward"], r"Bonus for\s+ads"),
    (["Increased", "reward", "Bonus"], "Bonus"),
    (["Increased", "reward", "Collect"], "Collect"),
    (["Increased", "reward", "Common"], "Common"),
    ([r"Support Chest.*", "Watch Ads"], "Watch Ads"),
    ([r"Support Chest.*", "Continue"], "Continue"),
    ([r"Victory Chest.*", "Watch Ads"], "Watch Ads"),
    ([r"Victory Chest.*", "Continue"], "Continue"),
    ([".ew version", "Later"], "Later"),
    (["Info", "Got it"], "Got it"),
    ([r"End of ga(m|rn|mn)e", r"Got( |)it"], r"Got( |)it"),
    (["Tell your clan!", "Share"], "Share"),
    (["Clan", "Chat", "Collect"], "Collect"),
    (["[QO]uests", "Gifts", "Collect"], "Collect"),
    (["More", "cores!", "Collect"], "Collect"),
    (["Challenge of Seven", "Continue"], "Continue"),
    (["Challenge of Seven", "Collect"], "Collect"),
    (["Play", "Rush Royale ID"], "Rush Royale ID"),
    (["seepit"], "seepit"),  # Accept is detected as seepit
    (["Update resources", "Retry"], "Retry"),
    (["Clown Epic Card", "Collect"], "Collect"),
    (["Select a Faction Core", "Collect reward"], "Collect reward"),
    (["Play", "Connect your account to"], "Play"),
    ([r"Quests completed: \d+", "Continue"], "Continue"),
    (["Dungeons are unlocked!", "Got"], "Got"),
    (["Open immediately"], "Open immediately"),
    ([r".*Damage.*", r".*C..ldown.*"], r".*Damage.*"),
    ([r".*Attack.*", r".*C..ldown.*"], r".*Attack.*"),
    ([r"[M|N]ew!", r".*C..ldown.*"], r".*C..ldown.*"),
    ([r"Press to continue..."], r"Press to continue..."),
    (["Press to continue."], "Press to continue."),
    ([r"Press ta continue..."], r"Press ta continue..."),
    ([r"Customize pr[o|e]file", r"C.ntinue"], r"C.ntinue"),
    (["Card", "Got it"], "Got it"),
    (["Distribute", "Ability Points.*"], "Distribute"),
    (["Quests completed", "Continue"], "Continue"),
    (["Group", "Continue"], "Continue"),
    (["Your clan", "taken", "Close"], "Close"),
    (["Event Rewards", "Collect"], "Collect"),
    (["leaders", "to the", "make", "didn't", "You", "Close"], "Close"),
    (["Legendarity", "Critical damage"], "Legendarity"),
]


# bot should press back when it sees these texts
PRESS_BACK_PATTERNS = [
    ["Rush TV.+"],
    ["The event has started!"],
    ["Get a hero of the week for tokens"],
    # some texts words are detected as multiple words
    ["crystals!"],  # text is Magic crystals!
    ["Pack!"],  # text is Progress Pack!
    ["hero!"],  # text is New hero!
    ["More", "fragments!"],
    ["More", "cores!"],
    ["Notifications", r"Late.*"],
    ["Friends", "Invite"],
    ["Facebook", "Discord", "Youtube"],
    ["Not really", "Yes"],
    ["Attention!", "Stay"],
    ["Apprentice Chest"],
    [r"You will get a legendary item for\s*10 friends.*"],
    ["Faction", "Blessing!", "Close"],
    ["Faction", "Close"],
    ["Faction leaderboard", r"Faction b..st", "Unit", "bonuses"],
    [r"Faction b..st", "Pantheon"],
    [r"bonuses", "Unit", "Unit leaderboard"],
    [r".*Festive Boost.*", r".*Daily Boost.*", r"Boost replaced in"],
    ["Bosses killed with", "faction", "units"],
    ["Unique Offer!"],
    ["Mining Operations"],
    ["Connect", "Connect!"],
    [r"Earn coins for various activities.+"],
    ["Great", "Deal!"],
    ["Tell your clanmates about your success!"],
    ["New video"],
    ["New update"],
    ["Mew update"],
    ["Heroic", "Offer!"],
    # Hero can be detecte as Here
    [r"Activation interval.*", r"H... C..ldown.*"],
    ["Floor’s Treasure", "Got it"],
    ["Random fragment", "Got it"],
    ["Gold", "Got it"],
    ["Epic cards", "Got it"],
    ["Rare cards", "Got it"],
    ["Accumulative", "promotion!"],
    ["Amazing!"],
    ["Defeat ghosts and werewolves!.+"],
    ["Invitation reward", "Training battles"],
    ["New season"],
    ["Mew season"],
    ["Northern", "Feast"],
    ["Wizard Chest", "Details"],
    ["Frosty", "Deal!"],
    ["[QO]uests", "Gifts"],
    ["Clans are available!"],
    ["Attention!", "Yes"],  # used items in inventory
    ["Attention!", "Got it"],
    ["Challenge of Seven", "Go"],
    ["Challenge of Seven", "Got it"],
    ["The", "season", "has", "ended!"],
    ["Clown Epic Card"],
    ["Activate Thunder Pass"],
    ["Wait for the contest to finish"],
    [".+battles faster than any.+"],
    ["Are all the gifts claimed already?.+"],
    ["Rush", "for Glory"],  # Rush for Glory Event
    [r"Play in the new Shard Hunting.*", "rewards!"],
    ["Total trophies received", "Group", "Region"],
    ["Critical damage", "Critical Damage"],
    ["Phantom", "Max. damage to the Phantom"],
    ["Clans", "Best clans by trophies"],
    ["Collection Cards", r"Festive [C|G]ard P[a|u]ck"],
    ["Collection Cards", r"Premium [C|G]ard P[a|u]ck"],
    ["Collection Cards", r"Exclusive [C|G]ard P[a|u]ck"],
    [r"Magic [OD]ust", "Gold"],
    [r"Golden Owl", "Gold"],
    ["Magic Orb", "Gold"],
    ["Artifacts", "Spells"],
]


def get_is_all_patterns(texts: List[Text], patterns: List[str]) -> list[list[Text]]:
    """
    Only returns True if all texts in patterns are found in texts
    """
    output: list[list[Text]] = []
    for pattern in patterns:
        matched = [
            t
            for t in texts
            # remove new lines
            if re.fullmatch(pattern, t.value.replace("\n", " "))
        ]
        if matched == []:
            return []
        output.append(matched)
    return output


def handle_overlay_screen(action_args: ActionArgs):
    web = action_args.web
    config = action_args.config
    state = action_args.state
    storage = action_args.storage
    ws = web.ws
    # NOTE: this must be before press back patterns
    for patterns, target in CLICK_ON_TEXT_PATTERNS:
        if (config.disable_ads or storage.ads_disabled()) and target in [
            "Watch",
            "Watch Ads",
            r"Bonus for\s+ads",
            "Bonus",
        ]:
            continue
        if get_is_all_patterns(state.texts, patterns):
            target = [
                t
                for t in state.texts
                if re.fullmatch(target, t.value.replace("\n", " "))
            ]
            if target:
                logger.info(f"{patterns} pattern found. Pressing {target[0].value}...")
                click_on_text(ws, target)
                return True

    for patterns in PRESS_BACK_PATTERNS:
        if get_is_all_patterns(state.texts, patterns):
            logger.info(f"{patterns} pattern found. Pressing back...")
            click_on_rect(ws, RECTANGLES["back_bottom_left"])
            # do not return here — if it's a modal, it will be handled down

    # Close all modals
    if state.get_is_modal():
        logger.info("Closing modal...")
        click_on_rect(ws, state.close_buttons[-1][0])
        return True

    # this is a special case to handle
    # gold tresure map screen, in this screen
    # there is only one text visible that is "Co-Op"
    # check rr/assets/test_images/gold_treasure_map.png
    if len(state.texts) == 1 and state.texts[0].value == "Co-Op":
        click_on_text(ws, state.texts)
        return True
    return False
