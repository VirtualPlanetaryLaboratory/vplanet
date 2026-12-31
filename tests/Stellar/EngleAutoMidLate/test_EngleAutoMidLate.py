import astropy.units as u
from benchmark import Benchmark, benchmark


@benchmark(
    {
        "log.initial.system.Age": {"value": 3.155760e16, "unit": u.sec},
        "log.initial.system.Time": {"value": 0.000000, "unit": u.sec},
        "log.initial.system.TotAngMom": {
            "value": 8.694238e38,
            "unit": (u.kg * u.m**2) / u.sec,
        },
        "log.initial.system.TotEnergy": {"value": -3.754922e40, "unit": u.Joule},
        "log.initial.system.PotEnergy": {"value": -3.754922e40, "unit": u.Joule},
        "log.initial.system.KinEnergy": {"value": 2.591241e32, "unit": u.Joule},
        "log.initial.system.DeltaTime": {"value": 0.000000, "unit": u.sec},
        "log.initial.star.Mass": {"value": 3.599033e29, "unit": u.kg},
        "log.initial.star.Radius": {"value": 1.381422e08, "unit": u.m},
        "log.initial.star.RadGyra": {"value": 0.460833},
        "log.initial.star.RotAngMom": {
            "value": 8.694238e38,
            "unit": (u.kg * u.m**2) / u.sec,
        },
        "log.initial.star.RotVel": {"value": 82.344140, "unit": u.m / u.sec},
        "log.initial.star.BodyType": {"value": 0.000000},
        "log.initial.star.RotRate": {"value": 5.960824e-07, "unit": 1 / u.sec},
        "log.initial.star.RotPer": {"value": 1.054080e07, "unit": u.sec},
        "log.initial.star.Density": {"value": 3.259252e04, "unit": u.kg / u.m**3},
        "log.initial.star.HZLimitDryRunaway": {"value": 8.356400e09, "unit": u.m},
        "log.initial.star.HZLimRecVenus": {"value": 7.497301e09, "unit": u.m},
        "log.initial.star.HZLimRunaway": {"value": 9.881090e09, "unit": u.m},
        "log.initial.star.HZLimMoistGreenhouse": {"value": 9.920165e09, "unit": u.m},
        "log.initial.star.HZLimMaxGreenhouse": {"value": 1.890912e10, "unit": u.m},
        "log.initial.star.HZLimEarlyMars": {"value": 2.062237e10, "unit": u.m},
        "log.initial.star.Instellation": {
            "value": -1.000000,
            "unit": u.kg / u.sec**3,
        },
        "log.initial.star.CriticalSemiMajorAxis": {"value": -1.000000, "unit": u.m},
        "log.initial.star.LXUVTot": {"value": 4.906221e-06, "unit": u.LSUN},
        "log.initial.star.LostEnergy": {"value": 5.562685e-309, "unit": u.Joule},
        "log.initial.star.LostAngMom": {
            "value": 5.562685e-309,
            "unit": (u.kg * u.m**2) / u.sec,
        },
        "log.initial.star.EscapeVelocity": {"value": 5.897214e05, "unit": u.m / u.sec},
        "log.initial.star.Luminosity": {"value": 0.003787, "unit": u.LSUN},
        "log.initial.star.LXUVStellar": {"value": 4.906221e-06, "unit": u.LSUN},
        "log.initial.star.Temperature": {"value": 3212.579977, "unit": u.K},
        "log.initial.star.LXUVFrac": {"value": 0.001295},
        "log.initial.star.RossbyNumber": {"value": 2.012152},
        "log.initial.star.DRotPerDtStellar": {"value": 5.277006e-12},
        "log.initial.star.WindTorque": {"value": 4.352568e20},
        "log.final.system.Age": {"value": 3.127608e17, "unit": u.sec, "rtol": 1e-4},
        "log.final.system.Time": {"value": 2.812032e17, "unit": u.sec, "rtol": 1e-4},
        "log.final.system.TotAngMom": {
            "value": 8.930704e38,
            "unit": (u.kg * u.m**2) / u.sec,
            "rtol": 1e-4,
        },
        "log.final.system.TotEnergy": {
            "value": -3.699034e40,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.system.PotEnergy": {
            "value": -3.674712e40,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.system.KinEnergy": {
            "value": 2.106634e32,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.star.Mass": {"value": 3.599033e29, "unit": u.kg, "rtol": 1e-4},
        "log.final.star.Radius": {"value": 1.411575e08, "unit": u.m, "rtol": 1e-4},
        "log.final.star.RadGyra": {"value": 0.460733, "rtol": 1e-4},
        "log.final.star.RotAngMom": {
            "value": 8.008592e38,
            "unit": (u.kg * u.m**2) / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.RotVel": {
            "value": 74.262063,
            "unit": u.m / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.BodyType": {"value": 0.000000, "rtol": 1e-4},
        "log.final.star.RotRate": {
            "value": 5.260935e-07,
            "unit": 1 / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.RotPer": {"value": 1.194310e07, "unit": u.sec, "rtol": 1e-4},
        "log.final.star.Density": {
            "value": 3.054816e04,
            "unit": u.kg / u.m**3,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimitDryRunaway": {
            "value": 8.541218e09,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimRecVenus": {
            "value": 7.662127e09,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimRunaway": {
            "value": 1.009893e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimMoistGreenhouse": {
            "value": 1.013826e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimMaxGreenhouse": {
            "value": 1.931973e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimEarlyMars": {
            "value": 2.107018e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.Instellation": {
            "value": -1.000000,
            "unit": u.kg / u.sec**3,
            "rtol": 1e-4,
        },
        "log.final.star.CriticalSemiMajorAxis": {
            "value": -1.000000,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.LXUVTot": {"value": 2.499319e-07, "unit": u.LSUN, "rtol": 1e-4},
        "log.final.star.LostEnergy": {
            "value": -2.432218e38,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.star.LostAngMom": {
            "value": 9.221125e37,
            "unit": (u.kg * u.m**2) / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.EscapeVelocity": {
            "value": 5.833888e05,
            "unit": u.m / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.Luminosity": {"value": 0.003957, "unit": u.LSUN, "rtol": 1e-4},
        "log.final.star.LXUVStellar": {
            "value": 2.499319e-07,
            "unit": u.LSUN,
            "rtol": 1e-4,
        },
        "log.final.star.Temperature": {"value": 3219.557923, "unit": u.K, "rtol": 1e-4},
        "log.final.star.LXUVFrac": {"value": 6.316455e-05, "rtol": 1e-4},
        "log.final.star.RossbyNumber": {"value": 2.288001, "rtol": 1e-4},
        "log.final.star.DRotPerDtStellar": {"value": 3.900351e-12, "rtol": 1e-4},
        "log.final.star.WindTorque": {"value": 2.615429e20, "rtol": 1e-4},
    }
)
class Test_EngleAutoMidLate(Benchmark):
    pass
