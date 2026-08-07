#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Jul 17 11:43:16 2026

@author: kevin
"""

from limb_darkening_data import LimbDarkeningData
import matplotlib.pyplot as plt
import numpy as np

data = LimbDarkeningData()


limb_01 = data.get_limb_data("4387.01", 0.1)

center_for_mu = data.get_center_for_mu("4387.01", 0.1)

pixel_01=limb_01[360]
center_pixel_01 = center_for_mu[360]

pixel_01_normalized = pixel_01/center_pixel_01


limb_02 = data.get_limb_data("4387.01", 0.2)

pixel_02=limb_02[360]

limb_03 = data.get_limb_data("4387.01", 0.3)

pixel_03=limb_03[360]

limb_04 = data.get_limb_data("4387.01", 0.4)

pixel_04=limb_04[360]

limb_05 = data.get_limb_data("4387.01", 0.5)

pixel_05=limb_05[360]

limb_06 = data.get_limb_data("4387.01", 0.6)

pixel_06=limb_06[360]

limb_07 = data.get_limb_data("4387.01", 0.7)

pixel_07=limb_07[360]

limb_08 = data.get_limb_data("4387.01", 0.8)

pixel_08=limb_08[360]

limb_09 = data.get_limb_data("4387.01", 0.9)

pixel_09=limb_09[360]

all_pixel = np.array([pixel_01,pixel_02,pixel_03,pixel_04,pixel_05,pixel_06,pixel_07,pixel_08,pixel_09])
limb_position=np.array([0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9])


plt.plot(limb_position,all_pixel)
plt.xlabel(r'limb position $\mu$')
plt.ylabel(r'intensity [counts]')