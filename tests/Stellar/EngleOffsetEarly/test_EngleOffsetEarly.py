import astropy.units as u
from benchmark import Benchmark, benchmark


@benchmark(
    {
        "log.initial.system.Age": {"value": 3.155760e16, "unit": u.sec},
        "log.initial.system.Time": {"value": 0.000000, "unit": u.sec},
        "log.initial.system.TotAngMom": {
            "value": 1.316702e41,
            "unit": (u.kg * u.m**2) / u.sec,
        },
        "log.initial.system.TotEnergy": {"value": -1.236883e41, "unit": u.Joule},
        "log.initial.system.PotEnergy": {"value": -1.236888e41, "unit": u.Joule},
        "log.initial.system.KinEnergy": {"value": 4.787665e35, "unit": u.Joule},
        "log.initial.system.DeltaTime": {"value": 0.000000, "unit": u.sec},
        "log.initial.star.Mass": {"value": 9.942080e29, "unit": u.kg},
        "log.initial.star.Radius": {"value": 3.200220e08, "unit": u.m},
        "log.initial.star.RadGyra": {"value": 0.421689},
        "log.initial.star.RotAngMom": {
            "value": 1.316702e41,
            "unit": (u.kg * u.m**2) / u.sec,
        },
        "log.initial.star.RotVel": {"value": 2327.265658, "unit": u.m / u.sec},
        "log.initial.star.BodyType": {"value": 0.000000},
        "log.initial.star.RotRate": {"value": 7.272205e-06, "unit": 1 / u.sec},
        "log.initial.star.RotPer": {"value": 8.640000e05, "unit": u.sec},
        "log.initial.star.Density": {"value": 7241.843562, "unit": u.kg / u.m**3},
        "log.initial.star.HZLimitDryRunaway": {"value": 2.534228e10, "unit": u.m},
        "log.initial.star.HZLimRecVenus": {"value": 2.251578e10, "unit": u.m},
        "log.initial.star.HZLimRunaway": {"value": 2.979721e10, "unit": u.m},
        "log.initial.star.HZLimMoistGreenhouse": {"value": 2.979203e10, "unit": u.m},
        "log.initial.star.HZLimMaxGreenhouse": {"value": 5.576413e10, "unit": u.m},
        "log.initial.star.HZLimEarlyMars": {"value": 6.081936e10, "unit": u.m},
        "log.initial.star.Instellation": {
            "value": -1.000000,
            "unit": u.kg / u.sec**3,
        },
        "log.initial.star.CriticalSemiMajorAxis": {"value": -1.000000, "unit": u.m},
        "log.initial.star.LXUVTot": {"value": 7.866841e-06, "unit": u.LSUN},
        "log.initial.star.LostEnergy": {"value": 5.562685e-309, "unit": u.Joule},
        "log.initial.star.LostAngMom": {
            "value": 5.562685e-309,
            "unit": (u.kg * u.m**2) / u.sec,
        },
        "log.initial.star.EscapeVelocity": {"value": 6.439704e05, "unit": u.m / u.sec},
        "log.initial.star.Luminosity": {"value": 0.034834, "unit": u.LSUN},
        "log.initial.star.LXUVStellar": {"value": 7.866841e-06, "unit": u.LSUN},
        "log.initial.star.Temperature": {"value": 3680.001536, "unit": u.K},
        "log.initial.star.LXUVFrac": {"value": 0.000226},
        "log.initial.star.RossbyNumber": {"value": 0.209553},
        "log.initial.star.DRotPerDtStellar": {"value": 7.073788e-11},
        "log.initial.star.WindTorque": {"value": 1.078018e25},
        "log.final.system.Age": {"value": 3.155760e17, "unit": u.sec, "rtol": 1e-4},
        "log.final.system.Time": {"value": 2.840184e17, "unit": u.sec, "rtol": 1e-4},
        "log.final.system.TotAngMom": {
            "value": 1.315152e41,
            "unit": (u.kg * u.m**2) / u.sec,
            "rtol": 1e-4,
        },
        "log.final.system.TotEnergy": {
            "value": -1.238854e41,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.system.PotEnergy": {
            "value": -1.208001e41,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.system.KinEnergy": {
            "value": 4.757809e34,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.star.Mass": {"value": 9.942080e29, "unit": u.kg, "rtol": 1e-4},
        "log.final.star.Radius": {"value": 3.276747e08, "unit": u.m, "rtol": 1e-4},
        "log.final.star.RadGyra": {"value": 0.418156, "rtol": 1e-4},
        "log.final.star.RotAngMom": {
            "value": 4.214423e40,
            "unit": (u.kg * u.m**2) / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.RotVel": {
            "value": 739.846895,
            "unit": u.m / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.BodyType": {"value": 0.000000, "rtol": 1e-4},
        "log.final.star.RotRate": {
            "value": 2.257870e-06,
            "unit": 1 / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.RotPer": {"value": 2.782793e06, "unit": u.sec, "rtol": 1e-4},
        "log.final.star.Density": {
            "value": 6746.210879,
            "unit": u.kg / u.m**3,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimitDryRunaway": {
            "value": 2.608622e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimRecVenus": {
            "value": 2.317182e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimRunaway": {
            "value": 3.066765e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimMoistGreenhouse": {
            "value": 3.066009e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimMaxGreenhouse": {
            "value": 5.736808e10,
            "unit": u.m,
            "rtol": 1e-4,
        },
        "log.final.star.HZLimEarlyMars": {
            "value": 6.256880e10,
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
        "log.final.star.LXUVTot": {"value": 1.266112e-06, "unit": u.LSUN, "rtol": 1e-4},
        "log.final.star.LostEnergy": {
            "value": -3.085355e39,
            "unit": u.Joule,
            "rtol": 1e-4,
        },
        "log.final.star.LostAngMom": {
            "value": 8.937097e40,
            "unit": (u.kg * u.m**2) / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.EscapeVelocity": {
            "value": 6.364062e05,
            "unit": u.m / u.sec,
            "rtol": 1e-4,
        },
        "log.final.star.Luminosity": {"value": 0.036909, "unit": u.LSUN, "rtol": 1e-4},
        "log.final.star.LXUVStellar": {
            "value": 1.266112e-06,
            "unit": u.LSUN,
            "rtol": 1e-4,
        },
        "log.final.star.Temperature": {"value": 3689.002929, "unit": u.K, "rtol": 1e-4},
        "log.final.star.LXUVFrac": {"value": 3.430371e-05, "rtol": 1e-4},
        "log.final.star.RossbyNumber": {"value": 0.678055, "rtol": 1e-4},
        "log.final.star.DRotPerDtStellar": {"value": 2.329535e-12, "rtol": 1e-4},
        "log.final.star.WindTorque": {"value": 3.527982e22, "rtol": 1e-4},
    }
)
class Test_EngleOffsetEarly(Benchmark):
    pass
