# SPDX-FileCopyrightText: 2022-2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Types."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum

URL = str
"""Type to indicate that an URL is necessary."""

CampusOnlineID = str
"""Type to indicate that the campus online id of the record is necessary.

It will not have a special schema.
"""


class CampusOnlineStatus(Enum):
    """Type to indicate the status of the record in the campus online system.

    The value could be either ARCH (archived) or PUB (published).
    """

    ARCHIVED = "ARCHIVED"
    PUBLISHED = "PUBLISHED"


FilePath = str
"""The path to the file on the local machine."""


@dataclass(frozen=True)
class Embargo:
    """The class is for the embargo management."""

    start: datetime | None = None
    end: datetime | None = None

    @property
    def end_date(self) -> str:
        """Calculate str date in format %Y-%m-%d."""
        if not self.end:
            msg = "embargo end isn't set."
            raise RuntimeError(msg)
        return self.end.strftime("%Y-%m-%d")

    def __bool__(self) -> bool:
        """Check if values are set, otherwise return is false."""
        return bool(self.start and self.end)


@dataclass
class ThesesFilter:
    """Filter dataclass."""

    milestone: list[str]
    modified_after: str

    def to_dict(self) -> dict:
        """To dict."""
        return {
            "milestone": self.milestone,
            "modified_after": self.modified_after,
        }
