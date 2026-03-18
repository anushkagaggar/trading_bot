"""
Binance Futures Testnet REST client.

Handles authentication (HMAC-SHA256), request signing, and raw HTTP
communication.  All network calls are logged at DEBUG level; errors are
logged at ERROR level and re-raised as BinanceAPIError.
"""

from __future__ import annotations

import hashlib
import hmac
import time
import urllib.parse
from typing import Any, Dict, Optional

import requests

from bot.logging_config import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
BASE_URL = "https://testnet.binancefuture.com"
RECV_WINDOW = 5000          # milliseconds
REQUEST_TIMEOUT = 10        # seconds


# ---------------------------------------------------------------------------
# Custom exception
# ---------------------------------------------------------------------------
class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, status_code: int, code: int, message: str) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(f"[HTTP {status_code}] Binance error {code}: {message}")


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------
class BinanceClient:
    """Thin wrapper around the Binance Futures Testnet REST API."""

    def __init__(self, api_key: str, api_secret: str) -> None:
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")
        self._api_key = api_key
        self._api_secret = api_secret.encode()
        self._session = requests.Session()
        self._session.headers.update(
            {
                "X-MBX-APIKEY": self._api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        logger.debug("BinanceClient initialised (base_url=%s)", BASE_URL)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _timestamp(self) -> int:
        return int(time.time() * 1000)

    def _sign(self, query_string: str) -> str:
        return hmac.new(
            self._api_secret,
            query_string.encode(),
            hashlib.sha256,
        ).hexdigest()

    def _build_signed_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        params["timestamp"] = self._timestamp()
        params["recvWindow"] = RECV_WINDOW
        query = urllib.parse.urlencode(params)
        params["signature"] = self._sign(query)
        return params

    def _handle_response(self, response: requests.Response) -> Any:
        logger.debug(
            "Response | status=%s | body=%s",
            response.status_code,
            response.text[:500],
        )
        if response.status_code != 200:
            try:
                err = response.json()
                raise BinanceAPIError(
                    response.status_code,
                    err.get("code", -1),
                    err.get("msg", response.text),
                )
            except (ValueError, KeyError):
                raise BinanceAPIError(response.status_code, -1, response.text)
        return response.json()

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def get_server_time(self) -> Dict[str, Any]:
        """Ping the server and return server time (unsigned endpoint)."""
        url = f"{BASE_URL}/fapi/v1/time"
        logger.debug("GET %s", url)
        try:
            resp = self._session.get(url, timeout=REQUEST_TIMEOUT)
        except requests.RequestException as exc:
            logger.error("Network error on GET %s: %s", url, exc)
            raise
        return self._handle_response(resp)

    def get_exchange_info(self) -> Dict[str, Any]:
        """Return exchange info including all trading pairs."""
        url = f"{BASE_URL}/fapi/v1/exchangeInfo"
        logger.debug("GET %s", url)
        try:
            resp = self._session.get(url, timeout=REQUEST_TIMEOUT)
        except requests.RequestException as exc:
            logger.error("Network error on GET %s: %s", url, exc)
            raise
        return self._handle_response(resp)

    def get_account(self) -> Dict[str, Any]:
        """Return account information (signed)."""
        url = f"{BASE_URL}/fapi/v2/account"
        params = self._build_signed_params({})
        logger.debug("GET %s params=%s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            resp = self._session.get(url, params=params, timeout=REQUEST_TIMEOUT)
        except requests.RequestException as exc:
            logger.error("Network error on GET %s: %s", url, exc)
            raise
        return self._handle_response(resp)

    def place_order(self, **kwargs: Any) -> Dict[str, Any]:
        """
        Place a new order on Binance Futures.

        Keyword args are passed directly as order parameters.
        Required: symbol, side, type, quantity.
        Additional: price (LIMIT), stopPrice (STOP_MARKET), timeInForce.
        """
        url = f"{BASE_URL}/fapi/v1/order"
        params = self._build_signed_params(dict(kwargs))
        loggable = {k: v for k, v in params.items() if k != "signature"}
        logger.debug("POST %s params=%s", url, loggable)
        try:
            resp = self._session.post(url, data=params, timeout=REQUEST_TIMEOUT)
        except requests.RequestException as exc:
            logger.error("Network error on POST %s: %s", url, exc)
            raise
        return self._handle_response(resp)
