from limb_darkening_data import LimbDarkeningData
import matplotlib.pyplot as plt
from pathlib import Path

data = LimbDarkeningData()

wavelength = "4416.68"

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

data.plot_limb_data(wavelength, 0.3, ax=axes[0, 0])

data.plot_center_for_mu(wavelength, 0.3, ax=axes[0, 1])

data.plot_all_center_data(wavelength, ax=axes[1, 0])

data.plot_all_limb_data(wavelength, ax=axes[1, 1])

plt.tight_layout()

figures_dir = Path("/data/mdata/projects/matura_projects/limb_darkening_2026/figures")
figures_dir.mkdir(parents=True, exist_ok=True)

output_path = figures_dir / f"example_plotting_{wavelength}.png"
plt.savefig(output_path, dpi=150, bbox_inches='tight')
print(f"Plots saved to {output_path}")

plt.show()
