import json
import os

from rr import logger


def seed_brave_preferences(user_data_dir: str):
    """
    Pre-seed Brave's Preferences and Local State before launch. Must be called
    while Brave is NOT running — Brave reads both files on launch and keeps the
    values in memory, so no close+relaunch dance is needed.

    Default/Preferences (per-profile):
      - Shield exception for store.my.games (lets ads load)
      - profile.exit_type / exited_cleanly: fakes a clean shutdown so
        Brave doesn't show "Restore pages?" after we force-kill it
      - Default notifications = block: suppresses website permission prompts
      - brave.rewards.enabled = false: suppresses Rewards onboarding overlays
      - credentials_enable_service = false: suppresses password-save prompts

    Local State (browser-wide for this user-data-dir):
      - brave.p3a.enabled = false: disables Brave P3A analytics
      - user_experience_metrics.reporting_enabled = true: opts in to crash reports
    """
    default_dir = os.path.join(user_data_dir, "Default")
    os.makedirs(default_dir, exist_ok=True)
    prefs_path = os.path.join(default_dir, "Preferences")
    local_state_path = os.path.join(user_data_dir, "Local State")

    try:
        if os.path.exists(prefs_path):
            with open(prefs_path, "r", encoding="utf-8") as f:
                prefs = json.load(f)
        else:
            prefs = {}

        profile = prefs.setdefault("profile", {})

        # Shield exception
        profile.setdefault("content_settings", {}).setdefault(
            "exceptions", {}
        ).setdefault("braveShields", {})
        profile["content_settings"]["exceptions"]["braveShields"][
            "store.my.games,*"
        ] = {
            "last_modified": "0",
            "setting": 2,  # 2 = turn off shield(enables ads)
        }

        # Mark previous session as clean so "Restore pages?" doesn't fire
        profile["exit_type"] = "Normal"
        profile["exited_cleanly"] = True

        # Block website notification prompts by default
        profile.setdefault("default_content_setting_values", {})["notifications"] = 2

        # Disable Brave Rewards (suppresses onboarding popups)
        prefs.setdefault("brave", {}).setdefault("rewards", {})["enabled"] = False

        # Suppress "Save password?" prompts
        prefs["credentials_enable_service"] = False

        with open(prefs_path, "w", encoding="utf-8") as f:
            json.dump(prefs, f, indent=2)

        if os.path.exists(local_state_path):
            with open(local_state_path, "r", encoding="utf-8") as f:
                local_state = json.load(f)
        else:
            local_state = {}

        # Disable Brave P3A (privacy-preserving product analytics)
        local_state.setdefault("brave", {}).setdefault("p3a", {})["enabled"] = False

        # Opt in to Brave crash report sending
        local_state.setdefault("user_experience_metrics", {})["reporting_enabled"] = (
            True
        )

        with open(local_state_path, "w", encoding="utf-8") as f:
            json.dump(local_state, f, indent=2)

        logger.info("Brave preferences and local state seeded.")
        return True

    except json.JSONDecodeError:
        logger.error("Failed to parse Brave config file")
        return False
    except Exception as e:
        logger.error(f"Error modifying Brave settings: {str(e)}")
        return False
