import json
from pathlib import Path
from typing import Optional, List, Dict
import numpy as np
from scipy.io import readsav
import matplotlib.pyplot as plt


class LimbDarkeningData:
    
    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent / "wavelength_config.json"
        
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.data_dir = Path(self.config["data_dir"])
        self.wavelengths = self.config["wavelengths"]
        self.mu_values = self.config["mu_values"]
        self.center_sequence = self.config["center_sequence"]
        
        self._cache = {}
    
    def get_available_wavelengths(self) -> List[str]:
        return sorted(self.wavelengths.keys())
    
    def _read_dat_file(self, filepath: Path) -> np.ndarray:
        if str(filepath) in self._cache:
            return self._cache[str(filepath)]
        
        data_dict = readsav(str(filepath))
        
        key = list(data_dict.keys())[0]
        data = data_dict[key]
        
        self._cache[str(filepath)] = data
        return data
    
    def get_limb_data(self, wavelength: str, mu: float) -> np.ndarray:
        if wavelength not in self.wavelengths:
            raise ValueError(f"Wavelength {wavelength} not found in config")
        
        if mu not in self.mu_values:
            raise ValueError(f"mu={mu} not valid. Must be one of {self.mu_values}")
        
        mu_index = self.mu_values.index(mu)
        limb_files = self.wavelengths[wavelength]["limb"]
        
        if mu_index >= len(limb_files):
            raise ValueError(f"No data for wavelength {wavelength} at mu={mu}")
        
        filename = limb_files[mu_index]
        filepath = self.data_dir / "limb" / filename
        
        return self._read_dat_file(filepath)
    
    def get_center_data(self, wavelength: str, center_index: int) -> np.ndarray:
        if wavelength not in self.wavelengths:
            raise ValueError(f"Wavelength {wavelength} not found in config")
        
        if center_index < 1 or center_index > 5:
            raise ValueError(f"center_index must be between 1 and 5")
        
        center_files = self.wavelengths[wavelength]["center"]
        filename = center_files[center_index - 1]
        filepath = self.data_dir / "center" / filename
        
        return self._read_dat_file(filepath)
    
    def get_center_for_mu(self, wavelength: str, mu: float) -> np.ndarray:
        if mu not in self.mu_values:
            raise ValueError(f"mu={mu} not valid. Must be one of {self.mu_values}")
        
        mu_index = self.mu_values.index(mu)
        
        center_mapping = {
            0: 1,
            1: 2,
            2: 2,
            3: 3,
            4: 3,
            5: 4,
            6: 4,
            7: 5,
            8: 5
        }
        
        center_index = center_mapping[mu_index]
        return self.get_center_data(wavelength, center_index)
    
    def get_all_limb_data(self, wavelength: str) -> Dict[float, np.ndarray]:
        return {mu: self.get_limb_data(wavelength, mu) for mu in self.mu_values}
    
    def get_all_center_data(self, wavelength: str) -> Dict[int, np.ndarray]:
        return {i: self.get_center_data(wavelength, i) for i in range(1, 6)}
    
    def get_wavelength_dataset(self, wavelength: str) -> Dict:
        return {
            "wavelength": wavelength,
            "limb": self.get_all_limb_data(wavelength),
            "center": self.get_all_center_data(wavelength)
        }
    
    def clear_cache(self):
        self._cache.clear()
    
    def plot_limb_data(self, wavelength: str, mu: float, ax=None, **kwargs):
        data = self.get_limb_data(wavelength, mu)
        
        if ax is None:
            fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.plot(data, **kwargs)
        ax.set_xlabel('Pixel')
        ax.set_ylabel('Intensity')
        ax.set_title(f'Limb Data: {wavelength} Å, μ={mu}')
        ax.grid(True, alpha=0.3)
        
        return ax
    
    def plot_center_data(self, wavelength: str, center_index: int, ax=None, **kwargs):
        data = self.get_center_data(wavelength, center_index)
        
        if ax is None:
            fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.plot(data, **kwargs)
        ax.set_xlabel('Pixel')
        ax.set_ylabel('Intensity')
        ax.set_title(f'Center Data: {wavelength} Å, c{center_index}')
        ax.grid(True, alpha=0.3)
        
        return ax
    
    def plot_center_for_mu(self, wavelength: str, mu: float, ax=None, **kwargs):
        data = self.get_center_for_mu(wavelength, mu)
        mu_index = self.mu_values.index(mu)
        center_mapping = {0: 1, 1: 2, 2: 2, 3: 3, 4: 3, 5: 4, 6: 4, 7: 5, 8: 5}
        center_index = center_mapping[mu_index]
        
        if ax is None:
            fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.plot(data, **kwargs)
        ax.set_xlabel('Pixel')
        ax.set_ylabel('Intensity')
        ax.set_title(f'Center Data for μ={mu}: {wavelength} Å, c{center_index}')
        ax.grid(True, alpha=0.3)
        
        return ax
    
    def plot_all_limb_data(self, wavelength: str, ax=None):
        all_data = self.get_all_limb_data(wavelength)
        
        if ax is None:
            fig, ax = plt.subplots(figsize=(12, 8))
        
        for mu, data in all_data.items():
            ax.plot(data, label=f'μ={mu}', alpha=0.7)
        
        ax.set_xlabel('Pixel')
        ax.set_ylabel('Intensity')
        ax.set_title(f'All Limb Data: {wavelength} Å')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        return ax
    
    def plot_all_center_data(self, wavelength: str, ax=None):
        all_data = self.get_all_center_data(wavelength)

        if ax is None:
            fig, ax = plt.subplots(figsize=(12, 8))

        for i, data in all_data.items():
            ax.plot(data, label=f'c{i}', alpha=0.7)

        ax.set_xlabel('Pixel')
        ax.set_ylabel('Intensity')
        ax.set_title(f'All Center Data: {wavelength} Å')
        ax.legend()
        ax.grid(True, alpha=0.3)

        return ax


