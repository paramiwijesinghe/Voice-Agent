"""Unified Application Entry Point.

Switches dynamically between the Basic Voice Agent and LiveKit Agent
based on the `AGENT_MODE` setting in `.env` or configuration.
"""

import argparse
import sys
import logging

from core.config import config
from core.constants import AgentMode
from core.logging import setup_logging

logger = logging.getLogger("voice-agent-main")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Unified Voice Agent Runner (Basic & LiveKit)",
    )
    parser.add_argument(
        "--mode",
        choices=[AgentMode.BASIC.value, AgentMode.LIVEKIT.value],
        default=None,
        help="Override AGENT_MODE from config/.env (basic or livekit)",
    )
    args, unknown = parser.parse_known_args()
    return args, unknown


def main():
    setup_logging(level=config.LOG_LEVEL)

    args, remaining_argv = parse_args()
    active_mode = AgentMode(args.mode) if args.mode else config.AGENT_MODE

    # If --mode was passed, remove it from sys.argv so LiveKit CLI does not fail on unknown arg
    if args.mode:
        sys.argv = [sys.argv[0]] + remaining_argv

    logger.info("Initializing Voice Agent in '%s' mode...", active_mode.value)

    if active_mode == AgentMode.LIVEKIT:
        from modules.livekit_agent.runner import LiveKitAgentRunner
        runner = LiveKitAgentRunner()
        runner.run()

    elif active_mode == AgentMode.BASIC:
        from modules.basic_agent.runner import BasicAgentRunner
        runner = BasicAgentRunner()
        runner.run()

    else:
        logger.error("Unknown agent mode: %s", active_mode)
        sys.exit(1)


if __name__ == "__main__":
    main()
