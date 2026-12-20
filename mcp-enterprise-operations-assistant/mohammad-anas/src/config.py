import os
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

# Keep the database location independent of the shell's current directory.
DB_PATH = Path(os.getenv("DB_PATH", PROJECT_ROOT / "data" / "tickets.db"))

MCP_SERVER_CONFIG = {
    "mcpServers": {
        "service-health": {
            "command": sys.executable,
            "args": [str(PROJECT_ROOT / "servers" / "service_health_server.py")]
        },
        "support-ticket": {
            "command": sys.executable,
            "args": [str(PROJECT_ROOT / "servers" / "support_ticket_server.py")]
        },
        "change-management": {
            "command": sys.executable,
            "args": [str(PROJECT_ROOT / "servers" / "change_management_server.py")]
        }
    }
}
