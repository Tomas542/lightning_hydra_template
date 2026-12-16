"""Tests for the checkpoint choice after training."""

from pathlib import Path

import lightning.pytorch as L
import pytest
from lightning.pytorch.callbacks import ModelCheckpoint

from train import best_model_path

# A CPU trainer on a machine with a GPU warns that the GPU stays unused, and warnings are errors here
pytestmark = pytest.mark.filterwarnings(
    "ignore:GPU available but not used:lightning.fabric.utilities.warnings.PossibleUserWarning",
)


def test_best_model_path_is_the_checkpoint_scored_best(tmp_path: Path) -> None:
    """The test loop receives the path the checkpointer recorded."""
    trainer = L.Trainer(accelerator="cpu", devices=1, logger=False, max_epochs=1)
    callback = trainer.checkpoint_callback
    assert isinstance(callback, ModelCheckpoint)
    recorded = str(tmp_path / "epoch=0-step=8.ckpt")
    callback.best_model_path = recorded

    assert best_model_path(trainer) == recorded


def test_best_model_path_is_none_before_a_checkpoint_is_saved() -> None:
    """Nothing saved yet means the weights in memory are tested."""
    trainer = L.Trainer(accelerator="cpu", devices=1, logger=False, max_epochs=1)

    assert best_model_path(trainer) is None


def test_best_model_path_is_none_when_checkpointing_is_off() -> None:
    """Checkpointing disabled means the weights in memory are tested."""
    trainer = L.Trainer(accelerator="cpu", devices=1, logger=False, enable_checkpointing=False, max_epochs=1)

    assert best_model_path(trainer) is None
