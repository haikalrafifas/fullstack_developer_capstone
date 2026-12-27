"""Thin HTTP client for the Node/Express dealership API and Flask sentiment service."""

import json
import logging
import os
from urllib.parse import quote

import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


def _service_url(key, default):
    """Use the configured URL, ignoring unfilled course-template placeholders."""
    value = (os.getenv(key) or "").strip()
    if value.startswith(("http://", "https://")):
        return value.rstrip("/")
    return default.rstrip("/")


backend_url = _service_url("backend_url", "http://localhost:3030")
sentiment_analyzer_url = _service_url("sentiment_analyzer_url", "http://localhost:5050")


def get_request(endpoint, **kwargs):
    """GET a JSON endpoint from the dealership backend."""
    response = requests.get(backend_url + endpoint, params=kwargs or None, timeout=10)
    response.raise_for_status()
    return response.json()


def analyze_review_sentiments(text):
    """Return the sentiment label ('positive', 'negative', or 'neutral') for text."""
    if not text:
        return "neutral"
    url = f"{sentiment_analyzer_url}/analyze/{quote(str(text), safe='')}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json().get("sentiment", "neutral")
    except requests.RequestException as exc:
        logger.warning("Sentiment analyzer unavailable at %s: %s", url, exc)
        return "neutral"


def post_review(data_dict):
    """Submit a review to the dealership backend."""
    response = requests.post(
        backend_url + "/insert_review",
        data=json.dumps(data_dict),
        headers={"Content-Type": "application/json"},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()
