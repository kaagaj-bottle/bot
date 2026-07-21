import time

from rr import logger
from rr.action_args import ActionArgs


def handle_legalinfo_screen(action_args: ActionArgs) -> bool:
    state = action_args.state
    web = action_args.web
    page = web.page_()
    if state.is_legalinfo_screen:
        # Aceept applicable rules, accept and continue
        # ref:[rr\assets\test_images\legal_info.png]
        iframe_element = page.locator("#promo").element_handle()
        if not iframe_element:
            logger.error("Iframe with id 'promo' not found")
            return False

        accept_terms = page.locator(
            "body > div.ph-popup.notranslate.ph-popup_no-close > div > div > form > div.ph-form__content > div.ph-form__agreement-block > div > div.ph-checkbox.ph-form__checkbox"
        )
        cont = page.locator(
            "body > div.ph-popup.notranslate.ph-popup_no-close > div > div > form > div.ph-form__content > div.ph-form__submit > button"
        )

        if accept_terms.count() > 0:
            accept_terms.first.click()
            logger.info("Legal terms accepted.")
        time.sleep(0.2)
        if cont.count() > 0:
            cont.first.click()
            logger.info("Pressing continue...")
        return True
    return False
