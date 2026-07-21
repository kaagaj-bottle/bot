import os
import time
from unittest.mock import Mock

import psutil
import requests
from playwright.sync_api import (
    Browser,
    BrowserContext,
    Dialog,
    Page,
    Playwright,
    sync_playwright,
)
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from requests.exceptions import ConnectionError, HTTPError, ReadTimeout
from websocket import WebSocket, create_connection

from rr import logger
from rr.actions.exceptions import (
    DialogError,
    LoginError,
    MagicBellsError,
)
from rr.constants import USER_PROFILES_DIR
from rr.exceptions import BrowserRestartRequired, PlaywrightSessionNotConfigured
from rr.models import BotConfig, Session
from rr.utils.backoff import expo_backoff
from rr.utils.processes import start_brave_portable_instance


class Web:
    """Manages the web-based Rush Royale game interface using Playwright."""

    def __init__(self, config: BotConfig, session: Session):
        self.browser: Browser | None = None
        self.context: BrowserContext | None = None
        self.playwright: Playwright | None = None
        self.config = config
        self.session = session
        self.brave_process: psutil.Process | None = None
        self.ws: WebSocket = Mock(spec=WebSocket)

    def launch_browser(self):
        """Launch Browser"""
        user_data_dir = USER_PROFILES_DIR / self.session.email
        # ensure the user data directory exists
        os.makedirs(user_data_dir, exist_ok=True)
        logger.info(f"Using persistent user data directory: {user_data_dir}")

        # start browser instance
        self.brave_process = start_brave_portable_instance(
            user_data_dir, self.config.port
        )
        wait_for_cdp(self.config.port)
        # connect browser instance through port
        if self.playwright is None:
            self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.connect_over_cdp(
            f"http://localhost:{self.config.port}"
        )
        self.setup_dialog_handler()
        return True

    def context_(self) -> BrowserContext:
        try:
            if self.browser is None:
                raise ValueError("Browser doesn't exist.")
            if not self.browser.contexts:
                raise ValueError("Browser Context doesn't exist.")
            return self.browser.contexts[0]
        except Exception as e:
            raise PlaywrightSessionNotConfigured(
                f"Playwright session not configured: {e}"
            ) from e

    def page_(self) -> Page:
        try:
            context = self.context_()
            if context.pages:
                return context.pages[0]
            raise ValueError("Pages don't exist.")
        except Exception as e:
            raise PlaywrightSessionNotConfigured(
                f"Playwright session not configured: {e}"
            ) from e

    def launch_game(self) -> bool:
        """Launch the Rush Royale game in a browser window."""
        page = self.page_()
        try:
            if not self.open_game():
                logger.error("Unable to open Rush Royale app.")
                return False

            page.evaluate(f"document.title = '{self.config.title}'")
            if not self.cleanup_page():
                logger.error("Cannot cleanup page elements.")
                return False

            logger.info("Web game launched successfully.")
            return True

        except Exception as e:
            logger.exception(f"Error launching web game: {e}")
            return False

    def open_game(self) -> bool:
        """Open Game on web"""
        logger.info("Opening Rush Royale app...")
        context = self.context_()
        self.page_().goto(
            "https://store.my.games/app/5356",
        )

        # close other tabs
        pages = context.pages
        for page in pages:
            if page != self.page_():
                page.close()

        if self.page_().locator("canvas#unityCanvas"):
            logger.info("App opened successfully")
            return True
        return False

    def cleanup_page(self):
        """Remove everything except game canvas from screen"""
        page = self.page_()
        iframe_element = page.locator("#promo").element_handle()
        if not iframe_element:
            logger.error("Iframe with id 'promo' not found")
            return False

        others = page.evaluate(
            """
            () => {
                // accepts terms and cookies
                const acceptBtn = document.querySelector('#cmpwelcomebtnyes > a');
                if (acceptBtn) acceptBtn.click();

                // remove top part of window
                const recall = document.querySelector('#cmpboxrecall');
                if (recall) recall.remove();

                // remove review from bottom part of window
                const review = document.querySelector('.b-reviews-widget');
                if (review) review.remove();

                // resize page containing game window
                const page = document.querySelector('.page');
                if (page) {
                    page.style.width = '480px';
                    page.style.height = '800px';
                    page.style.overflow = 'hidden';
                    page.style.position = 'relative';
                }

                // move iframe to top
                const iframe = document.getElementById('promo');
                if (iframe) {
                    iframe.style.width = '100%';
                    iframe.style.height = '100%';
                    iframe.style.top = '0px';
                    iframe.style.position = 'absolute';
                }

                return true;
            }
            """
        )

        frame = iframe_element.content_frame()
        if not frame:
            logger.error("Frame not available yet")
            return False

        game = frame.evaluate(
            """
            () => {
                // Remove <head>
                const head = document.querySelector('head');
                if (head) head.remove();

                const unity = document.getElementById('unityContainer');
                if (!unity) return false;

                // Keep only unityContainer and its parents
                const keepSet = new Set();
                let current = unity;
                while (current) {
                    keepSet.add(current);
                    current = current.parentElement;
                }

                // Hide unrelated children of <body>
                Array.from(document.body.children).forEach(el => {
                    if (!keepSet.has(el)) el.style.display = 'none';
                });

                // Hide unrelated siblings of each ancestor
                keepSet.forEach(el => {
                    if (!el.parentElement) return;
                    Array.from(el.parentElement.children).forEach(sibling => {
                        if (sibling !== el) sibling.style.display = 'none';
                    });
                });

                // Resize and relocate unity(game window)
                unity.style.width = '480px';
                unity.style.height = '800px';
                unity.style.position = 'fixed';
                unity.style.top = '0';
                unity.style.left = '0';
                unity.style.zIndex = '9999';

                return true;
            }
            """
        )
        time.sleep(5)  # game resizing and clearing bg will take some time
        logger.info("Window resized.")

        # check if game window is resized properly
        max_attempts = 5
        for _ in range(max_attempts):
            check_size = frame.evaluate(
                """
                () => {
                    const unity = document.getElementById('unityContainer');
                    if (!unity) return false;
                    return unity.style.width === '480px' && unity.style.height === '800px';
                }
                """
            )

            if check_size:
                break

            logger.warning("Game window not properly resized, retrying...")
            self.resize_game()
            time.sleep(1)
        else:
            logger.error("Failed to resize game window after multiple attempts.")
            return False

        return game and others

    def resize_game(self):
        """Resize game window if not properly sized"""
        page = self.page_()
        iframe_element = page.locator("#promo").element_handle()
        if not iframe_element:
            logger.error("Iframe with id 'promo' not found")
            return False

        frame = iframe_element.content_frame()
        if not frame:
            logger.error("Frame not available yet")
            return False

        game = frame.evaluate(
            """
            () => {
                const unity = document.getElementById('unityContainer');
                if (!unity) return false;

                unity.style.width = '480px';
                unity.style.height = '800px';
                unity.style.position = 'fixed';
                unity.style.top = '0';
                unity.style.left = '0';
                unity.style.zIndex = '9999';

                return true;
            }
            """
        )
        return game

    def close(self):
        """Close the browser and also clean up playwright session."""
        try:
            self.context_().close()
            if self.browser:
                self.browser.close()
                self.browser = None
            if self.playwright:
                self.playwright.stop()
                self.playwright = None

        except PlaywrightSessionNotConfigured:
            logger.warning("Couldn't close browser via playwright.")
        if self.brave_process:
            try:
                parent = psutil.Process(self.brave_process.pid)

                # kill children
                for child in parent.children(recursive=True):
                    try:
                        child.terminate()
                    except psutil.NoSuchProcess:
                        pass

                # wait for children
                _, alive = psutil.wait_procs(parent.children(), timeout=5)
                for p in alive:
                    p.kill()

                # kill parent
                parent.terminate()
                parent.wait(timeout=5)

            except psutil.NoSuchProcess:
                logger.info("No such process available.")

        logger.info("Web game manager closed.")
        # sleeping for some time to completely clean up playwright process
        time.sleep(2)
        logger.info("Starting new playwright session...")
        if self.playwright is None:
            self.playwright = sync_playwright().start()
        logger.info("Success.")

    def login(self):
        # Load login page
        page = self.page_()
        page.goto("https://my.games", wait_until="load")
        page.wait_for_load_state("networkidle")

        # accept cookies
        try:
            if page.locator("text=Accept all").is_visible():
                page.click("text=Accept all")

            # click on login button
            page.get_by_text("Log in", exact=True).wait_for(
                state="visible", timeout=15000
            )
            page.get_by_text("Log in", exact=True).click()

            # email input
            email_input = page.locator("input[type='email'][name='login']")
            email_input.wait_for(state="visible", timeout=15000)
            email_input.fill(self.session.email)

            # click continue button
            continue_btn = page.get_by_text("Continue", exact=True)
            continue_btn.click()

            # password input
            password_input = page.locator("input[type='password'][name='password']")
            password_input.wait_for(state="visible", timeout=15000)
            password_input.fill(self.session.password)

            # click continue button
            continue_btn = page.get_by_text("Continue", exact=True).click()
        except PlaywrightTimeoutError:
            raise LoginError("Login timed out.")
        self.wait_for_cookies()
        return True

    def get_is_logged_in(self) -> bool:
        page = self.page_()
        page.wait_for_load_state("networkidle")
        logger.info("Sleeping to wait for cookies...")
        time.sleep(5)
        cookie_names = {
            cookie["name"]  # pyright: ignore[reportTypedDictNotRequiredAccess]
            for cookie in self.context_().cookies()
        }
        expected_names = {"mc", "mr1lad", "sdcs"}
        return expected_names.issubset(cookie_names)

    def kill_ads(self):
        page = self.page_()
        ads = page.locator("iframe#ads_frame")
        if ads.count() > 0:
            ads.evaluate("el => el.remove()")

    def connect_to_existing_browser_instance(self):
        wait_for_cdp(self.config.port)
        if self.playwright is None:
            self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.connect_over_cdp(
            f"http://localhost:{self.config.port}"
        )

    def create_web_socket_connection(self):
        tabs = requests.get(f"http://localhost:{self.config.port}/json").json()

        # Pick the main page (not iframe)
        page = next(
            (
                tab
                for tab in tabs
                if tab["type"] == "page" and "store.my.games/app/5356" in tab["url"]
            ),
            None,
        )
        if page is not None:
            ws_url = page["webSocketDebuggerUrl"]
            self.ws = create_connection(ws_url)
        else:
            raise BrowserRestartRequired("Rush Royale page not available.")

    @expo_backoff([LoginError])
    def wait_for_cookies(self) -> bool:
        if self.get_is_logged_in():
            return True
        raise LoginError("Cookies not set yet.")

    def collect_magic_bells(self):
        logger.info("Starting magic bells collection via market API.")
        showcase_id = 125
        product_id = 24420
        api = "https://market.my.games/api"
        referer = f"https://market.my.games/games/{showcase_id}?product_id={product_id}"

        cookies = {
            c["name"]: c["value"]  # pyright: ignore[reportTypedDictNotRequiredAccess]
            for c in self.context_().cookies()
        }
        csrf = cookies.get("csrftoken_v2")
        if not csrf:
            raise MagicBellsError("csrftoken_v2 cookie missing; not logged in.")

        session = requests.Session()
        session.cookies.update(cookies)
        session.headers.update(
            {
                "Accept": "application/json",
                "Content-Type": "application/json",
                "Origin": "https://market.my.games",
                "Referer": referer,
                "x-csrftoken": csrf,
            }
        )

        logger.info("Checking product claim eligibility.")
        try:
            r = session.get(f"{api}/products/{product_id}/", timeout=15)
            r.raise_for_status()
            limits = r.json().get("limits") or {}
        except (HTTPError, ConnectionError, ReadTimeout, ValueError) as e:
            raise MagicBellsError(f"Failed to fetch product limits: {e}") from e

        available = limits.get("amountAvailableToBuy")
        if available == 0:
            msg = limits.get("error") or "Magic bells not yet available."
            logger.info(f"Magic bells not claimable: {msg}")
            self.session.last_bells_collected = time.time()
            return
        if not available:
            raise MagicBellsError(f"Unexpected product limits payload: {limits}")

        logger.info("Fetching account bindings for showcase.")
        try:
            r = session.get(
                f"{api}/showcases/{showcase_id}/account_bindings/", timeout=15
            )
            r.raise_for_status()
            bindings = r.json()
        except (HTTPError, ConnectionError, ReadTimeout, ValueError) as e:
            raise MagicBellsError(f"Failed to fetch account bindings: {e}") from e

        account = bindings.get("defaultAccount") or next(
            iter(bindings.get("preSavedAccounts") or []), None
        )
        if not account:
            logger.error("No bound game UID on this account; cannot redeem.")
            # Mark collected so the scheduler stops retrying today.
            self.session.last_bells_collected = time.time()
            return

        app_id = account["appId"]
        user_id = account["userId"]
        logger.info(f"Game userId (UID): {user_id}")
        logger.info(f"Binding account appId={app_id} userId={user_id}.")
        try:
            r = session.post(
                f"{api}/account_bindings/{app_id}/{user_id}/",
                json={
                    "remember": True,
                    "productId": product_id,
                    "showcaseId": showcase_id,
                },
                timeout=15,
            )
            r.raise_for_status()
            mrgs_account_id = r.json()["token"]
        except (HTTPError, ConnectionError, ReadTimeout, ValueError, KeyError) as e:
            raise MagicBellsError(f"Failed to resolve mrgsAccountId: {e}") from e

        logger.info("Posting free order to claim magic bells.")
        r = session.post(
            f"{api}/orders/",
            json={
                "mrgsAccountId": str(mrgs_account_id),
                "showcaseId": showcase_id,
                "productId": product_id,
                "quantity": 1,
                "kind": "showcase",
            },
            timeout=15,
        )
        if not r.ok:
            err_code = ""
            try:
                err_code = r.json().get("code", "")
            except ValueError:
                pass
            if err_code == "product_limit_exceeded":
                logger.info("Magic bells already redeemed for this month.")
                self.session.last_bells_collected = time.time()
                return
            logger.error(f"Order POST failed {r.status_code}: {r.text}")
            raise MagicBellsError(f"Order request failed {r.status_code}: {r.text}")
        try:
            order = r.json()
        except ValueError as e:
            raise MagicBellsError(f"Order response not JSON: {r.text}") from e

        if not order.get("isFreeOrder") or not order.get("orderId"):
            raise MagicBellsError(f"Unexpected order response: {order}")

        self.session.last_bells_collected = time.time()
        logger.info(f"Magic bells collected (orderId={order['orderId']}).")

    def handle_dialog(self, dialog: Dialog):
        # handle browser dialogs
        try:
            logger.error(f"Dialog appeared: {dialog.message}")
            logger.error(f"Dialog type: {dialog.type}")
            logger.info("Accepting dialog...")
            dialog.accept()
        except Exception as e:
            raise DialogError(f"Error handling dialog: {e}")

    def setup_dialog_handler(self):
        # set up the dialog handler
        # call this once after launching browser
        try:
            page = self.page_()
            page.on("dialog", self.handle_dialog)
            logger.info("Dialog handler set up successfully")
        except Exception as e:
            DialogError(f"Failed to set up dialog handler: {e}")


@expo_backoff([ConnectionError, ReadTimeout, HTTPError])
def wait_for_cdp(port: int):
    url = f"http://localhost:{port}/json/version"
    r = requests.get(url, timeout=1)
    r.raise_for_status()
    logger.info("CDP Port ready.")
