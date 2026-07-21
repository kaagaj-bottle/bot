from rr.action_args import ActionArgs


def get_is_cast_hero_spell(action_args: ActionArgs):
    config = action_args.config
    state = action_args.state
    if state.hero_spell and state.hero_spell.is_ready:
        if config.hero_logic == 0:  # Cast on cooldown"
            return True
        elif config.hero_logic == 1:  # Cast on wave >50%"
            if state.wave.progress > 0.5:
                return True
        elif config.hero_logic == 2:  # Cast on wave >70%"
            if state.wave.progress > 0.7:
                return True
        elif config.hero_logic == 3:  # Cast on wave >90%"
            if state.wave.progress > 0.9:
                return True
    return False
