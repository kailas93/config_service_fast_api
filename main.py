from fastapi import FastAPI, Query
from dotenv import dotenv_values
import yaml
import os

from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)



# -------------------
# DEFAULTS
# -------------------
config = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000"
}

# -------------------
# YAML
# -------------------
with open("config.development.yaml") as f:
    config.update(yaml.safe_load(f))

# -------------------
# .ENV
# -------------------
env_file = dotenv_values(".env")

mapping = {
    "APP_PORT": "port",
    "APP_LOG_LEVEL": "log_level",
    "APP_API_KEY": "api_key",
    "NUM_WORKERS": "workers",      # alias
    "APP_DEBUG": "debug"
}

for k, v in env_file.items():
    if k in mapping:
        config[mapping[k]] = v

# -------------------
# OS ENV (highest before CLI)
# -------------------
for k, v in os.environ.items():

    if k.startswith("APP_"):

        key = k[4:].lower()

        if key == "log_level":
            config["log_level"] = v

        elif key == "port":
            config["port"] = v

        elif key == "debug":
            config["debug"] = v

        elif key == "api_key":
            config["api_key"] = v

        elif key == "workers":
            config["workers"] = v


def to_bool(value):
    return str(value).strip().lower() in (
        "1", "true", "yes", "on"
    )


@app.get("/effective-config")
def effective_config(set: list[str] = Query(default=[])):

    final = config.copy()

    # CLI overrides
    for item in set:

        k, v = item.split("=", 1)

        final[k] = v

    # type conversion
    final["port"] = int(final["port"])
    final["workers"] = int(final["workers"])
    final["debug"] = to_bool(final["debug"])

    # secret masking
    final["api_key"] = "*****"

    return final

@app.get("/env")
def env():
    return {
        "APP_PORT": os.getenv("APP_PORT"),
        "APP_DEBUG": os.getenv("APP_DEBUG"),
    }