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
