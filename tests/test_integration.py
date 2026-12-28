"""Integration tests against the Docker image (bonus).

Skipped unless Docker is available. Run with:

    pytest -m integration
"""

import json
import socket
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

IMAGE = "currency-converter:local"
REPO_ROOT = Path(__file__).resolve().parents[1]


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _docker_available() -> bool:
    try:
        result = subprocess.run(
            ["docker", "info"],
            capture_output=True,
            timeout=15,
            check=False,
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def _wait_for_health(url: str, timeout: float = 30) -> None:
    deadline = time.time() + timeout
    last_error: Exception | None = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/health", timeout=2) as response:
                if response.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError, OSError, ConnectionError) as exc:
            last_error = exc
            time.sleep(0.5)
    raise TimeoutError(f"container did not become ready: {last_error}")


@pytest.fixture(scope="module")
def container_url():
    if not _docker_available():
        pytest.skip("Docker is not available")

    build = subprocess.run(
        ["docker", "build", "-t", IMAGE, str(REPO_ROOT)],
        capture_output=True,
        text=True,
        timeout=180,
        check=False,
    )
    if build.returncode != 0:
        pytest.fail(f"docker build failed:\n{build.stderr}")

    port = _free_port()
    name = f"currency-converter-it-{port}"
    run = subprocess.run(
        [
            "docker",
            "run",
            "-d",
            "--name",
            name,
            "-p",
            f"127.0.0.1:{port}:8000",
            IMAGE,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if run.returncode != 0:
        pytest.fail(f"docker run failed:\n{run.stderr}")

    url = f"http://127.0.0.1:{port}"
    try:
        _wait_for_health(url)
        yield url
    except TimeoutError as exc:
        logs = subprocess.run(
            ["docker", "logs", name],
            capture_output=True,
            text=True,
            check=False,
        )
        pytest.fail(f"{exc}\n{logs.stdout}\n{logs.stderr}")
    finally:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True, check=False)


def _get(url: str) -> tuple[int, dict]:
    with urllib.request.urlopen(url, timeout=5) as response:
        return response.status, json.loads(response.read().decode())


def _post_json(url: str, payload: dict) -> tuple[int, dict]:
    data = json.dumps(payload).encode()
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, json.loads(response.read().decode())
    except urllib.error.HTTPError as exc:
        body = json.loads(exc.read().decode())
        return exc.code, body


@pytest.mark.integration
def test_container_health(container_url):
    status, body = _get(f"{container_url}/health")
    assert status == 200
    assert body == {"status": "ok"}


@pytest.mark.integration
def test_container_convert(container_url):
    status, body = _post_json(
        f"{container_url}/convert",
        {"amount": 100, "from": "USD", "to": "EUR"},
    )
    assert status == 200
    assert body["result"] == 92.0
    assert body["rate"] == 0.92


@pytest.mark.integration
def test_container_convert_invalid_currency(container_url):
    status, body = _post_json(
        f"{container_url}/convert",
        {"amount": 10, "from": "USD", "to": "XXX"},
    )
    assert status == 400
    assert "error" in body
