from collections import Counter
from functools import partial

from rr.constants import COPY_UNITS
from rr.vision.connected_units import get_connected_units
from rr.vision.types import Unit


def get_chain_score(chain: list[list[Unit]]):
    """
    This score is based on sum of unit groups in a chain
    The score of a group increases exponentially with
    the number of units in that group
    """
    return sum([len(g) ** 2 for g in chain])


def get_switched_units(merge: tuple[Unit, Unit], units: list[Unit]):
    """
    This function switches the position of two units based on a merge
    """
    u1, u2 = merge
    switched = units.copy()
    i1, i2 = switched.index(u1), switched.index(u2)
    switched[i2], switched[i1] = (switched[i1], switched[i2])
    return switched


def get_is_switch_good(merge: tuple[Unit, Unit], units: list[Unit], choices: list[str]):
    """
    This functions returns True if the switch increases the chain score
    """
    intial_units = units
    initial_chain = get_connected_units(intial_units, choices)
    initial_score = get_chain_score(initial_chain)

    switched_units = get_switched_units(merge, units)
    switched_chain = get_connected_units(switched_units, choices)
    switched_score = get_chain_score(switched_chain)
    return switched_score > initial_score


def get_is_unit_connected(units: list[Unit], choices: list[str], unit: Unit):
    chain = get_connected_units(units, choices)
    for group in chain:
        for u in group:
            if u == unit:
                return True
    return False


def get_tentative_units_removed(merge: tuple[Unit, Unit]) -> list[Unit]:
    """
    This function return which merged units would be removed if
    we went through with the merge
    """
    u1, u2 = merge
    if u1.value == u2.value:
        return [u1, u2]
    # switch, both units are not removed
    if u1.value == "portal_keeper" and u2.value != "portal_keeper":
        return []
    # rank up
    if u1.value == "dryad" and u2.value != "dryad":
        return [u1]
    if u1.value == "magic_drum" and u2.value != "magic_drum":
        return [u1]
    if u1.value == "gift" and u2.value != "gift":
        return [u1]
    # copy
    if u1.value == "harlequin" and u2.value != "harlequin":
        return [u1]
    if u1.value == "clown" and u2.value != "clown":
        return [u1]
    # when using mime, both units are removed
    if u1.value == "mime" and u2.value != "mime":
        return [u1, u2]
    if u1.value != "mime" and u2.value == "mime":
        return [u1, u2]
    raise NotImplementedError(f"Merge {u1.value} -> {u2.value} is not implemented.")


