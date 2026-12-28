"""The environment for a program that is not part of form.ext, such as git, gh or a Form app. The packaged engine runs with its
own bundled libraries on the search path; a program from the system must not load those."""

import os
import sys

from app.services.agent_lookup import LIBRARY_VARS


def outside_env(**extra: str) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("_PYI_") and k != "_MEIPASS2"}
    for name in LIBRARY_VARS:
        original = env.pop(name + "_ORIG", None)
        if original is not None:
            env[name] = original
        elif getattr(sys, "frozen", False):
            env.pop(name, None)
    env.update(extra)
    return env
