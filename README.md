# Generate Your First AI Image with Runpod Public Endpoints

An independent educational example that shows how to send one text prompt to a Runpod Public Endpoint and save the generated image locally. It is for developers learning how to make a first successful Runpod image-generation API request from Python. After setup, you can run one script and confirm a generated image file on your machine.

This is not an official Runpod project.

## Preview

![Generated image from a successful Runpod Flux Schnell request: a golden retriever playing fetch on a sunny beach](generated-image.jpg)

*Output from a successful live test (2026-11-26, Flux Schnell `/runsync`, 1024x1024 JPEG).*

## What you'll learn

- How to authenticate a Runpod Public Endpoint request with a `Bearer` API key loaded from an environment variable.
- How to call the Flux Schnell `/runsync` endpoint with a JSON `input` payload.
- How to check the Runpod response for `COMPLETED` status and extract `output.image_url`.
- How to download the generated image and save it locally.
- How to handle common setup, request, and response errors in a small Python script.

## Features and scope

**Implemented**

- One Python script: `generate_image.py`.
- One prompt: `"A golden retriever playing fetch on a sunny beach"`.
- One API request to the Runpod Flux Schnell Public Endpoint using `/runsync`.
- Saves one generated image locally as `generated-image.jpg`.
- Basic loading and error handling for missing API key, HTTP errors, invalid JSON, incomplete responses, download failures, and file write errors.

**Not included / non-goals**

- No web UI, browser client, database, model deployment, or unrelated features.
- No async polling flow (`/run` + `/status`) in the script; this example uses synchronous `/runsync`.
- No batch generation, prompt UI, or image gallery.

## Quickstart

### Prerequisites

