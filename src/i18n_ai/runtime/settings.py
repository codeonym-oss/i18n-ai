"""i18n-ai's settings, read from the environment once, at start. A `.env` in the working
directory is read first, without overriding what the environment already sets; it is also
where the providers' keys (OPENAI_API_KEY, ANTHROPIC_API_KEY, ...) can go."""

import logging
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict

from .config import GenerationConfig

logger = logging.getLogger(__name__)

# Each from I18N_AI_<NAME>, keeping GenerationConfig's default when unset.
GENERATION = ("model", "batch_size", "concurrency", "max_attempts")

# Where a generation setting's value came from.
Source = Literal["environment", ".env", "default"]


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True)

    generation: GenerationConfig
    sources: dict[str, Source]


def variable(name: str) -> str:
    """The environment variable that sets the generation setting `name`."""
    return f"I18N_AI_{name.upper()}"


def build_settings() -> Settings:
    from_environment = {name for name in GENERATION if os.getenv(variable(name))}
    env = Path.cwd() / ".env"
    if env.is_file():
        load_dotenv(env, override=False)
        logger.debug("Read %s", env)

    values: dict[str, str] = {}
    sources: dict[str, Source] = {}
    for name in GENERATION:
        value = os.getenv(variable(name))
        if value:
            values[name] = value
        sources[name] = (
            "environment" if name in from_environment else ".env" if value else "default"
        )
    return Settings(generation=GenerationConfig.model_validate(values), sources=sources)
