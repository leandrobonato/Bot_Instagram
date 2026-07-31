from __future__ import annotations

import logging
import pickle
import time
from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

from igbot.config import Credentials
from igbot.engines.base import InstagramEngine, Post

BASE_URL = "https://www.instagram.com"
COOKIES_PATH = Path("data/cookies.pkl")


class SeleniumEngine(InstagramEngine):
    """Motor de automação baseado em Selenium, controlando o Instagram via navegador real.

    Como o Instagram altera o HTML/seletores com frequência, os XPaths ficam
    concentrados nos métodos abaixo para facilitar manutenção pontual.
    """

    def __init__(
        self, credentials: Credentials, headless: bool = True, logger: logging.Logger | None = None
    ) -> None:
        self._credentials = credentials
        self._logger = logger or logging.getLogger("igbot")
        self._driver = self._build_driver(headless)
        self._wait = WebDriverWait(self._driver, 15)

    def _build_driver(self, headless: bool) -> webdriver.Chrome:
        options = Options()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        options.add_argument("--disable-notifications")
        options.add_argument("--lang=pt-BR")
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)

    def login(self) -> None:
        self._driver.get(BASE_URL)
        if COOKIES_PATH.exists():
            self._load_cookies()
            self._driver.get(f"{BASE_URL}/")
            time.sleep(2)
            if self._is_logged_in():
                self._logger.info("Sessão restaurada a partir dos cookies salvos.")
                return

        self._driver.get(f"{BASE_URL}/accounts/login/")
        username_input = self._wait.until(EC.presence_of_element_located((By.NAME, "username")))
        password_input = self._driver.find_element(By.NAME, "password")

        username_input.send_keys(self._credentials.username)
        password_input.send_keys(self._credentials.password)
        password_input.send_keys(Keys.ENTER)
        time.sleep(4)

        if "challenge" in self._driver.current_url or "two_factor" in self._driver.current_url:
            code = input("Código de verificação enviado pelo Instagram: ")
            code_input = self._wait.until(EC.presence_of_element_located((By.NAME, "verificationCode")))
            code_input.send_keys(code)
            code_input.send_keys(Keys.ENTER)
            time.sleep(4)

        if not self._is_logged_in():
            raise RuntimeError(
                "Não foi possível confirmar o login. O Instagram pode ter solicitado uma "
                "verificação manual de segurança (checkpoint). Faça login manualmente em um "
                "navegador comum para liberar o dispositivo e tente novamente."
            )

        self._dismiss_dialogs()
        self._save_cookies()

    def _is_logged_in(self) -> bool:
        return any(cookie["name"] == "sessionid" for cookie in self._driver.get_cookies())

    def _dismiss_dialogs(self) -> None:
        for text in ("Agora não", "Not Now"):
            try:
                self._driver.find_element(By.XPATH, f"//button[text()='{text}']").click()
                time.sleep(1)
            except NoSuchElementException:
                continue

    def _save_cookies(self) -> None:
        COOKIES_PATH.parent.mkdir(parents=True, exist_ok=True)
        with COOKIES_PATH.open("wb") as fh:
            pickle.dump(self._driver.get_cookies(), fh)

    def _load_cookies(self) -> None:
        with COOKIES_PATH.open("rb") as fh:
            cookies = pickle.load(fh)
        for cookie in cookies:
            cookie.pop("sameSite", None)
            try:
                self._driver.add_cookie(cookie)
            except Exception:
                continue

    def logout(self) -> None:
        self._save_cookies()

    def posts_by_hashtag(self, hashtag: str, amount: int) -> list[Post]:
        self._driver.get(f"{BASE_URL}/explore/tags/{hashtag.lstrip('#')}/")
        time.sleep(3)
        links = self._driver.find_elements(By.XPATH, "//article//a[contains(@href, '/p/')]")

        posts: list[Post] = []
        seen: set[str] = set()
        for link in links:
            href = link.get_attribute("href")
            if not href or href in seen:
                continue
            seen.add(href)
            post_id = href.rstrip("/").split("/")[-1]
            posts.append(Post(id=post_id, url=href))
            if len(posts) >= amount:
                break
        return posts

    def like_post(self, post: Post) -> bool:
        self._driver.get(post.url)
        try:
            like_button = self._wait.until(
                EC.element_to_be_clickable((By.XPATH, "//*[local-name()='svg' and @aria-label='Curtir']/.."))
            )
            like_button.click()
            return True
        except (TimeoutException, NoSuchElementException):
            self._logger.warning("Não foi possível curtir %s", post.url)
            return False

    def comment_post(self, post: Post, text: str) -> bool:
        self._driver.get(post.url)
        try:
            box = self._wait.until(
                EC.presence_of_element_located((By.XPATH, "//textarea[@aria-label='Adicione um comentário...']"))
            )
            box.click()
            box.send_keys(text)
            box.send_keys(Keys.ENTER)
            return True
        except (TimeoutException, NoSuchElementException):
            self._logger.warning("Não foi possível comentar em %s", post.url)
            return False

    def follow_user(self, username: str) -> bool:
        self._driver.get(f"{BASE_URL}/{username}/")
        try:
            button = self._wait.until(
                EC.element_to_be_clickable((By.XPATH, "//button[text()='Seguir' or text()='Follow']"))
            )
            button.click()
            return True
        except (TimeoutException, NoSuchElementException):
            self._logger.warning("Não foi possível seguir %s", username)
            return False

    def unfollow_user(self, username: str) -> bool:
        self._driver.get(f"{BASE_URL}/{username}/")
        try:
            button = self._wait.until(
                EC.element_to_be_clickable((By.XPATH, "//button[text()='Seguindo' or text()='Following']"))
            )
            button.click()
            confirm = self._wait.until(
                EC.element_to_be_clickable((By.XPATH, "//button[text()='Deixar de seguir' or text()='Unfollow']"))
            )
            confirm.click()
            return True
        except (TimeoutException, NoSuchElementException):
            self._logger.warning("Não foi possível deixar de seguir %s", username)
            return False

    def close(self) -> None:
        self._save_cookies()
        self._driver.quit()
