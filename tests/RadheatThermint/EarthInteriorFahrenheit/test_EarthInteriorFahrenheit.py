"""EarthInterior with its mantle and core temperatures given in Fahrenheit.

The inputs are 3000 K and 6000 K written in Fahrenheit, so every value here
must equal the Kelvin EarthInterior test. ThermInt writes temperatures in
Kelvin whatever sUnitTemp says.
"""

import astropy.units as u
from benchmark import Benchmark, benchmark


@benchmark(
    {
        "log.initial.earth.TMan": {"value": 3000.000000, "unit": u.K},
        "log.initial.earth.TUMan": {"value": 2100.000000, "unit": u.K},
        "log.initial.earth.TCore": {"value": 6000.000000, "unit": u.K},
        "log.initial.earth.TCMB": {"value": 4800.000000, "unit": u.K},
        "log.final.earth.TMan": {"value": 2257.850930, "unit": u.K, "rtol": 1e-4},
        "log.final.earth.TUMan": {"value": 1580.495651, "unit": u.K, "rtol": 1e-4},
        "log.final.earth.TCore": {"value": 4999.131849, "unit": u.K, "rtol": 1e-4},
        "log.final.earth.TCMB": {"value": 3999.305479, "unit": u.K, "rtol": 1e-4},
    }
)
class Test_EarthInteriorFahrenheit(Benchmark):
    pass
