from __future__ import annotations

import argparse
import logging
import time as time_module

from igbot.actions.comment import run_comment_campaign
from igbot.actions.follow import run_follow_campaign
from igbot.actions.like import run_like_campaign
from igbot.actions.unfollow import run_unfollow_campaign
from igbot.config import BotConfig, load_config
from igbot.engines.base import InstagramEngine
from igbot.logger import ActionLogger, setup_logger
from igbot.safety import HumanDelay, RateLimiter
from igbot.scheduler import Scheduler
from igbot.session_state import SessionState


def build_engine(config: BotConfig, logger: logging.Logger) -> InstagramEngine:
    if config.engine == "selenium":
        from igbot.engines.selenium_engine import SeleniumEngine

        return SeleniumEngine(config.credentials, headless=config.headless, logger=logger)
    if config.engine == "instabot":
        from igbot.engines.instabot_engine import InstabotEngine

        return InstabotEngine(config.credentials, logger=logger)
    raise ValueError(f"Engine desconhecida: {config.engine}")


def run_cycle(
    engine: InstagramEngine,
    config: BotConfig,
    scheduler: Scheduler,
    rate_limiter: RateLimiter,
    delay: HumanDelay,
    action_logger: ActionLogger,
    state: SessionState,
    logger: logging.Logger,
) -> None:
    if not scheduler.is_active_now():
        logger.info("Fora da janela de horário configurada. Aguardando...")
        return

    total = 0
    if config.actions.like:
        total += run_like_campaign(engine, config, rate_limiter, delay, action_logger, state)
    if config.actions.follow:
        total += run_follow_campaign(engine, config, rate_limiter, delay, action_logger, state)
    if config.actions.comment:
        total += run_comment_campaign(engine, config, rate_limiter, delay, action_logger, state)
    if config.actions.unfollow.enabled:
        total += run_unfollow_campaign(engine, config, rate_limiter, delay, action_logger, state)

    logger.info("Ciclo concluído: %s ações executadas.", total)


def main() -> None:
    parser = argparse.ArgumentParser(description="Bot de automação para Instagram")
    parser.add_argument("--config", default="config/settings.yaml", help="Caminho do arquivo de configuração")
    parser.add_argument("--once", action="store_true", help="Executa um único ciclo e encerra")
    parser.add_argument("--dry-run", action="store_true", help="Simula as ações sem executá-las de fato")
    args = parser.parse_args()

    logger = setup_logger()
    config = load_config(args.config)
    if args.dry_run:
        config.dry_run = True

    scheduler = Scheduler(config)
    rate_limiter = RateLimiter(config.limits)
    delay = HumanDelay(config.limits)
    action_logger = ActionLogger()
    state = SessionState()

    engine = build_engine(config, logger)
    engine.login()
    logger.info("Login realizado. Engine: %s | Dry-run: %s", config.engine, config.dry_run)

    try:
        while True:
            run_cycle(engine, config, scheduler, rate_limiter, delay, action_logger, state, logger)
            if args.once:
                break
            time_module.sleep(scheduler.seconds_until_next_window())
    except KeyboardInterrupt:
        logger.info("Interrompido pelo usuário.")
    finally:
        engine.close()


if __name__ == "__main__":
    main()
