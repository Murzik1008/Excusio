import os

def use_mocks() -> bool:
    return os.getenv("USE_MOCKS", "false").lower() == "true"
