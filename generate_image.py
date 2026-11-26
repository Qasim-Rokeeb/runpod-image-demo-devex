#!/usr/bin/env python3
"""Generate one image from a text prompt using a Runpod Public Endpoint.

This minimal educational example calls the Runpod Flux Schnell Public Endpoint,
downloads the generated image URL, and saves the image locally.

Requirements:
- Python 3.9+ (for built-in type hints used here; adjust if needed)
- requests
- RUNPOD_API_KEY environment variable
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import requests

# Verified from Runpod Public Endpoints docs:
# https://docs.runpod.io/public-endpoints/models/flux-schnell.md
ENDPOINT_URL = "https://api.runpod.ai/v2/black-forest-labs-flux-1-schnell/runsync"
DEFAULT_PROMPT = "A golden retriever playing fetch on a sunny beach"
OUTPUT_FILE = Path(__file__).resolve().parent / "generated-image.jpg"
REQUEST_TIMEOUT_SECONDS = 120
DOWNLOAD_TIMEOUT_SECONDS = 60


def get_api_key() -> str:
    """Read the Runpod API key from the environment."""
    api_key = os.getenv("RUNPOD_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Missing RUNPOD_API_KEY environment variable. "
            "Set it before running this script."
        )
    return api_key


def generate_image(prompt: str, api_key: str) -> dict:
    """Send one image generation request to the Runpod Public Endpoint."""
    response = requests.post(
        ENDPOINT_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "input": {
                "prompt": prompt,
                "width": 1024,
                "height": 1024,
                "num_inference_steps": 4,
                "guidance": 1.0,
                "image_format": "jpeg",
            }
        },
        timeout=REQUEST_TIMEOUT_SECONDS,
    )

    # Raise for HTTP errors (401, 403, 4xx, 5xx) with useful context.
    try:
        response.raise_for_status()
    except requests.HTTPError as exc:
        detail = response.text[:500]
        raise RuntimeError(
            f"Runpod request failed with HTTP {response.status_code}: {detail}"
        ) from exc

    try:
        return response.json()
    except ValueError as exc:
        raise RuntimeError("Runpod response was not valid JSON.") from exc


def extract_image_url(result: dict) -> str:
    """Extract the generated image URL from a successful Runpod response."""
    status = result.get("status")
    if status != "COMPLETED":
        error = result.get("error", "No error details provided.")
        raise RuntimeError(f"Runpod job did not complete. status={status!r}, error={error!r}")

    output = result.get("output")
    if not isinstance(output, dict):
        raise RuntimeError("Runpod response missing 'output' object.")

    # Flux Schnell docs document output.image_url; live responses may also use
    # output.result. Accept known documented/observed keys.
    for key in ("image_url", "result", "image"):
        value = output.get(key)
        if isinstance(value, str) and value.startswith("http"):
            return value

    raise RuntimeError(
        "Runpod response missing a supported image URL. "
        f"Available output keys: {sorted(output.keys())}"
    )


def download_image(image_url: str) -> bytes:
    """Download the generated image bytes from the returned URL."""
    response = requests.get(image_url, timeout=DOWNLOAD_TIMEOUT_SECONDS)
    try:
        response.raise_for_status()
    except requests.HTTPError as exc:
        raise RuntimeError(
            f"Failed to download generated image (HTTP {response.status_code})."
        ) from exc

    content_type = response.headers.get("Content-Type", "")
    if content_type and "image" not in content_type.lower():
        raise RuntimeError(
            f"Downloaded content was not an image (Content-Type: {content_type!r})."
        )

    return response.content


def save_image(image_bytes: bytes, output_file: Path) -> None:
    """Save image bytes to disk."""
    output_file.write_bytes(image_bytes)


def main() -> int:
    prompt = DEFAULT_PROMPT
    output_file = OUTPUT_FILE

    print("Generating image with Runpod Public Endpoints...")
    print(f"Endpoint: {ENDPOINT_URL}")
    print(f"Prompt: {prompt}")
    print(f"Output file: {output_file}")

    try:
        api_key = get_api_key()
        result = generate_image(prompt=prompt, api_key=api_key)

        image_url = extract_image_url(result)
        cost = result.get("output", {}).get("cost")
        if cost is not None:
            print(f"Reported cost: {cost}")

        print("Downloading generated image...")
        image_bytes = download_image(image_url)
        save_image(image_bytes, output_file)

    except requests.RequestException as exc:
        print(f"Network/request error: {exc}", file=sys.stderr)
        return 1
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"File error: {exc}", file=sys.stderr)
        return 1

    print(f"Success! Image saved to: {output_file}")
    print("Note: Runpod image URLs expire after 7 days; the local file is your saved copy.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
