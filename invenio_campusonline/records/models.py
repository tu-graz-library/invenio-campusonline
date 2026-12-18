# SPDX-FileCopyrightText: 2024-2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Models."""

from pathlib import Path
from shutil import copyfileobj
from typing import cast

from jq import compile as jq_compile
from requests import ReadTimeout, get, post, put

from ..types import (
    URL,
    FilePath,
)


class CampusOnlineRESTError(Exception):
    """Campus Online Rest API error class."""

    def __init__(self, code: int, msg: str) -> None:
        """Create CampusOnline rest error."""
        super().__init__(f"CampusOnline REST error code={code} msg='{msg}'")


class CampusOnlineConnection:
    """Campusonline connection."""

    def __init__(self, endpoint: str, token: CampusOnlineToken | None = None) -> None:
        """Construct."""
        self.endpoint = endpoint
        self.token = token

    @property
    def headers(self) -> dict:
        """Headers."""
        return {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }


    def post(
        self,
        data: dict,
        *,
        path: str | None = None,
        headers: dict[str, str] | None = None,
        selector: str = ".",  # returns the json as it is
    ) -> list | dict | str:
        """Post."""
        headers = headers or {}
        endpoint = f"{self.endpoint}/{path}" if path else self.endpoint

        try:
            response = post(
                endpoint,
                data=data,
                headers=headers,
                timeout=10,
            )
        except ReadTimeout as exc:
            raise CampusOnlineRESTError(code=550, msg=str(exc)) from exc

        # TODO:
        # not sure, if this can raise valid exceptions which should be handled
        # here directly. probably they only raise exceptions for cases which
        # should be thought of in the development process
        return cast(
            list | dict | str,
            jq_compile(selector).input_value(response.json()).first(),
        )

    def get(
        self,
        *,
        path: str | None = None,
        params: dict | None = None,
        headers: dict[str, str] | None = None,
        selector: str = ".",
    ) -> list | dict | str:
        """Get."""
        params = params or {}
        headers = headers or self.headers
        endpoint = f"{self.endpoint}/{path}" if path else self.endpoint

        try:
            response = get(
                endpoint,
                params=params,
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
        except ReadTimeout as exc:
            raise CampusOnlineRESTError(code=550, msg=str(exc)) from exc

        return cast(
            list | dict | str,
            jq_compile(selector).input_value(response.json()).first(),
        )

    def put(
        self,
        *,
        path: str,
        data: dict,
    ) -> dict:
        """Put."""
        endpoint = f"{self.endpoint}/{path}" if path else self.endpoint

        try:
            response = put(
                endpoint,
                data=data,
                headers=self.headers,
                timeout=10,
            )
            response.raise_for_status()
        except ReadTimeout as exc:
            raise CampusOnlineRESTError(code=550, msg=str(exc)) from exc

        return cast(dict, response.json())

    def store_file_temporarily(self, file_url_path: URL, file_path: FilePath) -> None:
        """Store the file referenced by url to the local file path."""
        file_url = f"{self.endpoint}/{file_url_path}"
        with get(file_url, stream=True, headers=self.headers, timeout=10) as response:
            with Path(file_path).open("wb") as fp:
                copyfileobj(response.raw, fp)


class CampusOnlineToken:
    """Token."""

    connection_cls = CampusOnlineConnection

    def __init__(self, client_id: str, client_secret: str, endpoint: str) -> None:
        """Construct."""
        self.data = {
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
        }
        self.selector = ".acess_token"
        self.connection = self.connection_cls(endpoint=endpoint)

    def __str__(self) -> str:
        """Realize the token."""
        return cast(str, self.connection.post(self.data, selector=self.selector))
