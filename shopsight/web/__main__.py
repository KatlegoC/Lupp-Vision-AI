"""Run ShopSight browser UI via: python -m shopsight.web"""

from __future__ import annotations

import os

from shopsight.config import _load_dotenv_file


def main() -> None:
    import uvicorn

    _load_dotenv_file()
    host = os.environ.get("SHOPSIGHT_UI_HOST", "127.0.0.1")
    port = int(os.environ.get("SHOPSIGHT_UI_PORT", "8844"))
    from shopsight.web.server import app

    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    main()
