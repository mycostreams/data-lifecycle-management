from datetime import datetime
from pathlib import Path
from typing import Annotated
from uuid import UUID

from pydantic import AliasChoices, AwareDatetime, BaseModel, Field, computed_field

from prince_archiver.definitions import Algorithm, EventType, System

# Sensor pitch in um, before magnification. Mirrors pipeline_steps/optics.py.
SENSOR_PIXEL_SIZE_UM = {
    "Basler acA4112-20um": 3.45,
    "Basler a2A4504-18umBAS": 2.74,
    "Basler acA4112-30um": 3.45,
    "Basler acA2040-90um": 5.5,
}

# ARETHA sends this as "objective"
Magnification = Annotated[
    float | None,
    Field(validation_alias=AliasChoices("magnification", "objective")),
]


class CommonImagingEvent(BaseModel):
    ref_id: UUID
    experiment_id: str
    timestamp: AwareDatetime
    type: EventType = Field(default=EventType.STITCH)
    system: System = Field(default=System.PRINCE)


class Application(BaseModel):
    application: str
    version: str
    user: str


class Camera(BaseModel):
    model: str
    station_name: str
    exposure_time: float
    frame_rate: float | None
    frame_size: tuple[int, int] | None
    binning: str
    gain: float | None
    gamma: float | None
    intensity: list[float]
    bits_per_pixel: float
    pixel_size: float | None = None


class Stitching(BaseModel):
    last_focused_at: datetime | None
    grid_size: tuple[int, int]
    magnification: Magnification = None


class Video(BaseModel):
    duration: int
    location: tuple[float, float, float]
    magnification: Magnification = None
    vid_type: str | None = None
    video_nr: int | None = None


class Metadata(BaseModel):
    application: Application
    camera: Camera
    stitching: Stitching | None = None
    video: Video | None = None

    @computed_field  # type: ignore[misc]
    @property
    def sensor_pixel_size_um(self) -> float | None:
        return SENSOR_PIXEL_SIZE_UM.get(self.camera.model.partition(" SN:")[0].strip())

    @computed_field  # type: ignore[misc]
    @property
    def image_pixel_size_um(self) -> float | None:
        """um/px of the recorded image; None (never a guess) if an input is missing."""
        pitch = self.sensor_pixel_size_um
        optics = self.video or self.stitching
        magnification = optics and optics.magnification
        binning = self.camera.binning.split("x")[0]
        if not (pitch and magnification and binning.isdigit()):
            return None
        return pitch / magnification * int(binning)


class SrcDirInfo(BaseModel):
    local_path: Path
    img_count: int


class Checksum(BaseModel):
    hex: str
    algorithm: Algorithm = Algorithm.SHA256
