# SPDX-FileCopyrightText: 2024-2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""API."""

from datetime import date as Date
from typing import cast

from jq import compile as jq_compile

from ..types import CampusOnlineID, CampusOnlineStatus, FilePath, ThesesFilter
from .models import CampusOnlineConnection, CampusOnlineToken


class CampusOnlineAPI:
    """Campus online record."""

    connection_cls = CampusOnlineConnection

    def __init__(self, endpoint: str, token: CampusOnlineToken) -> None:
        """Construct."""
        self.connection = self.connection_cls(endpoint, token)

    def fetch_ids(self, theses_filter: ThesesFilter) -> list[CampusOnlineID]:
        """Fetch ids."""
        return cast(
            list[CampusOnlineID],
            self.connection.get(
                params=theses_filter.to_dict(),
                selector=".items[].publicationUid",
            ),
        )

    def get_document_store_uid(self, campusonline_id: CampusOnlineID) -> str:
        """Get file URL."""
        metadata = self.get_metadata(campusonline_id)
        selector = (
            '.documents[] | select(.documentTypeKey == "VOLLTEXT") | .documentStoreUid'
        )
        return cast(str, jq_compile(selector).input_value(metadata).first())

    def get_metadata(self, campusonline_id: CampusOnlineID) -> dict:
        """Get Metadata."""
        return cast(dict, self.connection.get(path=campusonline_id, selector="."))

    def download_file(self, campusonline_id: CampusOnlineID) -> FilePath:
        """Download files from campus online by campusonline_id."""
        document_store_uid = self.get_document_store_uid(campusonline_id)
        file_url_path = f"{campusonline_id}/documents/{document_store_uid}"
        file_path = f"/tmp/{campusonline_id}.pdf"  # noqa: S108
        self.connection.store_file_temporarily(file_url_path, file_path)
        return file_path

    def set_status(
        self,
        cms_id: CampusOnlineID,
        status: CampusOnlineStatus,
        date: Date,
    ) -> bool:
        """Set status."""
        path = f"{cms_id}/release-status"
        data = {
            "releaseStatus": status,
            "effectiveDate": str(date),
        }

        self.connection.put(path=path, data=data)
        return True
