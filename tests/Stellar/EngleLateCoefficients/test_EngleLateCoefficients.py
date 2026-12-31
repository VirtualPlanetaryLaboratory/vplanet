import astropy.units as u
from benchmark import Benchmark, benchmark


@benchmark(
    {
        "log.initial.system.Age": {"value": 6.311520e13, "unit": u.sec},
        "log.initial.system.Time": {"value": 0.000000, "unit": u.sec},
        "log.initial.system.TotAngMom": {
            "value": 8.160093e40,
            "unit": (u.kg * u.m**2) / u.sec,
        },
        "log.initial.system.TotEnergy": {"value": -3.284990e40, "unit": u.Joule},
        "log.initial.system.PotEnergy": {"value": -3.285583e40, "unit": u.Joule},
        "log.initial.system.KinEnergy": {"value": 5.934187e36, "unit": u.Joule},
        "log.initial.system.DeltaTime": {"value": 0.000000, "unit": u.sec},
        "log.initial.star.Mass": {"value": 2.982624e29, "unit": u.kg},
        "log.initial.star.Radius": {"value": 17.000000, "unit": u.Rearth},
        "log.initial.star.RadGyra": {"value": 0.400000},
        "log.initial.star.RotAngMom": {
            "value": 8.160093e40,
            "unit": (u.kg * u.m**2) / u.sec,
        },
        "log.initial.star.RotVel": {"value": 1.577017e04, "unit": u.m / u.sec},
        "log.initial.star.BodyType": {"value": 0.000000},
        "log.initial.star.RotRate": {"value": 0.000145, "unit": 1 / u.sec},
        "log.initial.star.RotPer": {"value": 0.500000, "unit": u.day},
        "log.initial.star.Density": {"value": 5.585849e04, "unit": u.kg / u.m**3},
        "log.initial.star.HZLimitDryRunaway": {"value": 6.923606e09, "unit": u.m},
        "log.initial.star.HZLimRecVenus": {"value": 5.723860e09, "unit": u.m},
        "log.initial.star.HZLimRunaway": {"value": 7.486191e09, "unit": u.m},
        "log.initial.star.HZLimMoistGreenhouse": {"value": 7.573554e09, "unit": u.m},
        "log.initial.star.HZLimMaxGreenhouse": {"value": 1.288303e10, "unit": u.m},
        "log.initial.star.HZLimEarlyMars": {"value": 1.405625e10, "unit": u.m},
        "log.initial.star.Instellation": {
            "value": -1.000000,
            "unit": u.kg / u.sec**3,
        },
        "log.initial.star.CriticalSemiMajorAxis": {"value": -1.000000, "unit": u.m},
        "log.initial.star.LXUVTot": {"value": 2.917248e-06, "unit": u.LSUN},
        "log.initial.star.LostEnergy": {"value": 5.562685e-309, "unit": u.Joule},
        "log.initial.star.LostAngMom": {
            "value": 5.562685e-309,
            "unit": (u.kg * u.m**2) / u.sec,
        },
        "log.initial.star.EscapeVelocity": {"value": 6.059633e05, "unit": u.m / u.sec},
        "log.initial.star.Luminosity": {"value": 0.002600, "unit": u.LSUN},
        "log.initial.star.LXUVStellar": {"value": 1.121974e21, "unit": u.W},
        "log.initial.star.Temperature": {"value": 5778.000000, "unit": u.K},
        "log.initial.star.LXUVFrac": {"value": 0.001122},
        "log.initial.star.RossbyNumber": {"value": 0.039130},
        "log.initial.star.DRotPerDtStellar": {"value": -3.304472e-300},
        "log.initial.star.WindTorque": {"value": 5.562685e-309},
        "log.final.system.Age": {"value": 1.578511e17, "unit": u.sec, "rtol": 1e-4},
        "log.final.system.Time": {"value": 1.577880e17, "unit": u.sec, "rtol": 1e-4},
        "log.final.system.TotAngMom": {
            "value": 8.180106e38,
            "unit": (u.kg * u.m**2) / u.sec,
            "rtol": 1e-4,
        },
        "log.final.system.TotEnergy": {
            "value": -3.285583e40,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.system.PotEnergy": {
            "value": -3.285583e40,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.system.KinEnergy": {
            "value": 5.963331e32,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.star.Mass": {"value": 2.982624e29, "unit": u.kg, "rtol": 1e-4},
        "log.final.star.Radius": {"value": 17.000000, "unit": u.Rearth, "rtol": 1e-4},
        "log.final.star.RadGyra": {"value": 0.400000, "rtol": 1e-4},
        "log.final.star.RotAngMom": {
            "value": 8.180106e38,
            "unit": (u.kg * u.m**2) / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.RotVel": {
            "value": 158.088478,
            "unit": u.m / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.BodyType": {"value": 0.000000, "rtol": 1e-4},
        "log.final.star.RotRate": {
            "value": 1.458008e-06,
            "unit": 1 / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.RotPer": {"value": 49.877670, "unit": u.day, "rtol": 1e-4},
        "log.final.star.Density": {
            "value": 5.585849e04,
            "unit": u.kg / u.m**3,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimitDryRunaway": {
            "value": 6.923606e09,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimRecVenus": {
            "value": 5.723860e09,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimRunaway": {
            "value": 7.486191e09,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimMoistGreenhouse": {
            "value": 7.573554e09,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimMaxGreenhouse": {
            "value": 1.288303e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimEarlyMars": {
            "value": 1.405625e10,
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
        "log.final.star.LXUVTot": {"value": 9.045427e-07, "unit": u.LSUN, "rtol": 1e-4},
        "log.final.star.LostEnergy": {
            "value": 4.351182e-255,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.star.LostAngMom": {
            "value": 8.777249e-292,
            "unit": (u.kg * u.m**2) / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.EscapeVelocity": {
            "value": 6.059633e05,
            "unit": u.m / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.Luminosity": {"value": 0.002600, "unit": u.LSUN, "rtol": 1e-4},
        "log.final.star.LXUVStellar": {"value": 3.478871e20, "unit": u.W, "rtol": 1e-4},
        "log.final.star.Temperature": {"value": 5778.000000, "unit": u.K, "rtol": 1e-4},
        "log.final.star.LXUVFrac": {"value": 0.000348, "rtol": 1e-4},
        "log.final.star.RossbyNumber": {"value": 3.903409, "rtol": 1e-4},
        "log.final.star.DRotPerDtStellar": {"value": -3.288322e-296, "rtol": 1e-4},
        "log.final.star.WindTorque": {"value": 5.562685e-309, "rtol": 1e-4},
    }
)
class Test_EngleLateCoefficients(Benchmark):
    pass