def get_merge_priority(
    merge: tuple[Unit, Unit],
    all_units: list[Unit],
    ideal_count: dict[str, int],
    phase: int = 1,
) -> tuple[int, int, int]:
    """
    Returns the priority of a merge,
    higher value = higher priority

    Return value is (priority, -ideal_count, -rank)

    If priority is the equal, it merges low "ideal count" units first
    If ideal count is equal, it merges low rank units first
    """
    # check if high archanist deck
    high_archanist = len([u for u in all_units if u.variant == "high_archanist"])
    high_archanist_deck = high_archanist > 0

    # initialize variables
    # NOTE: crystalmancer abbreviation is crystal
    u1, u2 = merge
    # ignore ice units completely in merge logic — never merge or remove them
    # they will automatically be removed when some units are merged around them
    # appears on dragon rift
    # [ref: rr\assets\units\ice\base0.png]
    if u1.value == "ice" or u2.value == "ice":
        return 0, 0, 0
    dps_units = [u for u, c in ideal_count.items() if c >= 2]
    crystals = [u for u in merge if u.value == "crystalmancer"]
    non_empty_units = [u for u in all_units if u.value != "empty"]
    is_board_full = len(non_empty_units) == 15
    unit_value = max(ideal_count[u1.value], ideal_count[u2.value])
    rank = u1.rank

    # unit counts
    priestess = len([u for u in merge if u.value == "priestess"])
    mime = len([u for u in merge if u.value == "mime"])
    shaman = len([u for u in merge if u.value == "shaman"])
    witch = len([u for u in merge if u.value == "witch"])
    summoner = len([u for u in merge if u.value == "summoner"])
    dryad = len(
        [
            u
            for u in merge
            if u.value == "dryad" or u.value == "magic_drum" or u.value == "gift"
        ]
    )
    base_crystal = len([u for u in crystals if u.variant == "base"])
    high_crystal = len([u for u in crystals if u.variant == "high_archanist"])
    with_crystal = len([u for u in crystals if u.variant == "with_crystal"])
    demons = sum(u.rank for u in all_units if u.value == "demon_hunter")

    # check if unit is on board or not
    dryad_on_board = len(
        [
            u
            for u in all_units
            if u.value == "dryad" or u.value == "magic_drum" or u.value == "gift"
        ]
    )
    hunters_on_board = [u.rank for u in all_units if u.value == "hunter"]

    # rank of units on board
    lowest_hunter_rank = min(hunters_on_board) if hunters_on_board else None

    # LOGIC #1
    # Copy high rank demon hunters
    #
    # Demon hunters get a buff at 40 merge rank, so copying high rank demon
    # hunter is usually worth it
    if rank >= 3 and u1.value == "harlequin" and u2.value == "demon_hunter":
        return 100, -unit_value, -rank

    # LOGIC #2
    # Stop merging demon hunters after hitting total merge rank 40
    #
    # Demon hunters get a buff at 40 merge rank, and there is a high risk
    # of messing up the board, so stop merging
    # However, logic after 40 merge rank can be improved
    # to further improve the board
    if demons >= 40:
        return 0, 0, 0

    # LOGIC #3
    # Prevent merging on cursed tiles
    #
    # Cursed tiles seem to be removed from the game.
    # This logic is kept here in case it makes a comeback.
    # Cursed tile appears from a specific negative modifier
    # in dungeons. When a unit is on a cursed tile,
    # it is deleted after some time, ~5 seconds.
    # If the unit on cursed tile is merged, it sends that
    # debuff to ally, which can mess up ally board and
    # is very annoying, in some cases, the ally leaves
    # the game, if bot sents cursed tile to ally
    if u1.cursed or u2.cursed:
        return 0, 0, 0

    # LOGIC #4
    # Merge priestess to receive instant mana
    #
    # Priestess is a unit which gives instant mana when merged
    # Preistess can also be merged with mime, but it gives half
    # the mana. Bot prioritizes two priestesses merge over a priestess
    # and a mime
    # bot also copies priestess with COPY_UNITS
    # but only if there are no dryads on board
    # as dryad will get priority over priestess to get copied
    if (
        priestess
        and (u1.value in COPY_UNITS or u2.value in COPY_UNITS)
        and not dryad_on_board
    ):
        return 100, -unit_value, -rank
    if priestess == 2:
        return 99, -unit_value, -rank
    if priestess == 1 and mime == 1:
        return 98, -unit_value, -rank

    # LOGIC #5
    # Maximize number of shaman merges
    #
    # Shaman is a unit that can either
    # Reduce the merge rank of enemy in PvP, or
    # Increase the merge rank of ally in PvE
    # The effect of shaman has a chance of double
    # triggering which increases/reduces the merge
    # rank by 2. At level 7 shaman, there is 11.5%
    # chance of double triggering.
    #
    # This logic is mainly used for PvE helper bot.
    # Bot should prioritize merging shaman + mime.
    # shaman + mine > one shaman effect with one shaman unit
    # shaman + shaman > one shaman effect with two shaman units
    # This is why shaman + mime is better than shaman + shaman
    #
    # Bot should also copy shaman using copy units (clown or harly)
    # to get more shaman units, this has slightly higher
    # priority than shaman + mime because after using shaman
    # bot will have no shaman unit to copy
    #
    # In phase one
    # Do not use copy units on units other than shaman, to maximize shaman units
    # Do not use mime on copy units, to save copy units
    # Do not merge two shamans unless the rank is high, should merge with mime ideally
    #
    # In phase two, we sacrifice these to prevent getting the board stuck
    if u1.value in COPY_UNITS and u2.value == "shaman":
        return 99, -unit_value, -rank
    if shaman == 1 and mime == 1:
        return 98, -unit_value, -rank
    if u1.value in COPY_UNITS and u2.value != "shaman" and phase == 1:
        return 0, 0, 0
    if u1.value == "mime" and u2.value in COPY_UNITS and phase == 1:
        return 0, 0, 0
    if shaman == 2 and u1.rank <= 2 and phase == 1:
        return 0, 0, 0

    # LOGIC #6
    # Maximize number of summoner merges
    #
    # Summoner is a unit that can spawns an extra unit
    # when merged, this basically gives a free unit
    # with 0 mana.
    #
    # Logic is copied from shaman, but the priority is lower
    if u1.value in COPY_UNITS and u2.value == "summoner":
        return 97, -unit_value, -rank
    if summoner == 1 and mime == 1:
        return 96, -unit_value, -rank
    if u1.value in COPY_UNITS and u2.value != "summoner" and phase == 1:
        return 0, 0, 0
    if u1.value == "mime" and u2.value in COPY_UNITS and phase == 1:
        return 0, 0, 0
    if summoner == 2 and u1.rank <= 2 and phase == 1:
        return 0, 0, 0

    # LOGIC #7
    # Maximize number of witch merges
    #
    # Witch is a unit that acts like shaman, it acts differently
    # on PvP and PvE,
    # PvP: Like shaman, curses an enemy unit when makes it heal
    # enemies instead of dealing damange
    # PvE: Like shaman, buffs ally units
    #
    # Logic is copied from shaman, but the priority is lower
    if u1.value in COPY_UNITS and u2.value == "witch":
        return 95, -unit_value, -rank
    if witch == 1 and mime == 1:
        return 94, -unit_value, -rank
    if u1.value in COPY_UNITS and u2.value != "witch" and phase == 1:
        return 0, 0, 0
    if u1.value == "mime" and u2.value in COPY_UNITS and phase == 1:
        return 0, 0, 0
    if witch == 2 and u1.rank <= 2 and phase == 1:
        return 0, 0, 0

    # TODO: LOGIC #8 and above is not complete
    # high archanist deck logic
    if high_archanist_deck:
        # treat base crystalmancers as useless units
        if base_crystal == 2:
            return 100, 0, 0
        if base_crystal == 1 and mime == 1:
            return 99, 0, 0

        # dryad logic (including magic_drum)
        # high_archanist -> with_crystal -> dryad/magic_drum + dryad/magic_drum -> dps units
        # base_crystal = restrict
        if dryad == 1 and base_crystal == 1:
            return 0, 0, 0
        if dryad == 1 and high_crystal == 1:
            return 99, -unit_value, -rank
        if dryad == 1 and with_crystal == 1:
            return 98, -unit_value, -rank
        if dryad == 2:
            return 97, -unit_value, -rank
        if is_board_full and dryad == 1 and u2.value in dps_units:
            return 96, -unit_value, -rank
        if dryad == 1:
            return 0, 0, 0
    else:
        # dryad logic (including magic_drum)
        # if COPY_UNITS are available, use them to copy a dryad/magic_drum
        # otherwise, try merging dryad/magic_drum into a dps_units of same rank
        # if neither is possible merge two dryads/magic_drums together only if
        # all hunters are with higher rank than dryad/magic_drum or board is full
        if (
            "dryad" in (u1.value, u2.value)
            or "magic_drum" in (u1.value, u2.value)
            or "gift" in (u1.value, u2.value)
        ):
            if u1.value in COPY_UNITS or u2.value in COPY_UNITS:
                return 100, -unit_value, -rank
            if u1.value in dps_units or u2.value in dps_units:
                return 99, -unit_value, -rank
            if dryad == 2:
                if is_board_full:
                    return 98, -unit_value, -rank
                if lowest_hunter_rank is not None and rank < lowest_hunter_rank:
                    return 97, -unit_value, -rank
            return 0, 0, 0

    # portal keeper switch logic
    if u1.value == "portal_keeper" and u2.value != "portal_keeper":
        is_good = partial(get_is_switch_good, merge, all_units)
        if is_good(["engineer"]):
            return 98, -unit_value, -rank
        if is_good(["engineer", "portal_keeper"]):
            return 97, -unit_value, -rank
        return 0, 0, 0

    # if there is a copy unit with rank higher than 3
    # hunter will be copied with it
    if (
        rank >= 3
        and "hunter" in (u1.value, u2.value)
        and (u1.value in COPY_UNITS or u2.value in COPY_UNITS)
    ):
        return 100, -unit_value, -rank

    # avoid merging if bot has less than 13 units on board (phase 1)
    if phase == 1 and len(non_empty_units) < 13:
        return 0, 0, 0

    # avoid merging if bot does not have a full board (phase 2)
    if phase == 2 and len(non_empty_units) < 15:
        return 0, 0, 0

    # find which units will be removed, if we merge
    tentative_units_removed = get_tentative_units_removed(merge)

    # filter bad merges based on units that will be removed
    for unit in tentative_units_removed:
        # don't merge high archanist ever, it has lose a lot of stacks
        if unit.variant == "high_archanist":
            return 0, 0, 0
        # if the merge removes crystalmancer with crystals, don't merge
        if unit.variant == "with_crystal" and unit.rank >= 1:
            return 0, 0, 0

    # filter bad merges based on number of units that will be removed
    removed_counter = Counter(u.value for u in tentative_units_removed)
    for unit_name, removed in removed_counter.items():
        # logic to keep high level dps units
        # basically, don't merge rank 4 or higher dps units
        # unless, it has many high rank dps units already
        if unit_name in dps_units and rank >= 4:
            # count the total sum of ranks that we have
            current = sum(u.rank for u in all_units if u.value == unit_name)
            # minimum rank sum required
            minimum = 4 * ideal_count.get(unit_name, 0)
            # ranks removed if merge (unit rank * number of units removed)
            tentative_ranks_removed = rank * removed
            if current - tentative_ranks_removed < minimum:
                return 0, 0, 0

        # if phase == 2, ignore ideal counts
        if phase == 2:
            continue

        # count how many units we already have on board
        before_count = len([u for u in all_units if u.value == unit_name])
        # in high archanist deck, assume that base crystalmancer
        # does not exist
        if high_archanist_deck and unit_name == "crystalmancer":
            before_count -= base_crystal
        # how many units will be left
        tentative_count = before_count - removed
        if tentative_count < ideal_count.get(unit_name, 0):
            return 0, 0, 0

    return 1, -unit_value, -rank


