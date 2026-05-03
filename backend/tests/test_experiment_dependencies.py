import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from backend.app.experiments import dependencies


def test_validate_experiment_and_draw_rejects_zero_reward(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A binary failure reward of 0 still means the draw was already updated."""

    async def fake_get_experiment_by_id_from_db(**kwargs: object) -> SimpleNamespace:
        return SimpleNamespace(experiment_id=1)

    async def fake_get_draw_by_id(**kwargs: object) -> SimpleNamespace:
        return SimpleNamespace(draw_id="draw-1", experiment_id=1, reward=0.0)

    monkeypatch.setattr(
        dependencies,
        "get_experiment_by_id_from_db",
        fake_get_experiment_by_id_from_db,
    )
    monkeypatch.setattr(dependencies, "get_draw_by_id", fake_get_draw_by_id)

    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(
            dependencies.validate_experiment_and_draw(
                experiment_id=1,
                draw_id="draw-1",
                workspace_id=1,
                asession=None,
            )
        )

    assert exc_info.value.status_code == 400
    assert "already been updated" in exc_info.value.detail
