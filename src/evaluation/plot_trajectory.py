import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import matplotlib.pyplot as plt
import numpy as np
import torch

from src.evaluation.evaluate_trajectory import align_trajectories
from src.entities.datasets import get_dataset
from src.utils.io_utils import load_config


def get_args():
    parser = argparse.ArgumentParser(description="Plot GT vs estimated trajectory")
    parser.add_argument("checkpoint_path", type=str, nargs="?", default="")
    parser.add_argument("--config_path", type=str, default="")
    parser.add_argument("--output", type=str, default="")
    return parser.parse_args()


def plot_trajectory(checkpoint_path: Path, config_path: Path, output: str):
    config = load_config(config_path)
    dataset = get_dataset(config["dataset_name"])({**config["data"], **config["cam"]})

    gt_poses = np.array(dataset.poses)
    estimated_c2w = torch.load(checkpoint_path / "estimated_c2w.ckpt", map_location="cpu").numpy()

    n = min(len(gt_poses), len(estimated_c2w))
    gt_poses = gt_poses[:n]
    estimated_c2w = estimated_c2w[:n]

    valid = ~np.any(np.isnan(gt_poses) | np.isinf(gt_poses), axis=(1, 2))
    gt_poses = gt_poses[valid]
    estimated_c2w = estimated_c2w[valid]

    gt_t = gt_poses[:, :3, 3]
    est_t = estimated_c2w[:, :3, 3]
    est_t_aligned = align_trajectories(est_t, gt_t)

    ate_rmse = np.sqrt(np.mean(np.sum((est_t - gt_t) ** 2, axis=1)))
    ate_rmse_aligned = np.sqrt(np.mean(np.sum((est_t_aligned - gt_t) ** 2, axis=1)))

    fig = plt.figure(figsize=(16, 4))

    view_pairs = [("XY", 0, 1, "X", "Y"), ("XZ", 0, 2, "X", "Z"), ("YZ", 1, 2, "Y", "Z")]
    for i, (title, xi, yi, xlabel, ylabel) in enumerate(view_pairs):
        ax = fig.add_subplot(1, 4, i + 1)
        ax.scatter(gt_t[:, xi], gt_t[:, yi], s=4, color="green", label="GT", zorder=3)
        ax.scatter(est_t[:, xi], est_t[:, yi], s=4, color="orange", label=f"Est (RMSE={ate_rmse*100:.1f}cm)")
        ax.scatter(est_t_aligned[:, xi], est_t_aligned[:, yi], s=4, color="steelblue",
                   label=f"Est aligned (RMSE={ate_rmse_aligned*100:.1f}cm)")
        ax.plot(gt_t[:, xi], gt_t[:, yi], color="green", linewidth=0.8, alpha=0.5)
        ax.plot(est_t[:, xi], est_t[:, yi], color="orange", linewidth=0.8, alpha=0.5)
        ax.plot(est_t_aligned[:, xi], est_t_aligned[:, yi], color="steelblue", linewidth=0.8, alpha=0.5)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.set_aspect("equal")
        ax.legend(fontsize=6)

    ax3d = fig.add_subplot(1, 4, 4, projection="3d")
    ax3d.plot(gt_t[:, 0], gt_t[:, 1], gt_t[:, 2], color="green", linewidth=1, label="GT")
    ax3d.plot(est_t[:, 0], est_t[:, 1], est_t[:, 2], color="orange", linewidth=1, label="Est")
    ax3d.plot(est_t_aligned[:, 0], est_t_aligned[:, 1], est_t_aligned[:, 2],
              color="steelblue", linewidth=1, label="Est aligned")
    ax3d.set_xlabel("X")
    ax3d.set_ylabel("Y")
    ax3d.set_zlabel("Z")
    ax3d.set_title("3D")
    ax3d.legend(fontsize=6)

    scene = config["data"]["scene_name"]
    fig.suptitle(f"{scene} — {n} frames", fontsize=11)
    plt.tight_layout()

    out_path = Path(output) if output else checkpoint_path / "trajectory_plot.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(str(out_path), dpi=200)
    print(f"Saved to {out_path}")


if __name__ == "__main__":
    args = get_args()
    config_path = Path(args.config_path) if args.config_path else None
    checkpoint_path = Path(args.checkpoint_path) if args.checkpoint_path else (
        config_path.parent if config_path else Path("."))
    if config_path is None:
        config_path = checkpoint_path / "config.yaml"
    plot_trajectory(checkpoint_path, config_path, args.output)
