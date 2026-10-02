"""
Continuum synthesis test with LightWeaver.

This script synthesises a broad-band spectrum (300–750 nm) in the FALC
82-column 1D solar atmosphere using a 6-level hydrogen atom in NLTE.
It then:
  1. Plots the intensity profiles for mu = 0.1 … 1.0, each normalised
     to the mu = 1 intensity.
  2. Compares the mu = 1 synthesis with the Neckel FTS solar atlas.
  3. Plots the temperature structure of the atmosphere (height in km).

Intended for sharing — every step is documented inline.
"""

import numpy as np
import matplotlib.pyplot as plt
import lightweaver as lw
from lightweaver.fal import Falc82
from lightweaver.rh_atoms import H_6_atom

from fractions import Fraction
from lightweaver.atomic_model import AtomicModel, AtomicLevel, ExplicitContinuum
from lightweaver.atomic_model import VoigtLine, LinearCoreExpWings, LineType
from lightweaver import Element
from lightweaver.collisional_rates import CE
from lightweaver.broadening import LineBroadening, RadiativeBroadening, VdwUnsold, MultiplicativeStarkBroadening



def no_atom():
    """
    Custom no atomic model 

    Returns
    -------
    AtomicModel

    """
    return AtomicModel(element = Element(Z=38),
    levels = [
        AtomicLevel(E=     0.000, g=1, label="",  stage=0, J=Fraction(0, 1), L=0, S=Fraction(0, 1)), #0
        AtomicLevel(E= 21698.451, g=1, label="", stage=0, J=Fraction(1, 1), L=1, S=Fraction(0, 1)), #8
        AtomicLevel(E= 45932.203, g=1, label="", stage=1, J=Fraction(1, 2), L=0, S=Fraction(1, 2)),#15 
    ],
    lines = [
        VoigtLine(j=1,  i=0, f=1.920e+00, type=LineType.CRD, quadrature=LinearCoreExpWings(qCore=3, qWing=100, Nlambda=101), broadening=LineBroadening(natural=[RadiativeBroadening(gamma=6.03e+08)], elastic=[VdwUnsold(vals=[1.5, 1.5]), MultiplicativeStarkBroadening(coeff=0)])),# NIST fik confirmed 2026-05-28
    ],
    continua = [ # Photoionization Cross Sections
      ExplicitContinuum(j=2, i=0, wavelengthGrid=[74.815002, 217.76699], alphaGrid=[8.6310000e-23,  4.7520000e-22]),
      ExplicitContinuum(j=2, i=1, wavelengthGrid=[89.315997, 412.90098], alphaGrid=[5.1239998e-23, 1.2220000e-21]),
    ],
    collisions = [
      CE(j=1, i=0, temperature=[3000.0, 100000.0], rates=[8.291e-15, 3.192e-15]), # Van Regermorter neutral
	    ]
    )


def synth(atmos, wave, mu_values):
    """
    Synthesise light in the given atmosphere using LightWeaver.

    Uses a 6-level hydrogen atom as the sole species.  The formal
    solution is computed with a 5-point Gauss-Legendre quadrature, and the
    final intensities are then evaluated at the user-specified mu values.

    Parameters
    ----------
    atmos : lw.Atmosphere
        The atmospheric model in which to synthesise the line.
    wave : np.ndarray
        Wavelength grid (nm, vacuum) for the final intensity computation.
    mu_values : sequence of float
        Mu (cosine of the heliocentric angle) values at which to compute
        the outgoing intensity.

    Returns
    -------
    Iwave : np.ndarray
        Intensity for each mu, shape (len(wave), len(mu_values)).
    ctx : lw.Context
        The LightWeaver Context used for the computation.
    """
    # --- Angular quadrature for the formal solution -----------------
    # A 5-point Gauss-Legendre quadrature is sufficient for the radiation
    # field computation.  The final intensities are evaluated separately at
    # the desired mu values via compute_rays().
    atmos.quadrature(5)

    # --- Atomic model ------------------------------------------------
    # Hydrogen is included as a passive background atom (needed for H-minus
    # continuum opacity and electron density).  Sr is set to detailed static
    # (LTE populations, but full detailed opacity).
    aSet = lw.RadiativeSet([H_6_atom(), no_atom()])
    aSet.set_detailed_static('Sr') # dummy atom

    # Wavelength-dependent opacities and LTE equilibrium populations
    spect = aSet.compute_wavelength_grid()
    eqPops = aSet.compute_eq_pops(atmos)

    # --- Context and formal solution --------------------------------
    ctx = lw.Context(atmos, spect, eqPops,
                     conserveCharge=False,
                     Nthreads=4,
                     formalSolver='piecewise_linear_1d')
    
    # Force LTE solution
    ctx.formal_sol_gamma_matrices()

    # Update background (H-minus) populations from the converged solution
    eqPops.update_lte_atoms_Hmin_pops(atmos)

    # Compute the final intensity at the requested mu values
    Iwave = ctx.compute_rays(wave, mu_values, stokes=False)

    return Iwave, ctx


# ===================================================================
# 1.  Wavelength grid
# ===================================================================
# Broad-band spectrum (air), converted to vacuum
wavelength = np.linspace(420, 630, 601)
wavelength_vacuum = lw.utils.air_to_vac(wavelength)

# Mu values: 0.1 to 1.0 (10 angles)
mu_values = np.linspace(0.1, 1.0, 10)

# ===================================================================
# 2.  Run the synthesis in the FALC atmosphere
# ===================================================================
atmosphere = Falc82()

emitted_intensity, context_object = synth(atmosphere, 
                                          wavelength_vacuum, 
                                          mu_values)

# ===================================================================
# 3.  Plot intensity profiles (normalised to mu = 1)
# ===================================================================
# Normalise every mu profile by the mu = 1 intensity so that differences
# in line shape (limb darkening) are clearly visible.
I_mu1 = emitted_intensity[:, -1]  # last entry corresponds to mu = 1.0

plt.figure(figsize=(10, 6))
for i, mu in enumerate(mu_values):
    plt.plot(wavelength, emitted_intensity[:, i] / I_mu1, label=f'μ={mu:.1f}')
plt.xlabel('Wavelength [nm]')
plt.ylabel('Intensity / I(μ=1)')
plt.title('Synthesised intensity profiles (FALC, LTE)')
plt.legend(ncol=2)
plt.tight_layout()


#%%
# ===================================================================
# 4.  Plot temperature structure (height in km)
# ===================================================================
# LightWeaver stores height in metres; convert to km and show only the
# lower few thousand kilometres where the spectral lines form.
height_km = atmosphere.height / 1e3      # m → km
mask = height_km <= 3000             # limit to ~3000 km

tau_ref_500 = atmosphere.tauRef


plt.figure(figsize=(8, 5))
plt.plot(height_km[mask], atmosphere.temperature[mask])
plt.xlabel('Height [km]')

# plt.plot(np.log10(tau_ref_500), atmosphere.temperature)
# plt.xlabel(r'$log(\tau)$')
plt.ylabel('Temperature [K]')
plt.title('Temperature structure (FALC)')

plt.ylim(4400, 8000)
plt.tight_layout()

plt.show()