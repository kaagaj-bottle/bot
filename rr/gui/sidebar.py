import subprocess
import sys

import pyqtgraph as pg  # type: ignore
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QFont, QIntValidator
from PyQt6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
)

from rr import logger
from rr.events import START_EVENT, WAKE_UP_CONDITION
from rr.models import BotConfig, Mode, Session
from rr.vision.types import CardPreset
from rr.workers.focus_browser import focus_browser


class Sidebar(QVBoxLayout):
    screenshot = pyqtSignal()
    screenshot_upload = pyqtSignal()
    changed = pyqtSignal(dict)
    exception = pyqtSignal(object)

    def __init__(self, config: BotConfig, session: Session):
        super().__init__()

        self.config = config
        self.session = session

        bold_font = QFont()
        bold_font.setBold(True)

        # headers
        actions_label = QLabel("Actions")
        actions_label.setFont(bold_font)
        config_label = QLabel("Configuration")
        config_label.setFont(bold_font)
        plot_widget_label = QLabel("Vision Time Graph (ms)")
        plot_widget_label.setFont(bold_font)
        console_label = QLabel("Console")
        console_label.setFont(bold_font)

        # buttons
        self.start_btn = QPushButton("Start")
        self.start_btn.setCheckable(True)
        self.start_btn.setChecked(config.start)
        self.screenshot_btn = QPushButton("Screenshot")
        self.screenshot_upload_btn = QPushButton("Screenshot and Upload")
        self.focus_browser_btn = QPushButton("Focus Browser")
        self.restart_browser_btn = QPushButton("Restart Browser")
        self.restart_bot_btn = QPushButton("Restart Bot")
        if config.start:
            self.start_btn.setText("Stop")

        # text inputs

        title_label = QLabel("Title:")
        title_label.setDisabled(True)
        self.title_txt = QLineEdit()
        self.title_txt.setText(config.title)
        self.title_txt.setDisabled(True)

        instance_label = QLabel("Instance:")
        instance_label.setDisabled(True)
        self.instance_txt = QLineEdit()
        self.instance_txt.setText(config.instance)
        self.instance_txt.setDisabled(True)
        self.instance_txt.setMaximumWidth(80)

        ideal_count_label = QLabel("Unit Ideal Count:")
        self.ideal_count_0 = QLineEdit()
        self.ideal_count_0.setValidator(QIntValidator(0, 15))
        self.ideal_count_0.setText(str(config.ideal_count[0]))
        self.ideal_count_0.setMaximumWidth(24)
        self.ideal_count_1 = QLineEdit()
        self.ideal_count_1.setValidator(QIntValidator(0, 15))
        self.ideal_count_1.setText(str(config.ideal_count[1]))
        self.ideal_count_1.setMaximumWidth(24)
        self.ideal_count_2 = QLineEdit()
        self.ideal_count_2.setValidator(QIntValidator(0, 15))
        self.ideal_count_2.setText(str(config.ideal_count[2]))
        self.ideal_count_2.setMaximumWidth(24)
        self.ideal_count_3 = QLineEdit()
        self.ideal_count_3.setValidator(QIntValidator(0, 15))
        self.ideal_count_3.setText(str(config.ideal_count[3]))
        self.ideal_count_3.setMaximumWidth(24)
        self.ideal_count_4 = QLineEdit()
        self.ideal_count_4.setValidator(QIntValidator(0, 15))
        self.ideal_count_4.setText(str(config.ideal_count[4]))
        self.ideal_count_4.setMaximumWidth(24)

        self.clan_label = QLabel("Clan:")
        self.clan_txt = QLineEdit()
        self.clan_txt.setText(config.clan)

        self.reserve_gold_label = QLabel("Reserve Gold:")
        self.reserve_gold_txt = QLineEdit()
        self.reserve_gold_txt.setText(str(config.reserve_gold))
        self.reserve_gold_txt.setMaximumWidth(80)

        # radio buttons
        self.game_mode = QButtonGroup(self)
        self.pvp_radio = QRadioButton("PvP")
        self.pve_radio = QRadioButton("PvE")
        self.game_mode.addButton(self.pvp_radio)
        self.game_mode.addButton(self.pve_radio)
        if config.game_mode == "pvp":
            self.pvp_radio.setChecked(True)
        else:
            self.pve_radio.setChecked(True)

        self.pve_mode = QButtonGroup(self)
        self.pve_solo_radio = QRadioButton("Solo")
        self.pve_duo_radio = QRadioButton("Duo")
        self.pve_mode.addButton(self.pve_solo_radio)
        self.pve_mode.addButton(self.pve_duo_radio)
        if config.pve_mode == "solo":
            self.pve_solo_radio.setChecked(True)
        if config.pve_mode == "duo":
            self.pve_duo_radio.setChecked(True)

        # dropdowns
        self.dungeon_floor_label = QLabel("Dungeon Floor:")
        self.dungeon_combo = QComboBox()
        self.dungeon_combo.addItem("Latest Floor", 0)
        for i in range(1, 14):
            self.dungeon_combo.addItem(f"Floor {i}", i)
        self.dungeon_combo.setCurrentIndex(config.dungeon_floor)

        self.hero_logic_label = QLabel("Hero Logic:")
        self.hero_logic = QComboBox()
        self.hero_logic.addItem("Cast on cooldown")
        self.hero_logic.addItem("Cast on wave >50%")
        self.hero_logic.addItem("Cast on wave >70%")
        self.hero_logic.addItem("Cast on wave >90%")
        self.hero_logic.setCurrentIndex(config.hero_logic)

        # Config mode radio buttons (mutually exclusive)
        self.mode = QButtonGroup(self)
        self.manual_mode = QRadioButton("Manual Mode")
        self.pve_booster_mode = QRadioButton("PvE Booster Mode")
        self.crit_farm_mode = QRadioButton("Crit Farm Mode")
        self.mode.addButton(self.manual_mode)
        self.mode.addButton(self.pve_booster_mode)
        self.mode.addButton(self.crit_farm_mode)

        # Set initial state based on config
        if config.mode == Mode.MANUAL:
            self.manual_mode.setChecked(True)
        elif config.mode == Mode.PVE_HELP:
            self.pve_booster_mode.setChecked(True)
        else:
            self.crit_farm_mode.setChecked(True)

        # other checkboxes
        self.stop = QCheckBox()
        self.stop.setChecked(config.stop_after_game_ends)
        self.stop.setText("Stop after game ends")

        self.disable_store = QCheckBox()
        self.disable_store.setChecked(config.disable_store)
        self.disable_store.setText("Disable Store")

        self.disable_ads = QCheckBox()
        self.disable_ads.setChecked(config.disable_ads)
        self.disable_ads.setText("Disable Ads")

        self.disable_rewards = QCheckBox()
        self.disable_rewards.setChecked(config.disable_rewards)
        self.disable_rewards.setText("Disable Rewards")

        self.disable_analytics = QCheckBox()
        self.disable_analytics.setChecked(config.disable_analytics)
        self.disable_analytics.setText("Disable Analytics")

        self.disable_actions = QCheckBox()
        self.disable_actions.setChecked(config.disable_actions)
        self.disable_actions.setText("Disable Actions")

        self.upgrade_cards = QCheckBox()
        self.upgrade_cards.setChecked(config.upgrade_cards)
        self.upgrade_cards.setText("Upgrade Cards")

        self.ascend_talents = QCheckBox()
        self.ascend_talents.setChecked(config.ascend_talents)
        self.ascend_talents.setText("Upgrade Talents")

        self.treasure_map = QCheckBox()
        self.treasure_map.setChecked(config.use_treasure_map)
        self.treasure_map.setText("Use Treasure Map")

        self.debug_ocr = QCheckBox()
        self.debug_ocr.setChecked(config.debug_ocr)
        self.debug_ocr.setText("Debug OCR")

        level_up_label = QLabel("Unit Level Up:")
        self.level_up_0 = QCheckBox()
        self.level_up_0.setChecked(config.level_up[0])
        self.level_up_1 = QCheckBox()
        self.level_up_1.setChecked(config.level_up[1])
        self.level_up_2 = QCheckBox()
        self.level_up_2.setChecked(config.level_up[2])
        self.level_up_3 = QCheckBox()
        self.level_up_3.setChecked(config.level_up[3])
        self.level_up_4 = QCheckBox()
        self.level_up_4.setChecked(config.level_up[4])

        # action section layout
        actions_layout = QHBoxLayout()
        actions_layout.addWidget(self.start_btn)
        actions_layout.addWidget(self.screenshot_btn)
        actions_layout.addWidget(self.screenshot_upload_btn)
        actions_layout.addWidget(self.focus_browser_btn)
        actions_layout.addWidget(self.restart_browser_btn)
        actions_layout.addWidget(self.restart_bot_btn)

        # config section layout
        config_layout = QVBoxLayout()
        row = QHBoxLayout()
        row.addWidget(instance_label)
        row.addWidget(self.instance_txt)
        row.addSpacing(16)
        row.addWidget(title_label)
        row.addWidget(self.title_txt)
        config_layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(self.manual_mode)
        row.addSpacing(16)
        row.addWidget(self.pve_booster_mode)
        row.addSpacing(16)
        row.addWidget(self.crit_farm_mode)
        row.addStretch()
        config_layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(level_up_label)
        row.addWidget(self.level_up_0)
        row.addWidget(self.level_up_1)
        row.addWidget(self.level_up_2)
        row.addWidget(self.level_up_3)
        row.addWidget(self.level_up_4)
        row.addSpacing(16)
        row.addWidget(ideal_count_label)
        row.addWidget(self.ideal_count_0)
        row.addWidget(self.ideal_count_1)
        row.addWidget(self.ideal_count_2)
        row.addWidget(self.ideal_count_3)
        row.addWidget(self.ideal_count_4)
        row.addStretch()
        config_layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(self.pvp_radio)
        row.addWidget(self.pve_radio)
        row.addSpacing(16)
        row.addWidget(self.treasure_map)
        row.addStretch()
        config_layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(self.dungeon_floor_label)
        row.addWidget(self.dungeon_combo)
        row.addSpacing(16)
        row.addWidget(self.pve_solo_radio)
        row.addWidget(self.pve_duo_radio)
        row.addSpacing(16)
        row.addWidget(self.clan_label)
        row.addWidget(self.clan_txt)
        row.addStretch()
        config_layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(self.reserve_gold_label)
        row.addWidget(self.reserve_gold_txt)
        row.addSpacing(16)
        row.addWidget(self.upgrade_cards)
        row.addSpacing(16)
        row.addWidget(self.ascend_talents)
        row.addSpacing(16)
        row.addWidget(self.hero_logic_label)
        row.addWidget(self.hero_logic)
        row.addStretch()
        config_layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(self.disable_store)
        row.addSpacing(16)
        row.addWidget(self.disable_ads)
        row.addSpacing(16)
        row.addWidget(self.disable_rewards)
        row.addSpacing(16)
        row.addWidget(self.disable_analytics)
        row.addSpacing(16)
        row.addWidget(self.disable_actions)
        row.addStretch(16)
        config_layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(self.stop)
        row.addSpacing(16)
        row.addWidget(self.debug_ocr)
        row.addStretch()
        config_layout.addLayout(row)

        # plot section layout
        plot = pg.PlotWidget()
        plot.setMaximumHeight(80)
        plot.enableAutoRange("xy", False)
        plot.setXRange(0, 50)
        plot.setYRange(-50, 550)
        xticks = [[(v, str(v)) for v in range(0, 600, 100)]]
        plot.getAxis("left").setTicks(xticks)
        plot.showGrid(y=True)
        plot.showAxis("bottom", False)
        self.vision_plot = plot.plot(pen="#005fb8")

        # console section layout
        self.console = QPlainTextEdit()
        self.console.setReadOnly(True)
        self.console.setFont(QFont("Lucida Console", 9))
        self.account_timer_label = QLabel("Time Left: --:--:--")

        # root layout
        self.setSpacing(4)
        self.addWidget(actions_label)
        self.addLayout(actions_layout)
        self.addSpacing(6)
        self.addWidget(config_label)
        self.addLayout(config_layout)
        self.addSpacing(6)
        self.addWidget(plot_widget_label)
        self.addWidget(plot)
        self.addSpacing(6)
        self.addWidget(console_label)
        self.addWidget(self.console)
        self.addWidget(self.account_timer_label)

        # callbacks
        self.start_btn.clicked.connect(self.on_start_clicked)
        self.screenshot_btn.clicked.connect(self.screenshot.emit)
        self.screenshot_upload_btn.clicked.connect(self.screenshot_upload.emit)
        self.focus_browser_btn.clicked.connect(self.on_focus_browser)
        self.restart_browser_btn.clicked.connect(self.on_restart_browser)
        self.restart_bot_btn.clicked.connect(self.on_restart_bot)
        self.title_txt.textChanged.connect(self.on_change)
        self.clan_txt.textChanged.connect(self.on_change)
        self.reserve_gold_txt.textChanged.connect(self.on_change)
        self.level_up_0.stateChanged.connect(self.on_change)
        self.level_up_1.stateChanged.connect(self.on_change)
        self.level_up_2.stateChanged.connect(self.on_change)
        self.level_up_3.stateChanged.connect(self.on_change)
        self.level_up_4.stateChanged.connect(self.on_change)
        self.ideal_count_0.textChanged.connect(self.on_change)
        self.ideal_count_1.textChanged.connect(self.on_change)
        self.ideal_count_2.textChanged.connect(self.on_change)
        self.ideal_count_3.textChanged.connect(self.on_change)
        self.ideal_count_4.textChanged.connect(self.on_change)
        self.pve_radio.toggled.connect(self.on_change)
        self.pvp_radio.toggled.connect(self.on_change)
        self.pve_solo_radio.toggled.connect(self.on_change)
        self.pve_duo_radio.toggled.connect(self.on_change)
        self.dungeon_combo.currentIndexChanged.connect(self.on_change)
        self.hero_logic.currentIndexChanged.connect(self.on_change)
        self.manual_mode.toggled.connect(self.on_change)
        self.pve_booster_mode.toggled.connect(self.on_change)
        self.crit_farm_mode.toggled.connect(self.on_change)
        self.stop.stateChanged.connect(self.on_change)
        self.disable_store.stateChanged.connect(self.on_change)
        self.disable_ads.stateChanged.connect(self.on_change)
        self.disable_analytics.stateChanged.connect(self.on_change)
        self.disable_rewards.stateChanged.connect(self.on_change)
        self.disable_actions.stateChanged.connect(self.on_change)
        self.upgrade_cards.stateChanged.connect(self.on_change)
        self.ascend_talents.stateChanged.connect(self.on_change)
        self.treasure_map.stateChanged.connect(self.on_change)
        self.debug_ocr.stateChanged.connect(self.on_change)
        self.update_widget_state()

    def update_widget_state(self):
        enabled = self.mode.checkedButton() in [
            self.manual_mode,
            self.pve_booster_mode,
        ]
        self.ideal_count_0.setEnabled(enabled)
        self.ideal_count_1.setEnabled(enabled)
        self.ideal_count_2.setEnabled(enabled)
        self.ideal_count_3.setEnabled(enabled)
        self.ideal_count_4.setEnabled(enabled)
        self.level_up_0.setEnabled(enabled)
        self.level_up_1.setEnabled(enabled)
        self.level_up_2.setEnabled(enabled)
        self.level_up_3.setEnabled(enabled)
        self.level_up_4.setEnabled(enabled)
        self.pvp_radio.setEnabled(enabled)
        self.pve_radio.setEnabled(enabled)
        self.reserve_gold_label.setEnabled(self.manual_mode.isChecked())
        self.reserve_gold_txt.setEnabled(self.manual_mode.isChecked())

        enabled = self.pve_radio.isChecked() and self.pve_radio.isEnabled()
        self.treasure_map.setEnabled(enabled)

        enabled = self.pve_radio.isChecked() and self.pve_radio.isEnabled()
        self.dungeon_floor_label.setEnabled(enabled)
        self.dungeon_combo.setEnabled(enabled)
        self.pve_solo_radio.setEnabled(enabled)
        self.pve_duo_radio.setEnabled(enabled)

        enabled = self.pve_duo_radio.isChecked() and self.pve_duo_radio.isEnabled()
        self.clan_label.setEnabled(enabled)
        self.clan_txt.setEnabled(enabled)

    def on_focus_browser(self):
        focus_browser(f"{self.config.title} - Brave")

    def on_restart_browser(self):
        self.config.force_restart_browser = True

    def on_restart_bot(self):
        try:
            server = self.session.server or getattr(self.config, "server", None)
            worker = self.config.worker
            if not server or not worker:
                logger.error("Cannot determine server or worker for restart.")
                return
            python_exe = sys.executable
            subprocess.Popen([python_exe, "-m", "rr", str(server), str(worker)])
            QApplication.quit()
        except Exception as e:
            self.exception.emit(e)

    def on_start_clicked(self):
        if self.start_btn.isChecked():
            self.start_btn.setText("Stop")
            START_EVENT.set()
            with WAKE_UP_CONDITION:
                WAKE_UP_CONDITION.notify_all()
            logger.info("Bot started.")
        else:
            self.start_btn.setText("Start")
            START_EVENT.clear()
            logger.negative("Bot stopped.")
        self.on_change()

    def on_change(self):
        if self.pve_booster_mode.isChecked():
            self.pve_radio.setChecked(True)

        if self.crit_farm_mode.isChecked():
            self.treasure_map.setChecked(True)

        self.update_widget_state()
        ideal_count_0 = self.ideal_count_0.text()
        ideal_count_1 = self.ideal_count_1.text()
        ideal_count_2 = self.ideal_count_2.text()
        ideal_count_3 = self.ideal_count_3.text()
        ideal_count_4 = self.ideal_count_4.text()
        ideal_count_0 = int(ideal_count_0) if ideal_count_0 != "" else 0
        ideal_count_1 = int(ideal_count_1) if ideal_count_1 != "" else 0
        ideal_count_2 = int(ideal_count_2) if ideal_count_2 != "" else 0
        ideal_count_3 = int(ideal_count_3) if ideal_count_3 != "" else 0
        ideal_count_4 = int(ideal_count_4) if ideal_count_4 != "" else 0
        ideal_count = (
            ideal_count_0,
            ideal_count_1,
            ideal_count_2,
            ideal_count_3,
            ideal_count_4,
        )
        level_up = (
            self.level_up_0.isChecked(),
            self.level_up_1.isChecked(),
            self.level_up_2.isChecked(),
            self.level_up_3.isChecked(),
            self.level_up_4.isChecked(),
        )

        if self.pve_booster_mode.isChecked():
            mode = Mode.PVE_HELP
        elif self.crit_farm_mode.isChecked():
            mode = Mode.CRIT_FARM
        else:
            mode = Mode.MANUAL
        data = {
            "start": self.start_btn.isChecked(),
            "game_mode": "pvp" if self.pvp_radio.isChecked() else "pve",
            "dungeon_floor": self.dungeon_combo.currentIndex(),
            "hero_logic": self.hero_logic.currentIndex(),
            "mode": mode,
            "stop_after_game_ends": self.stop.isChecked(),
            "disable_store": self.disable_store.isChecked(),
            "disable_ads": self.disable_ads.isChecked(),
            "disable_analytics": self.disable_analytics.isChecked(),
            "disable_rewards": self.disable_rewards.isChecked(),
            "disable_actions": self.disable_actions.isChecked(),
            "upgrade_cards": self.upgrade_cards.isChecked(),
            "ascend_talents": self.ascend_talents.isChecked(),
            "pve_booster": self.pve_booster_mode.isChecked(),
            "use_treasure_map": self.treasure_map.isChecked(),
            "pve_mode": "solo" if self.pve_solo_radio.isChecked() else "duo",
            "debug_ocr": self.debug_ocr.isChecked(),
            "title": self.title_txt.text(),
            "instance": self.instance_txt.text(),
            "clan": self.clan_txt.text(),
            "reserve_gold": (
                int(self.reserve_gold_txt.text())
                if self.reserve_gold_txt.text().isdigit()
                else 0
            ),
            "level_up": level_up,
            "ideal_count": ideal_count,
        }
        self.changed.emit(data)

    def on_stop(self):
        self.start_btn.setChecked(False)
        self.start_btn.setText("Start")
        self.on_start_clicked()

    def on_deck_change(self, deck: list[CardPreset]):
        floor = deck[0].floor  # all cards in a deck share the same floor
        level_up = [d.level_up for d in deck]
        ideal_count = [d.ideal_count for d in deck]
        self.level_up_0.setChecked(level_up[0])
        self.level_up_1.setChecked(level_up[1])
        self.level_up_2.setChecked(level_up[2])
        self.level_up_3.setChecked(level_up[3])
        self.level_up_4.setChecked(level_up[4])
        self.ideal_count_0.setText(str(ideal_count[0]))
        self.ideal_count_1.setText(str(ideal_count[1]))
        self.ideal_count_2.setText(str(ideal_count[2]))
        self.ideal_count_3.setText(str(ideal_count[3]))
        self.ideal_count_4.setText(str(ideal_count[4]))
        # ensuring floor is within valid combo box range (0-13)
        # 0 = "Latest Floor", 1-13 = "Floor 1" to "Floor 13"
        floor_index = max(0, min(floor, self.dungeon_combo.count() - 1))
        self.dungeon_combo.setCurrentIndex(floor_index)

    def on_game_mode_change(
        self,
        mode: str,
        use_treasure_map: bool,
        pve_mode: str,
        clan: str,
    ):
        logger.info("Auto configuring game mode...")
        if mode == "pve":
            self.pve_radio.setChecked(True)
        if mode == "pvp":
            self.pvp_radio.setChecked(True)
        self.treasure_map.setChecked(use_treasure_map)
        if pve_mode == "solo":
            self.pve_solo_radio.setChecked(True)
        if pve_mode == "duo":
            self.pve_duo_radio.setChecked(True)
        self.clan_txt.setText(clan)

    def on_account_change(
        self,
        id: int,
        email: str,
        instance: str,
        new_acc: bool,
        worker_id: str,
        clan: str,
    ):
        self.title_txt.setText(f"{id}:{email}")
        self.instance_txt.setText(instance)
        if self.crit_farm_mode.isChecked():
            if new_acc:
                self.pve_radio.setChecked(True)
        reserve = 0 if self.session.crit < 500 else 40000
        self.on_reserve_gold_change(reserve)
        self.clan_txt.setText(clan)

    def on_reserve_gold_change(self, value: int):
        self.reserve_gold_txt.setText(str(value))
