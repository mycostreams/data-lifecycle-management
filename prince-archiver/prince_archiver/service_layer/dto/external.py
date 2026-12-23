"""Messages propagating from external systems."""

from pydantic import Json

from .common import CommonImagingEvent, Metadata, SrcDirInfo


class NewImagingEvent(SrcDirInfo, CommonImagingEvent):
    metadata: Json[Metadata] | Metadata