- Python 3.9+ (the script uses `from __future__ import annotations` and standard typing).
- `pip` for installing Python dependencies.
- A [Runpod account](https://docs.runpod.io/get-started/manage-accounts) with at least $1 in credits, as stated in the [Runpod Public Endpoints quickstart](https://docs.runpod.io/public-endpoints/quickstart).
- A Runpod API key. See [Runpod credentials](https://docs.runpod.io/get-started/credentials).
- Network access to `api.runpod.ai` and the returned Runpod image URL.

### 1. Clone and install

From the parent directory where you want this project:

```bash
# If this example lives in its own repository, clone it:
# git clone <REPOSITORY_URL>
# cd <REPOSITORY_DIRECTORY>

# For this local workspace folder:
cd runpod-image-demo

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure the integration

1. Create a Runpod API key in the Runpod console. The official credentials guide is: [Manage credentials](https://docs.runpod.io/get-started/credentials).
2. Set the API key as an environment variable in your shell before running the script. Do not hard-code it in source files and do not commit it.

```bash
export RUNPOD_API_KEY="your_runpod_api_key_here"
```

Optional: for local shell sessions, you can place the same export in a local `.env`-style workflow you manage yourself, but this repository does not include a secret-loading library. The script reads `RUNPOD_API_KEY` directly from the process environment.

The model and endpoint are configured in `generate_image.py`:

- Endpoint: `https://api.runpod.ai/v2/black-forest-labs-flux-1-schnell/runsync`
- Model: Flux Schnell (`black-forest-labs-flux-1-schnell`)
- Default prompt: `"A golden retriever playing fetch on a sunny beach"`

### 3. Run locally

```bash
python generate_image.py
```

The script prints progress messages to stdout and errors to stderr.

### 4. Confirm your first successful result

Manual first-success test:

1. Set `RUNPOD_API_KEY` in your terminal.
2. Run `python generate_image.py`.
3. Wait for the request to complete (Runpod quickstart notes this can take around 10-20 seconds).
4. Confirm the terminal prints `Success! Image saved to: .../generated-image.jpg`.
5. Open `generated-image.jpg` in the project directory and verify it shows the generated image for the prompt: "A golden retriever playing fetch on a sunny beach".

If the script exits before printing success, use the error message and the [Troubleshooting](#troubleshooting) section below.

## Configuration

| Variable | Required? | Purpose | Safe example |
|---|---|---|---|
| `RUNPOD_API_KEY` | Yes | Authenticates the Runpod Public Endpoint request as a Bearer token. Server-side/local script secret; never expose it in a browser or client app. | `rpa_your_api_key_here` |

The script also has code constants in `generate_image.py` (not environment variables): `ENDPOINT_URL`, `DEFAULT_PROMPT`, `OUTPUT_FILE`, `REQUEST_TIMEOUT_SECONDS`, and `DOWNLOAD_TIMEOUT_SECONDS`.

## How it works

1. **Load configuration** — `generate_image.py` reads `RUNPOD_API_KEY` from the environment and defines the Flux Schnell endpoint, default prompt, and output path.
2. **Send request** — The script sends one `POST` request to `https://api.runpod.ai/v2/black-forest-labs-flux-1-schnell/runsync` with `Authorization: Bearer ...`, `Content-Type: application/json`, and an `input` object containing `prompt`, `width`, `height`, `num_inference_steps`, `guidance`, and `image_format`.
3. **Validate response** — It checks for HTTP errors, parses JSON, confirms `status == "COMPLETED"`, and extracts an image URL from `output.image_url`, `output.result`, or `output.image` (documented/observed keys).
4. **Download image** — It performs a GET request to the returned `output.image_url`.
5. **Save locally** — It writes the image bytes to `generated-image.jpg` next to the script and prints the saved path.

```text
Prompt in script
  -> POST /v2/black-forest-labs-flux-1-schnell/runsync (Runpod Public Endpoint)
  -> JSON response with output.image_url
  -> GET image URL
  -> generated-image.jpg saved locally
```

Short code excerpt from `generate_image.py`:

```python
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
```

## Project structure

```text
runpod-image-demo/
├── generate_image.py   # Main script: env var loading, API request, response validation, image download/save
├── requirements.txt    # Python dependency: requests
└── README.md           # Setup, usage, troubleshooting, and project notes
```

Generated output example included in this repo for preview: `generated-image.jpg`. Regenerating the script overwrites this file.

## Troubleshooting

| Symptom | Likely cause | How to check or resolve |
|---|---|---|
| `Missing RUNPOD_API_KEY environment variable` | API key not set in the current shell/process | Run `echo $RUNPOD_API_KEY` (or check your shell env) and export it before running the script. |
| `Runpod request failed with HTTP 401` or `403` | Invalid/missing API key, or account permission/credential issue | Confirm the key is correct and active in Runpod credentials. Regenerate if needed. Do not print the key. |
| `Runpod request failed with HTTP 400` | Request body does not match endpoint expectations | Compare `generate_image.py` with the [Flux Schnell model docs](https://docs.runpod.io/public-endpoints/models/flux-schnell). Check parameter names, types, and ranges. |
| `Runpod job did not complete. status='FAILED'...` | Runpod reported a failed generation | Inspect the printed error details. Verify account credits, prompt/input validity, and endpoint status in Runpod docs/console. |
| `Runpod response missing a supported image URL...` | Response shape differed from documented/observed fields | Check the printed available output keys. Compare with the [Flux Schnell model docs](https://docs.runpod.io/public-endpoints/models/flux-schnell); the script accepts `output.image_url`, `output.result`, or `output.image`. |
| `Network/request error: ...` | Connectivity issue, timeout, DNS, or transient service problem | Check internet access, retry, and confirm `api.runpod.ai` is reachable. Increase timeout constants only if needed. |
| `Failed to download generated image...` | The returned image URL could not be downloaded | Retry quickly; Runpod docs note output URLs expire after 7 days. Confirm the URL was returned in the same run. |
| No `generated-image.jpg` after apparent success | File write error or different working directory expectation | The script saves next to `generate_image.py` and prints the full output path. Check permissions and the printed path. |

## Developer-experience notes

### Observed

- Verified Python syntax with `python3 -m py_compile generate_image.py` in `/home/qasim-rokeeb/Desktop/codingprojects/runpod-image-demo`.
- Live end-to-end test succeeded on 2026-11-26 after API key permissions were corrected. The script printed `Reported cost: 0.003` and saved `generated-image.jpg` (JPEG, 1024x1024, ~201K).
- **Permission gotcha:** initial live attempts failed with HTTP 403 (`"you do not have permission to perform this action"`) until the Runpod API key had **Serverless endpoint** access. For this Public Endpoint call, Developer/GraphQL-only permissions were not sufficient.
- **Response-shape discrepancy:** the [Flux Schnell model docs](https://docs.runpod.io/public-endpoints/models/flux-schnell) document `output.image_url`, but the live `/runsync` response returned `output.image_url: null` and `output.result` containing the image URL. The script now accepts documented/observed image URL keys (`image_url`, `result`, `image`). This behavior was observed in this session and may change; verify against current Runpod docs/responses.
- **`.env.local` format matters:** sourcing a malformed `.env.local` as shell code can expose secrets in error output. Use `KEY=value` format and prefer loading with `uv run --env-file .env.local ...` rather than `source`.

### Clarified by this example

- **What Runpod handles:** Public Endpoint hosting, model execution on Runpod infrastructure, and returning generation results including a temporary `image_url`.
- **What the developer configures:** Runpod account/API key, local environment variable, prompt/input fields, local dependency installation, and how the response/image is saved or processed.
- **How to confirm first success:** Run `python generate_image.py`, see the `Success! Image saved to...` message, and open `generated-image.jpg`.

### Proposed next improvement

- **Proposal (not implemented):** Add an optional `--prompt` CLI argument while keeping the default prompt, so developers can test one custom prompt without editing code.

## Limitations and security

- **Demo scope:** This is a minimal local script for learning and first-success validation, not a production service.
- **Limited testing:** End-to-end generation was tested once successfully in this session (Flux Schnell `/runsync`, 2026-11-26). Other prompts, error states, async `/run` flow, and future API response changes remain untested.
- **Credential handling:** `RUNPOD_API_KEY` is read from the environment. Do not hard-code it, commit it, log it, or expose it in browser/client code.
- **No server-side protections:** This script is not a public API. If you wrap it in a web service, you must add authentication, rate limiting, input validation, abuse controls, and secret management before exposing it.
- **Cost awareness:** Runpod Public Endpoints are usage-based. Flux Schnell pricing is documented by Runpod as $0.0024 per megapixel; check current pricing before repeated runs.
- **External data transfer:** Your prompt and request parameters are sent to Runpod. Generated images are returned via Runpod-hosted URLs.
- **Temporary image URLs:** Runpod docs state output URLs expire after 7 days. Download and save images you need to keep.
- **Input validation:** The example uses a fixed, known-good prompt and fixed image settings. It does not provide a full CLI validation layer for arbitrary user input.

## Resources

- [Runpod Public Endpoints overview](https://docs.runpod.io/hub/public-endpoints)
- [Runpod Public Endpoints quickstart](https://docs.runpod.io/public-endpoints/quickstart)
- [Make API requests to Public Endpoints](https://docs.runpod.io/public-endpoints/requests)
- [Flux Schnell model reference](https://docs.runpod.io/public-endpoints/models/flux-schnell)
- [Runpod credentials / API keys](https://docs.runpod.io/get-started/credentials)

## Challenge context

Day: 3  
Company/tool: Runpod  
Developer task: Generate one AI image from a text prompt  
Artifact: Python quickstart script and README  
Status: Implemented; syntax-checked locally with `python3 -m py_compile generate_image.py`; end-to-end Runpod generation tested successfully on 2026-11-26 (Flux Schnell `/runsync`, reported cost $0.003, saved `generated-image.jpg`, 1024x1024 JPEG). Live response used `output.result` while `output.image_url` was null; script handles both.

## Author

Qasim Rokeeb

- GitHub: [https://github.com/Qasim-Rokeeb](https://github.com/Qasim-Rokeeb)
- LinkedIn: [https://linkedin.com/in/qasim-rokeeb](https://linkedin.com/in/qasim-rokeeb)
- Portfolio: [https://qasimrokeebdevrel.vercel.app/](https://qasimrokeebdevrel.vercel.app/)
