<h1 align="center">RawSLAM: Gaussian-SLAM</h1>

<p align="center">
    <a href="https://scholar.google.com/citations?user=vg4rVmUAAAAJ&hl=es"><strong>Marina Orozco González</strong></a>
    ·
    <a href="https://scholar.google.es/citations?user=BNdMkI8AAAAJ&hl=es"><strong>Luis Merino</strong></a>
  </p>
  <p align="center"><a href="https://robotics.upo.es/">Service Robotics Lab</a> · Universidad Pablo de Olavide</p>

<h3 align="center">3DV 2027</h3>
<h3 align="center">
  <a href="https://arxiv.org/abs/2609.20589">Paper</a> |
  <a href="https://huggingface.co/datasets/marinaog00/RawSLAM">Dataset</a> |
  <a href="https://github.com/marinaog/RawSLAM">Main repository</a> |
  <a href="https://marinaog.github.io/RawSLAM/">Project Page</a>
</h3>

<p align="center">
This repository contains the version of <a href="https://github.com/VladimirYugay/Gaussian-SLAM">Gaussian-SLAM</a> used as a baseline in our paper <a href="https://arxiv.org/abs/2609.20589">RawSLAM: Online HDR Gaussian SLAM from Linear Radiance</a> (3DV'27).
It runs Gaussian-SLAM on the RawSLAM dataset, both on standard 8-bit LDR images and on 16-bit linear HDR images with our HDR module (log-space colours and bit-depth-aware rasterization).
</p>
<br>

> [!NOTE]
> This repository is one part of the RawSLAM project: it contains our adaptation of [Gaussian-SLAM](https://github.com/VladimirYugay/Gaussian-SLAM).
> Our method ([RawSLAM-MonoGS](https://github.com/marinaog/RawSLAM-MonoGS)), the other baselines and the code used to record the dataset
> are listed in the [main repository](https://github.com/marinaog/RawSLAM).

---

## 1. Clone the repository

```bash
git clone https://github.com/marinaog/RawSLAM-Gaussian-SLAM.git
cd RawSLAM-Gaussian-SLAM
```

## 2. Install

Export the paths of `gcc` and `g++` (find them with `which gcc` and `which g++`), then create the conda environment:

```bash
export CC=<gcc path>
export CXX=<g++ path>
conda env create -f environment.yml
conda activate gslam
```

`environment.yml` installs our HDR rasterizer, [RawSLAM-gaussian_rasterizer](https://github.com/marinaog/RawSLAM-gaussian_rasterizer),
at the commit used in the paper.

## 3. Weights & Biases

The configurations log to [Weights & Biases](https://wandb.ai) (`use_wandb: True` in `configs/RawSLAM/rawslam.yaml`).
Either log in with `export WANDB_API_KEY=<your_key>`, or turn logging off:

```bash
export DISABLE_WANDB=true
```

## 4. Prepare the RawSLAM dataset

Download the dataset and extract the HDR and LDR images as described in
[RawSLAM-MonoGS](https://github.com/marinaog/RawSLAM-MonoGS#4-prepare-the-rawslam-dataset).
This gives one folder per scene with `raw_linear_sRGB/` (HDR), `sRGB/` (LDR), `depth/` and `groundtruth.txt`.

Link your extracted dataset into the repository:

```bash
ln -s /path/to/datasets/rawslam datasets/rawslam
```

## 5. Run

All runs use `run_slam.py` with a configuration file from `configs/RawSLAM/`:

| Pipeline | Input | Config |
|---|---|---|
| Gaussian-SLAM | 8-bit LDR | `configs/RawSLAM/bottles/bottles_srgb.yaml` |
| Gaussian-SLAM + HDR module | 16-bit linear HDR | `configs/RawSLAM/bottles/bottles_raw_logexp.yaml` |

All scenes share the same camera and settings (`configs/RawSLAM/rawslam.yaml`), so the same configurations run every scene:
pass the scene folder with `--input_path` and where to save the results with `--output_path`.

Example on the *kitchen* scene:

```bash
# LDR
python run_slam.py configs/RawSLAM/bottles/bottles_srgb.yaml \
  --input_path datasets/rawslam/kitchen --output_path output/RawSLAM/kitchen/kitchen_srgb

# HDR module
python run_slam.py configs/RawSLAM/bottles/bottles_raw_logexp.yaml \
  --input_path datasets/rawslam/kitchen --output_path output/RawSLAM/kitchen/kitchen_raw_logexp
```

The scenes are `bottles`, `boxes`, `cabin`, `candles`, `christmas`, `coat_rack`, `coffee`, `kitchen`, `nerdy_robot` and `small_city`.

The evaluation (ATE RMSE and rendering metrics) runs automatically at the end and is saved in the output folder.
A suffix `_2`, `_3`, … is added when the output folder already exists, so repeated runs do not overwrite each other.

## Citation

If you use this code or the dataset, please cite:

```bibtex
@inproceedings{orozco2027rawslam,
  title     = {{RawSLAM}: Online {HDR} Gaussian {SLAM} from Linear Radiance},
  author    = {Orozco Gonz{\'a}lez, Marina and Merino, Luis},
  booktitle = {International Conference on 3D Vision (3DV)},
  year      = {2027}
}
```

and the work this code is built on:

```bibtex
@misc{yugay2023gaussianslam,
  title         = {Gaussian-SLAM: Photo-realistic Dense SLAM with Gaussian Splatting},
  author        = {Vladimir Yugay and Yue Li and Theo Gevers and Martin R. Oswald},
  year          = {2023},
  eprint        = {2312.10070},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CV}
}
```

## License

This code is derived from Gaussian-SLAM and is released under the same license, see [LICENSE](LICENSE).

---

The original README of Gaussian-SLAM can be found in the original repository: [VladimirYugay/Gaussian-SLAM](https://github.com/VladimirYugay/Gaussian-SLAM).
