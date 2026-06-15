from limb_darkening_data import LimbDarkeningData

data = LimbDarkeningData()

print("Available wavelengths [A]:")
wavelengths = data.get_available_wavelengths()
print(f"  {len(wavelengths)} wavelengths: {wavelengths[:5]}... (showing first 5)")
print()

wavelength = "4384.08"
print(f"Example: Working with wavelength {wavelength}")
print()

print("1. Get limb data at mu=0.3:")
limb_03 = data.get_limb_data(wavelength, 0.3)
print(f"   Shape: {limb_03.shape}, dtype: {limb_03.dtype}")
print()

print("2. Get center data (c2):")
center_2 = data.get_center_data(wavelength, 2)
print(f"   Shape: {center_2.shape}, dtype: {center_2.dtype}")
print()

print("3. Get the appropriate center measurement for mu=0.3:")
center_for_mu = data.get_center_for_mu(wavelength, 0.3)
print(f"   Shape: {center_for_mu.shape}, dtype: {center_for_mu.dtype}")
print()

print("4. Get all limb measurements for this wavelength:")
all_limb = data.get_all_limb_data(wavelength)
for mu, arr in all_limb.items():
    print(f"   mu={mu}: shape={arr.shape}")
print()

print("5. Get complete dataset for wavelength:")
dataset = data.get_wavelength_dataset(wavelength)
print(f"   Wavelength: {dataset['wavelength']}")
print(f"   Limb measurements: {len(dataset['limb'])}")
print(f"   Center measurements: {len(dataset['center'])}")
