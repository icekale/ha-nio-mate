"""Reads the cars from a NIO Mate server. Nothing here talks to NIO."""

from __future__ import annotations

from http import HTTPStatus
from typing import Any

from aiohttp import ClientError, ClientSession, ClientTimeout
from homeassistant.util.json import json_loads_object
from yarl import URL

from .const import DEFAULT_PORT

TIMEOUT = ClientTimeout(total=15)

type Car = dict[str, Any]


class NioMateError(Exception):
    """The cars could not be read; the name of the class is also the key of the message."""

    key = "cannot_connect"


class WrongKey(NioMateError):
    """The key was replaced or mistyped."""

    key = "invalid_auth"


class TurnedOff(NioMateError):
    """The owner has not made a key for Home Assistant, or has taken it back."""

    key = "turned_off"


class NoAccount(NioMateError):
    """A server without an owner account answers its own machine only."""

    key = "no_account"


class TooOld(NioMateError):
    """Something answers there, but it does not know Home Assistant."""

    key = "too_old"


def server_url(text: str) -> str:
    """Return the address of the server in what somebody typed or copied.

    Raises ValueError when there is none in it.
    """
    text = text.strip()
    bare = "://" not in text
    url = URL(f"http://{text}" if bare else text)
    if url.scheme not in ("http", "https") or not url.host:
        raise ValueError(text)
    if bare and url.explicit_port is None:
        url = url.with_port(DEFAULT_PORT)
    return str(url.origin())


class NioMate:
    """One NIO Mate server."""

    def __init__(self, session: ClientSession, url: str, key: str) -> None:
        """Remember where it is; nothing is asked yet."""
        self.url = url
        self._session = session
        self._headers = {"Authorization": f"Bearer {key.strip()}"}

    async def _get(self, path: str) -> tuple[HTTPStatus | int, str, bytes]:
        try:
            async with self._session.get(
                f"{self.url}/home-assistant{path}",
                headers=self._headers,
                timeout=TIMEOUT,
            ) as answer:
                return answer.status, answer.content_type, await answer.read()
        except (ClientError, TimeoutError, ValueError) as err:
            raise NioMateError(f"{type(err).__name__}: {err}") from err

    async def cars(self) -> dict[str, Car]:
        """Return the last reading of every car by its id."""
        status, kind, body = await self._get("/cars")
        if status == HTTPStatus.UNAUTHORIZED:
            raise WrongKey("The key is not valid")
        if status == HTTPStatus.FORBIDDEN:
            raise NoAccount("There is no owner account on this server")
        if kind != "application/json":
            # Versions without this answer show their login page instead.
            raise TooOld(f"Unexpected answer: {status} {kind}")
        if status == HTTPStatus.NOT_FOUND:
            raise TurnedOff("Access for Home Assistant is turned off")
        if status != HTTPStatus.OK:
            raise NioMateError(f"Unexpected answer: {status}")
        try:
            cars = json_loads_object(body)["cars"]
            return {car["car_id"]: car for car in cars}
        except (KeyError, TypeError, ValueError) as err:
            raise TooOld("Unexpected answer") from err

    async def picture(self, car_id: str) -> bytes | None:
        """Return the picture of a car as WebP, or None when there is none."""
        status, kind, body = await self._get(f"/cars/{car_id}/picture")
        return body if status == HTTPStatus.OK and kind.startswith("image/") else None
