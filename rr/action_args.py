from dataclasses import dataclass

from rr.models import BotConfig, LocalStorage, Session, VisionState
from rr.rr_manager.helper import Manager
from rr.web import Web


@dataclass
class ActionArgs:
    web: Web
    config: BotConfig
    state: VisionState
    session: Session
    storage: LocalStorage
    manager: Manager