class LimbDarkeningData2026:
    """
    Reader for the 2026 observing campaign (single wavelength, 4384).

    Differences to LimbDarkeningData:
      * the 'si' arrays are 2-D, so limb data is reduced with a `mode`:
          - 'full'   : average over the whole second dimension
          - 'single' : average 10 pixels around the centre of the
                       second dimension
      * center measurements are ALWAYS averaged 'full'
      * each wavelength was observed on both limbs; the side is selected
        with `side` ('north' or 'south'), either at construction or per call
      * all files live directly in data_dir (no limb/center subfolders)

    File layout for 4384:
      north limb    : m1, m3, m4, m6, m7, m9, m10, m12, m13  (mu=0.1 ... 0.9)
      north centers : m2, m5, m8, m11, m14                   (c1 ... c5)
      south limb    : m15, m17, m18, m20, m21, m23, m24, m26, m27
      south centers : m16, m19, m22, m25, m28
    """

    VALID_SIDES = ('north', 'south')

    # mu index -> center index (c1..c5), identical for both sides
    MU_CENTER_MAP = {0: 1, 1: 1, 2: 2, 3: 2, 4: 3, 5: 3, 6: 4, 7: 4, 8: 5}

    def __init__(self, config_path: Optional[str] = None, side: str = 'north'):
        if config_path is None:
            config_path = Path(__file__).parent / "wavelength_config_2026.json"

        with open(config_path, 'r') as f:
            self.config = json.load(f)

        self.data_dir = Path(self.config["data_dir"])
        self.data_key = self.config.get("data_key", "si")
        self.wavelengths = self.config["wavelengths"]
        self.mu_values = self.config["mu_values"]
        self.center_sequence = self.config["center_sequence"]

        self._cache = {}

        self.side = self._resolve_side(side)

    def _resolve_side(self, side: Optional[str]) -> str:
        side = side if side is not None else getattr(self, 'side', None)
        if side not in self.VALID_SIDES:
            raise ValueError(f"side must be one of {self.VALID_SIDES}, got {side!r}")
        return side

    def get_available_wavelengths(self) -> List[str]:
        return sorted(self.wavelengths.keys())

    def get_available_sides(self, wavelength: str) -> List[str]:
        if wavelength not in self.wavelengths:
            raise ValueError(f"Wavelength {wavelength} not found in config")
        return sorted(self.wavelengths[wavelength].keys())

    def _read_dat_file(self, filepath: Path) -> np.ndarray:
        """Read and cache the raw 2-D 'si' array (no reduction applied)."""
        if str(filepath) not in self._cache:
            data_dict = readsav(str(filepath))
            self._cache[str(filepath)] = data_dict[self.data_key]
        return self._cache[str(filepath)]

    @staticmethod
    def _reduce_2d(data: np.ndarray, mode: str) -> np.ndarray:
        if mode == 'full':
            return data.mean(axis=0)
        if mode == 'single':
            c = data.shape[1] // 2
            return data[:, c - 5:c + 5].mean(axis=0)
        raise ValueError(f"mode must be 'full' or 'single', got {mode!r}")

    def get_limb_data(self, wavelength: str, mu: float, mode: str = 'full',
                      side: Optional[str] = None) -> np.ndarray:
        if wavelength not in self.wavelengths:
            raise ValueError(f"Wavelength {wavelength} not found in config")

        if mu not in self.mu_values:
            raise ValueError(f"mu={mu} not valid. Must be one of {self.mu_values}")

        side = self._resolve_side(side)
        mu_index = self.mu_values.index(mu)
        limb_files = self.wavelengths[wavelength][side]["limb"]

        if mu_index >= len(limb_files):
            raise ValueError(f"No data for wavelength {wavelength} at mu={mu}")

        filepath = self.data_dir / limb_files[mu_index]
        return self._reduce_2d(self._read_dat_file(filepath), mode)

    def get_center_data(self, wavelength: str, center_index: int,
                        side: Optional[str] = None) -> np.ndarray:
        if wavelength not in self.wavelengths:
            raise ValueError(f"Wavelength {wavelength} not found in config")

        side = self._resolve_side(side)
        center_files = self.wavelengths[wavelength][side]["center"]
        if center_index < 1 or center_index > len(center_files):
            raise ValueError(f"center_index must be between 1 and {len(center_files)}")

        filepath = self.data_dir / center_files[center_index - 1]
        return self._reduce_2d(self._read_dat_file(filepath), 'full')

    def get_center_for_mu(self, wavelength: str, mu: float,
                          side: Optional[str] = None) -> np.ndarray:
        if mu not in self.mu_values:
            raise ValueError(f"mu={mu} not valid. Must be one of {self.mu_values}")

        center_index = self.MU_CENTER_MAP[self.mu_values.index(mu)]
        return self.get_center_data(wavelength, center_index, side)

    def get_all_limb_data(self, wavelength: str, mode: str = 'full',
                          side: Optional[str] = None) -> Dict[float, np.ndarray]:
        return {mu: self.get_limb_data(wavelength, mu, mode, side) for mu in self.mu_values}

    def get_all_center_data(self, wavelength: str,
                            side: Optional[str] = None) -> Dict[int, np.ndarray]:
        side = self._resolve_side(side)
        n_centers = len(self.wavelengths[wavelength][side]["center"])
        return {i: self.get_center_data(wavelength, i, side) for i in range(1, n_centers + 1)}

    def get_wavelength_dataset(self, wavelength: str, mode: str = 'full',
                               side: Optional[str] = None) -> Dict:
        side = self._resolve_side(side)
        return {
            "wavelength": wavelength,
            "side": side,
            "limb": self.get_all_limb_data(wavelength, mode, side),
            "center": self.get_all_center_data(wavelength, side)
        }

    def clear_cache(self):
        self._cache.clear()

    def plot_limb_data(self, wavelength: str, mu: float, mode: str = 'full',
                       side: Optional[str] = None, ax=None, **kwargs):
        side = self._resolve_side(side)
        data = self.get_limb_data(wavelength, mu, mode, side)

        if ax is None:
            fig, ax = plt.subplots(figsize=(10, 6))

        ax.plot(data, **kwargs)
        ax.set_xlabel('Pixel')
        ax.set_ylabel('Intensity')
        ax.set_title(f'Limb Data: {wavelength} Å, μ={mu} ({side}, {mode})')
        ax.grid(True, alpha=0.3)

        return ax

    def plot_center_data(self, wavelength: str, center_index: int,
                         side: Optional[str] = None, ax=None, **kwargs):
        side = self._resolve_side(side)
        data = self.get_center_data(wavelength, center_index, side)

        if ax is None:
            fig, ax = plt.subplots(figsize=(10, 6))

        ax.plot(data, **kwargs)
        ax.set_xlabel('Pixel')
        ax.set_ylabel('Intensity')
        ax.set_title(f'Center Data: {wavelength} Å, c{center_index} ({side})')
        ax.grid(True, alpha=0.3)

        return ax

    def plot_center_for_mu(self, wavelength: str, mu: float,
                           side: Optional[str] = None, ax=None, **kwargs):
        side = self._resolve_side(side)
        data = self.get_center_for_mu(wavelength, mu, side)
        center_index = self.MU_CENTER_MAP[self.mu_values.index(mu)]

        if ax is None:
            fig, ax = plt.subplots(figsize=(10, 6))

        ax.plot(data, **kwargs)
        ax.set_xlabel('Pixel')
        ax.set_ylabel('Intensity')
        ax.set_title(f'Center Data for μ={mu}: {wavelength} Å, c{center_index} ({side})')
        ax.grid(True, alpha=0.3)

        return ax

    def plot_all_limb_data(self, wavelength: str, mode: str = 'full',
                           side: Optional[str] = None, ax=None):
        side = self._resolve_side(side)
        all_data = self.get_all_limb_data(wavelength, mode, side)

        if ax is None:
            fig, ax = plt.subplots(figsize=(12, 8))

        for mu, data in all_data.items():
            ax.plot(data, label=f'μ={mu}', alpha=0.7)

        ax.set_xlabel('Pixel')
        ax.set_ylabel('Intensity')
        ax.set_title(f'All Limb Data: {wavelength} Å ({side}, {mode})')
        ax.legend()
        ax.grid(True, alpha=0.3)

        return ax

    def plot_all_center_data(self, wavelength: str,
                             side: Optional[str] = None, ax=None):
        side = self._resolve_side(side)
        all_data = self.get_all_center_data(wavelength, side)

        if ax is None:
            fig, ax = plt.subplots(figsize=(12, 8))

        for i, data in all_data.items():
            ax.plot(data, label=f'c{i}', alpha=0.7)

        ax.set_xlabel('Pixel')
        ax.set_ylabel('Intensity')
        ax.set_title(f'All Center Data: {wavelength} Å ({side})')
        ax.legend()
        ax.grid(True, alpha=0.3)

        return ax
