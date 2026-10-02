from limb_darkening_data import LimbDarkeningData2026

data = LimbDarkeningData2026()  # default side='north'

print("Available wavelengths [A]:")
wavelengths = data.get_available_wavelengths()
print(f"  {wavelengths}")
print()

wavelength = "4384"
print(f"Example: Working with wavelength {wavelength}")
print(f"Available sides: {data.get_available_sides(wavelength)}")
print()

print("1. Get limb data at mu=0.3, mode='full' (default side=north):")
limb_full = data.get_limb_data(wavelength, 0.3, mode='full')
print(f"   Shape: {limb_full.shape}, dtype: {limb_full.dtype}")
print()

print("2. Get limb data at mu=0.3, mode='single':")
limb_single = data.get_limb_data(wavelength, 0.3, mode='single')
print(f"   Shape: {limb_single.shape}, dtype: {limb_single.dtype}")
print()

print("3. Same mu on the south limb (per-call override):")
limb_south = data.get_limb_data(wavelength, 0.3, side='south')
print(f"   Shape: {limb_south.shape}, dtype: {limb_south.dtype}")
print()

print("3. Get the appropriate center measurement for mu=0.3:")
center_for_mu = data.get_center_for_mu(wavelength, 0.3, side='south')
print(f"   Shape: {center_for_mu.shape}, dtype: {center_for_mu.dtype}")
print()

# print("4. A second object fixed to the south limb:")
# data_south = LimbDarkeningData2026(side='south')
# limb_south2 = data_south.get_limb_data(wavelength, 0.3)
# print(f"   Shape: {limb_south2.shape}, dtype: {limb_south2.dtype}")
# print()

# print("5. Invalid options raise errors:")
# try:
#     data.get_limb_data(wavelength, 0.3, mode='bogus')
# except ValueError as e:
#     print(f"   mode: ValueError: {e}")
# try:
#     LimbDarkeningData2026(side='east')
# except ValueError as e:
#     print(f"   side: ValueError: {e}")
# print()

# print("6. Get center data (c2) — always 'full':")
# center_2 = data.get_center_data(wavelength, 2)
# print(f"   Shape: {center_2.shape}, dtype: {center_2.dtype}")
# print()

# print("7. Center measurement assigned to each mu (both sides):")
# for side in ('north', 'south'):
#     for mu in data.mu_values:
#         center_for_mu = data.get_center_for_mu(wavelength, mu, side=side)
#         c_idx = data.MU_CENTER_MAP[data.mu_values.index(mu)]
#         print(f"   {side} mu={mu}: c{c_idx}, shape={center_for_mu.shape}")
# print()

# print("8. All limb measurements, both modes (south):")
# all_limb_full = data.get_all_limb_data(wavelength, mode='full', side='south')
# all_limb_single = data.get_all_limb_data(wavelength, mode='single', side='south')
# for mu in data.mu_values:
#     print(f"   mu={mu}: full={all_limb_full[mu].shape}, single={all_limb_single[mu].shape}")
# print()

# print("9. Complete dataset for wavelength (south):")
# dataset = data.get_wavelength_dataset(wavelength, mode='single', side='south')
# print(f"   Wavelength: {dataset['wavelength']}")
# print(f"   Side: {dataset['side']}")
# print(f"   Limb measurements: {len(dataset['limb'])}")
# print(f"   Center measurements: {len(dataset['center'])}")
