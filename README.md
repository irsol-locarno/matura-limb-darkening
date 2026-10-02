# Limb Darkening 2026

Code for the limb darkening Matura project: reading and plotting solar
limb-darkening observations, plus LightWeaver synthesis tests.

Find the status of the project and details at http://wiki.irsol.local/index.php/Matura_project:_Temperature_layers_of_the_Sun_revealed_by_limb_darkening

## Installation

### 1. Clone the repository

```bash
git clone git@github.com:irsol-locarno/matura-limb-darkening.git
cd matura-limb-darkening/code
```

### 2. Install dependencies

The project is managed with [uv](https://docs.astral.sh/uv/) and requires
Python >= 3.14 (uv will fetch a suitable interpreter automatically):

```bash
uv sync
```

This creates `.venv` and installs the locked dependencies
(numpy, scipy, matplotlib, astropy, spyder, lightweaver).

## Usage

Run scripts through uv (no need to activate the venv):

```bash
uv run python example_usage.py          # legacy dataset
uv run python example_usage_2026.py     # 2026 dataset (north/south, 'full'/'single')
uv run python example_plotting_2026.py  # plotting example for the 2026 data
```

## Data

Data locations are configured in `wavelength_config.json` (legacy data,
`data/legacy_raw` with `center/` and `limb/` subfolders) and
`wavelength_config_2026.json` (2026 campaign, `data/240914/reduced`, flat
layout). Adjust `data_dir` there if the data lives elsewhere on your machine.
