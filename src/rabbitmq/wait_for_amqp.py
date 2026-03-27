import os
import socket
import time
from urllib.parse import urlparse


DEFAULT_AMQP_URL = "amqp://user:password@rabbitmq:5672/"
DEFAULT_RETRIES = 60
DEFAULT_DELAY_SECONDS = 2


def main() -> None:
    amqp_url = os.getenv("AMQP_URL", DEFAULT_AMQP_URL)
    retries = int(os.getenv("AMQP_WAIT_RETRIES", str(DEFAULT_RETRIES)))
    delay = float(os.getenv("AMQP_WAIT_DELAY_SECONDS", str(DEFAULT_DELAY_SECONDS)))

    parsed = urlparse(amqp_url)
    host = parsed.hostname or "rabbitmq"
    port = parsed.port or 5672

    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            with socket.create_connection((host, port), timeout=2):
                print(f"AMQP endpoint is reachable: {host}:{port}")
                return
        except OSError as exc:
            last_error = exc
            print(
                f"Waiting for AMQP endpoint {host}:{port} "
                f"({attempt}/{retries}): {exc}"
            )
            time.sleep(delay)

    raise RuntimeError(
        f"AMQP endpoint {host}:{port} is unreachable after {retries} attempts"
    ) from last_error


if __name__ == "__main__":
    main()
