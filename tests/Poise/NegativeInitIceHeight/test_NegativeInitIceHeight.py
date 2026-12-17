import astropy.units as u
import numpy as np


def test_negative_init_ice_height(vplanet_output):
    tot_ice_mass = vplanet_output.log.initial.earth.TotIceMass
    assert tot_ice_mass > 0 * u.kg
    assert np.allclose(tot_ice_mass, 6.206872e19 * u.kg, rtol=1e-4)
