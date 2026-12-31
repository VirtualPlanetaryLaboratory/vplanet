import astropy.units as u
from benchmark import Benchmark, benchmark


@benchmark(
    {
        "log.initial.system.Age": {"value": 6.311520e13, "unit": u.sec},
        "log.initial.system.Time": {"value": 0.000000, "unit": u.sec},
        "log.initial.system.TotAngMom": {
            "value": 3.430627e41,
            "unit": (u.kg * u.m**2) / u.sec,
        },
        "log.initial.system.TotEnergy": {"value": -5.743895e40, "unit": u.Joule},
        "log.initial.system.PotEnergy": {"value": -5.746390e40, "unit": u.Joule},
        "log.initial.system.KinEnergy": {"value": 2.494823e37, "unit": u.Joule},
        "log.initial.system.DeltaTime": {"value": 0.000000, "unit": u.sec},
        "log.initial.star.Mass": {"value": 4.971040e29, "unit": u.kg},
        "log.initial.star.Radius": {"value": 27.000000, "unit": u.Rearth},
        "log.initial.star.RadGyra": {"value": 0.400000},
        "log.initial.star.RotAngMom": {
            "value": 3.430627e41,
            "unit": (u.kg * u.m**2) / u.sec,
        },
        "log.initial.star.RotVel": {"value": 2.504674e04, "unit": u.m / u.sec},
        "log.initial.star.BodyType": {"value": 0.000000},
        "log.initial.star.RotRate": {"value": 0.000145, "unit": 1 / u.sec},
        "log.initial.star.RotPer": {"value": 0.500000, "unit": u.day},
        "log.initial.star.Density": {"value": 2.323771e04, "unit": u.kg / u.m**3},
        "log.initial.star.HZLimitDryRunaway": {"value": 1.136043e10, "unit": u.m},
        "log.initial.star.HZLimRecVenus": {"value": 9.391854e09, "unit": u.m},
        "log.initial.star.HZLimRunaway": {"value": 1.228353e10, "unit": u.m},
        "log.initial.star.HZLimMoistGreenhouse": {"value": 1.242688e10, "unit": u.m},
        "log.initial.star.HZLimMaxGreenhouse": {"value": 2.113880e10, "unit": u.m},
        "log.initial.star.HZLimEarlyMars": {"value": 2.306384e10, "unit": u.m},
        "log.initial.star.Instellation": {
            "value": -1.000000,
            "unit": u.kg / u.sec**3,
        },
        "log.initial.star.CriticalSemiMajorAxis": {"value": -1.000000, "unit": u.m},
        "log.initial.star.LXUVTot": {"value": 2.241135e-05, "unit": u.LSUN},
        "log.initial.star.LostEnergy": {"value": 5.562685e-309, "unit": u.Joule},
        "log.initial.star.LostAngMom": {
            "value": 5.562685e-309,
            "unit": (u.kg * u.m**2) / u.sec,
        },
        "log.initial.star.EscapeVelocity": {"value": 6.207451e05, "unit": u.m / u.sec},
        "log.initial.star.Luminosity": {"value": 0.007000, "unit": u.LSUN},
        "log.initial.star.LXUVStellar": {"value": 8.619406e21, "unit": u.W},
        "log.initial.star.Temperature": {"value": 5778.000000, "unit": u.K},
        "log.initial.star.LXUVFrac": {"value": 0.003202},
        "log.initial.star.RossbyNumber": {"value": 0.039130},
        "log.initial.star.DRotPerDtStellar": {"value": -3.304472e-300},
        "log.initial.star.WindTorque": {"value": 5.562685e-309},
        "log.final.system.Age": {"value": 1.578511e17, "unit": u.sec, "rtol": 1e-4},
        "log.final.system.Time": {"value": 1.577880e17, "unit": u.sec, "rtol": 1e-4},
        "log.final.system.TotAngMom": {
            "value": 4.762648e39,
            "unit": (u.kg * u.m**2) / u.sec,
            "rtol": 1e-4,
        },
        "log.final.system.TotEnergy": {
            "value": -5.746390e40,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.system.PotEnergy": {
            "value": -5.746390e40,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.system.KinEnergy": {
            "value": 4.808278e33,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.star.Mass": {"value": 4.971040e29, "unit": u.kg, "rtol": 1e-4},
        "log.final.star.Radius": {"value": 27.000000, "unit": u.Rearth, "rtol": 1e-4},
        "log.final.star.RadGyra": {"value": 0.400000, "rtol": 1e-4},
        "log.final.star.RotAngMom": {
            "value": 4.762648e39,
            "unit": (u.kg * u.m**2) / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.RotVel": {
            "value": 347.717185,
            "unit": u.m / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.BodyType": {"value": 0.000000, "rtol": 1e-4},
        "log.final.star.RotRate": {
            "value": 2.019162e-06,
            "unit": 1 / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.RotPer": {"value": 36.015965, "unit": u.day, "rtol": 1e-4},
        "log.final.star.Density": {
            "value": 2.323771e04,
            "unit": u.kg / u.m**3,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimitDryRunaway": {
            "value": 1.136043e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimRecVenus": {
            "value": 9.391854e09,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimRunaway": {
            "value": 1.228353e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimMoistGreenhouse": {
            "value": 1.242688e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimMaxGreenhouse": {
            "value": 2.113880e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimEarlyMars": {
            "value": 2.306384e10,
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
        "log.final.star.LXUVTot": {"value": 1.693945e-06, "unit": u.LSUN, "rtol": 1e-4},
        "log.final.star.LostEnergy": {
            "value": 1.829205e-254,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.star.LostAngMom": {
            "value": 8.777249e-292,
            "unit": (u.kg * u.m**2) / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.EscapeVelocity": {
            "value": 6.207451e05,
            "unit": u.m / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.Luminosity": {"value": 0.007000, "unit": u.LSUN, "rtol": 1e-4},
        "log.final.star.LXUVStellar": {"value": 6.514912e20, "unit": u.W, "rtol": 1e-4},
        "log.final.star.Temperature": {"value": 5778.000000, "unit": u.K, "rtol": 1e-4},
        "log.final.star.LXUVFrac": {"value": 0.000242, "rtol": 1e-4},
        "log.final.star.RossbyNumber": {"value": 2.818597, "rtol": 1e-4},
        "log.final.star.DRotPerDtStellar": {"value": -1.714558e-296, "rtol": 1e-4},
        "log.final.star.WindTorque": {"value": 5.562685e-309, "rtol": 1e-4},
    }
)
class Test_EngleMidCoefficients(Benchmark):
    pass
