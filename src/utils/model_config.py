"""
Argparse-based configuration for model scripts configuration in TOML. For training
use TrainingParser, for inference use InferenceParser. Every part of TOML config
is an attribute of the resulting config object. TOML sections not specified by
`add_section` are ignored.
"""

import argparse
import tomllib
from pathlib import Path
from typing import TypeVar

GENERAL_SECTION = "general"
TRAINING_SECTION = "training"
INFERENCE_SECTION = "inference"


class DefaultConfig:
    def __init__(self, general: dict, sections: dict[str, dict]):
        self.general = general
        for key, value in sections.items():
            setattr(self, key, value)


class TrainingConfig(DefaultConfig):
    def __init__(self, general: dict, sections: dict[str, dict]):
        self.training = sections.get(TRAINING_SECTION, {})
        sections.pop(TRAINING_SECTION, None)
        super().__init__(general, sections)


class InferenceConfig(DefaultConfig):
    def __init__(self, general: dict, sections: dict[str, dict]):
        self.inference = sections.get(INFERENCE_SECTION, {})
        sections.pop(INFERENCE_SECTION, None)
        super().__init__(general, sections)

ConfigT = TypeVar("ConfigT", bound=DefaultConfig)
class BaseParser(argparse.ArgumentParser):
    """
    Base parser with the arguments shared by training and inference.

    Class attributes:
        config_sections (tuple[str, ...]): TOML sections of the config file that are
            applied as argument defaults by parse(). Every section that is specified
            but not present in the config file raises an Exception.
    """

    def __init__(self, description: str, config_path: str | Path = "config.toml", config_type=DefaultConfig):
        super().__init__(description=description)
        self.config_type = config_type
        self.config_sections = []
        self._config_path = config_path
        self.add_argument("--config", type=Path, default=Path(self._config_path),
                          help="TOML config file to parse.")

    def add_section(self, name: str):
        self.config_sections.append(name)

    def parse(self) -> ConfigT:
        """
        Parses config TOML, sourcing path to TOML from CLI args.

        Returns:
            tuple[argparse.Namespace, dict]: the parsed arguments and the raw TOML data
                (empty dict if there is no config file). The raw dict holds the keys
                that are not parser arguments, e.g. [grid] or [model] tables.
        """
        args = self.parse_args()

        config_path: Path = args.config
        config_text = config_path.read_text()

        config_parsed = tomllib.loads(config_text)

        if GENERAL_SECTION not in config_parsed:
            raise ValueError

        gen_sect = config_parsed[GENERAL_SECTION]

        res_dict = {}

        for sect in self.config_sections:
            if sect not in config_parsed:
                raise ValueError

            res_dict[sect] = config_parsed[sect]

        return self.config_type(gen_sect, res_dict)


class TrainingParser(BaseParser):
    """
    Parser for training scripts, includes all from BaseParser plus training.
    """

    def __init__(self, description: str, config_path: Path | str = "training.toml"):
        super().__init__(description, config_path=config_path, config_type=TrainingConfig)
        self.add_section(TRAINING_SECTION)


class InferenceParser(BaseParser):
    """
    Parser for inference scripts, includes all from BaseParser plus inference.
    """

    def __init__(self, description: str, config_path: Path | str = "inference.toml"):
        super().__init__(description, config_path=config_path, config_type=InferenceConfig)
        self.add_section(INFERENCE_SECTION)
