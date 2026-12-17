"""Optics in the archived metadata, on the message shapes ARETHA and PRINCE send."""

from typing import Any

import pytest

from prince_archiver.service_layer.dto.common import Metadata

VIDEO_CAMERA = "Basler acA2040-90um SN:25100114"
PLATE_CAMERA = "Basler a2A4504-18umBAS SN:40480558"


def _message(model: str, binning: str, **blocks: Any) -> dict[str, Any]:
    return {
        "application": {
            "application": "ArethaSisters",
            "version": "v1.45.9845.17250",
            "user": "Aretha-setup",
        },
        "camera": {
            "model": model,
            "station_name": "B2",
            "exposure_time": 0.025,
            "frame_rate": 5,
            "frame_size": [1024, 1024],
            "bits_per_pixel": 8,
            "binning": binning,
            "gain": 0,
            "gamma": 0.8,
            "intensity": [19.3, 0],
        },
        **blocks,
    }


def _video(**optics: Any) -> dict[str, Any]:
    return {"duration": 1, "location": [7.4365, 27.3703, -2.3244], **optics}


def _stitching(**optics: Any) -> dict[str, Any]:
    return {"last_focused_at": "2026-12-03", "grid_size": [9, 17], **optics}


@pytest.mark.parametrize(
    ("message", "block", "magnification", "pixel_size"),
    [
        (_message(VIDEO_CAMERA, "2x2", video=_video(objective=50)), "video", 50, 0.22),
        (_message(VIDEO_CAMERA, "2x2", video=_video(objective=20)), "video", 20, 0.55),
        (_message(VIDEO_CAMERA, "1x1", video=_video(objective=20)), "video", 20, 0.275),
        (
            _message(VIDEO_CAMERA, "2x2", video=_video(magnification=50)),
            "video",
            50,
            0.22,
        ),
        (_message(VIDEO_CAMERA, "2x2", video=_video()), "video", None, None),
        (
            _message("Unknown SN:1", "2x2", video=_video(objective=50)),
            "video",
            50,
            None,
        ),
        (
            _message(PLATE_CAMERA, "1x1", stitching=_stitching(objective=2)),
            "stitching",
            2,
            1.37,
        ),
        (
            _message(PLATE_CAMERA, "1x1", stitching=_stitching()),
            "stitching",
            None,
            None,
        ),
    ],
)
def test_optics_survive_to_the_archived_json(
    message: dict[str, Any],
    block: str,
    magnification: float | None,
    pixel_size: float | None,
):
    # The message is dumped and parsed again between ingestion and export.
    once = Metadata.model_validate(message).model_dump(mode="json")
    archived = Metadata.model_validate(once).model_dump(mode="json")

    assert archived[block]["magnification"] == magnification
    assert archived["image_pixel_size_um"] == pytest.approx(pixel_size)
