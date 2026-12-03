import os
import logging
import requests

logger = logging.getLogger(__name__)

OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
OPENAI_MODEL = "gpt-4o-mini"
REQUEST_TIMEOUT = 30


def route_llm(messages):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        logger.error("Missing OPENAI_API_KEY")
        return None

    try:
        response = requests.post(
            OPENAI_API_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": OPENAI_MODEL,
                "messages": messages,
                "temperature": 0.7
            },
            timeout=REQUEST_TIMEOUT
        )

        if response.status_code != 200:
            logger.error(
                "OpenAI API request failed. HTTP status: %s",
                response.status_code
            )
            return None

        data = response.json()
        choices = data.get("choices", [])

        if not choices:
            logger.error("OpenAI returned no choices")
            return None

        content = choices[0].get("message", {}).get("content")

        if not isinstance(content, str) or not content.strip():
            logger.error("OpenAI returned an empty response")
            return None

        return content.strip()

    except requests.Timeout:
        logger.error("OpenAI request timed out")
        return None

    except requests.RequestException:
        logger.exception("OpenAI network request failed")
        return None

    except (ValueError, KeyError, IndexError, TypeError, AttributeError):
        logger.exception("Invalid OpenAI API response")
        return None


def run_llm_healthcheck():
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        return {
            "status": "missing_key",
            "provider": "openai",
            "model": OPENAI_MODEL
        }

    return {
        "status": "configured_not_tested",
        "provider": "openai",
        "model": OPENAI_MODEL
    }