def sort_and_filter_merges(
    all_units: list[Unit],
    merges: list[tuple[Unit, Unit]],
    ideal_count: dict[str, int],
    phase: int = 1,
):
    # get merge priority
    merges_with_priority = [
        (
            m,
            get_merge_priority(
                m,
                all_units,
                ideal_count,
                phase=phase,
            ),
        )
        for m in merges
    ]
    # filter out merges with less than 1 priority
    merges_with_priority = [i for i in merges_with_priority if i[1][0] > 0]
    # sort merges
    merges_with_priority.sort(key=lambda i: i[1], reverse=True)
    return [i for i in merges_with_priority]


# this function takes all merges as input and returns list of good merges
# sorted best to worse
def get_good_merges(
    all_units: list[Unit],  # data of units on board
    merges: list[tuple[Unit, Unit]],  # list of all valid merges
    ideal_count: dict[str, int],  # ideal count of units (parsed from config)
) -> list[tuple[tuple[Unit, Unit], tuple[int, int, int]]]:
    # Merges are done in two phases
    #
    # Phase 1 handles merges that are very good.
    # If there are no merges available in phase 1,
    # bot should do "not ideal merges" to prevent board
    # from getting stuck with low merge rank units and
    # not improving.
    #
    # Phase 1:
    # - Do very good merges instantly, like priestess, shaman, portal keeper, etc
    # - Then, stop merging until board has 13 units on board.
    #   This is to avoid over-merging, in early game, having more
    #   units on board is important to avoid losing in early waves
    # - After board has 13 units, start merging to get ideal count of units
    #
    # Phase 2:
    # - If phase 1 has no merges available, phase 2 merge is done.
    # - Start merging units only after the board is full in phase 2.
    #   This is to avoid risking doing a bad merge.
    # TODO: write more info on phase 2
    merges_ = sort_and_filter_merges(all_units, merges, ideal_count)
    # if there are no good merges, try phase 2 merge
    if merges_ == []:
        merges_ = sort_and_filter_merges(all_units, merges, ideal_count, phase=2)
    # TODO: phase 3 merge, dryad with support units
    return merges_
