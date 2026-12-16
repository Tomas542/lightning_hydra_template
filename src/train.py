"""Train the dummy linear classifier."""

import logging
from pathlib import Path

import hydra
import lightning.pytorch as L
from lightning.pytorch.callbacks import ModelCheckpoint
from omegaconf import DictConfig

from utils import get_callbacks, get_loggers, get_metrics, resolve_ckpt_path, silence_lightning_tips

log = logging.getLogger(__name__)


def best_model_path(trainer: L.Trainer) -> str | None:
    """Return the checkpoint the ``ModelCheckpoint`` callback scored best.

    Args:
        trainer (L.Trainer): Fitted trainer.

    Returns:
        Path Lightning recorded for the best checkpoint. It is ``None`` when no such callback is attached or nothing
        was saved, and the test loop then uses the weights in memory.

    """
    callback = trainer.checkpoint_callback
    if not isinstance(callback, ModelCheckpoint):
        log.info("No ModelCheckpoint callback is attached, testing the weights in memory")
        return None
    if not callback.best_model_path:
        log.info("No checkpoint was saved, testing the weights in memory")
        return None
    log.info("Testing the best checkpoint %s", callback.best_model_path)
    return callback.best_model_path


@hydra.main(version_base="1.3", config_path="../configs", config_name="main.yaml")
def main(cfg: DictConfig) -> None:
    """Fit the model, then test the checkpoint with the best monitored metric.

    A set ``ckpt_path`` resumes training from that split checkpoint. Weights, optimizer state, and epoch progress are
    restored. ``max_epochs`` still comes from this run's config.

    Args:
        cfg (DictConfig): Composed Hydra configuration.

    """
    silence_lightning_tips()
    if cfg.get("seed") is not None:
        # ``workers`` seeds the DataLoader workers too, so random augmentations repeat from run to run
        L.seed_everything(cfg.seed, workers=True)
        log.info("Seed set to %s", cfg.seed)

    loggers = get_loggers(cfg.logger)
    callbacks = get_callbacks(cfg.callbacks)
    metrics = get_metrics(cfg.metrics)
    lightning_module = hydra.utils.instantiate(cfg.lightning_module, metrics=metrics)
    datamodule = hydra.utils.instantiate(cfg.datamodule)
    trainer: L.Trainer = hydra.utils.instantiate(cfg.trainer, logger=loggers, callbacks=callbacks)
    ckpt_path = resolve_ckpt_path(cfg.get("ckpt_path"), Path(hydra.utils.get_original_cwd()))
    if ckpt_path is None:
        log.info("Starting from randomly initialized weights")
    else:
        log.info("Resuming from %s", ckpt_path)

    trainer.fit(model=lightning_module, datamodule=datamodule, ckpt_path=ckpt_path)
    trainer.test(model=lightning_module, datamodule=datamodule, ckpt_path=best_model_path(trainer))


if __name__ == "__main__":
    main()
