"""Regression tests for primary default units, mass-radius, RadHeat, ThermInt, HZ, POISE, and evolve."""
import glob
import os
import re
import subprocess
from math import pi, sqrt

import pytest

BIN = os.environ.get(
    "VPLANET", os.path.join(os.path.dirname(__file__), "..", "bin", "vplanet")
)
MSUN = 1.988416e30
MEARTH = 5.972186e24
REARTH = 6.3781e6
RSUN = 6.957e8
AU = 1.49597870700e11
YR = 3.15576e7
LSUN = 3.846e26

VPL = """sSystemName s
iVerbose 0
bOverwrite 1
sUnitMass {umass}
sUnitLength {ulen}
sUnitTime {utime}
sUnitAngle deg
bDoLog {dolog}
iDigits 12
bDoForward {fwd}
bVarDt 1
dEta {eta}
dStopTime {stop}
dOutputTime {out}
saBodyFiles {files}
{extra}
"""

STAR = "dMass 1\ndRadius 0.00465047\ndRotPeriod 0.07\n"
SUN = STAR + "saModules stellar\nsStellarModel none\ndLuminosity -1\n"


def vplanet(
    path,
    bodies,
    stop=1.0,
    out=None,
    fwd=1,
    dolog=1,
    eta=0.01,
    extra="",
    drop=(),
    umass="solar",
    ulen="AU",
    utime="YEARS",
    args=("-q",),
):
    text = VPL.format(
        fwd=fwd,
        dolog=dolog,
        eta=eta,
        stop=stop,
        out=out if out is not None else stop,
        extra=extra,
        umass=umass,
        ulen=ulen,
        utime=utime,
        files=" ".join(n + ".in" for n in bodies),
    )
    (path / "vpl.in").write_text(
        "\n".join(
            l for l in text.splitlines() if not l.startswith(tuple(drop) or ("\0",))
        )
        + "\n"
    )
    for n, t in bodies.items():
        (path / (n + ".in")).write_text("sName %s\ndRadGyra 0.5\n%s\n" % (n, t))
    r = subprocess.run(
        [BIN, "vpl.in", *args], cwd=path, capture_output=True, text=True, timeout=120
    )
    assert r.returncode == 0, r.stderr
    log, body = {}, "system"
    if (path / "s.log").exists():
        for line in (path / "s.log").read_text().split("FINAL SYSTEM")[0].splitlines():
            m = re.match(r"-+ BODY: (\S+)", line)
            body = m.group(1) if m else body
            m = re.match(r"\((\w+)\) .*\[([^\]]*)\]: (\S+)", line)
            if m:
                try:
                    log.setdefault(body, {})[m.group(1)] = float(m.group(3))
                except ValueError:
                    pass
    fw = {
        n: [
            [float(x) for x in l.split()]
            for l in (path / ("s.%s.forward" % n)).read_text().splitlines()
        ]
        for n in bodies
        if (path / ("s.%s.forward" % n)).exists()
    }
    return log, fw


def test_primary_default_time_unit(tmp_path):
    _, fw = vplanet(
        tmp_path,
        dict(star=SUN + "saOutputOrder Time\n"),
        stop=1000,
        drop=("sUnitTime",),
    )
    assert fw["star"][-1][0] == pytest.approx(1000)


@pytest.mark.parametrize("rel,radius", [("GS99", 0.2399), ("RH00", 0.2330)])
def test_mass_radius(tmp_path, rel, radius):
    log, _ = vplanet(
        tmp_path,
        dict(
            x=(
                "dMass 0.2\nsMassRad %s\ndRotPeriod 1\nsaModules stellar\n"
                "sStellarModel none\ndLuminosity -1\n" % rel
            )
        ),
        fwd=0,
    )
    assert log["x"]["Radius"] / RSUN == pytest.approx(radius, rel=0.01)


@pytest.mark.parametrize("rel,rad_rsun", [("BO06", 0.2208), ("GS99", 0.2399), ("RH00", 0.2330)])
def test_radius_to_mass(tmp_path, rel, rad_rsun):
    log, _ = vplanet(
        tmp_path,
        dict(
            x=(
                "dRadius %.10g\nsMassRad %s\ndRotPeriod 1\nsaModules stellar\n"
                "sStellarModel none\ndLuminosity -1\n" % (rad_rsun * RSUN / AU, rel)
            )
        ),
        fwd=0,
    )
    assert log["x"]["Mass"] / MSUN == pytest.approx(0.2, rel=0.25)


def test_al26_half_life(tmp_path):
    _, fw = vplanet(
        tmp_path,
        dict(
            e=(
                "dMass -1\ndRadius -1\ndRotPeriod -1\nsaModules radheat\n"
                "d26AlNumMan -1\nsaOutputOrder Time 26AlNumMan 26AlPowerMan\n"
            )
        ),
        stop=7.17e5,
    )
    assert fw["e"][-1][1] / fw["e"][0][1] == pytest.approx(0.5, rel=0.01)
    p0_watts = fw["e"][0][2] * MSUN * AU * AU / (YR ** 3)
    assert p0_watts == pytest.approx(2.0944e15, rel=0.01)


def test_al26_number_in_default_units(tmp_path):
    _, fw = vplanet(
        tmp_path,
        dict(
            e=(
                "dMass -1\ndRadius -1\ndRotPeriod -1\nsaModules radheat\n"
                "d26AlNumMan -1\nd26AlNumCore -1\n"
                "saOutputOrder Time -26AlNumMan -26AlNumCore\n"
            )
        ),
        stop=1.0,
    )
    # An input of -1 is the default number of atoms, so the negative-unit
    # outputs must start at 1.
    assert fw["e"][0][1] == pytest.approx(1.0, rel=1e-6)
    assert fw["e"][0][2] == pytest.approx(1.0, rel=1e-6)


def test_thermint_core_partition(tmp_path):
    log, _ = vplanet(
        tmp_path,
        dict(
            e=(
                "dMass -1\ndRadius -1\ndRotPeriod 0.0027\n"
                "saModules radheat thermint\ndTMan 2000\ndTCore 5000\n"
            )
        ),
        fwd=0,
    )
    assert log["e"]["ChiIC"] / log["e"]["ChiOC"] == pytest.approx(0.01, rel=1e-6)
    assert log["e"]["ChiIC"] < 0.01


def test_kopparapu_2013_solar_teff(tmp_path):
    log, _ = vplanet(
        tmp_path,
        dict(
            star=SUN + "dTemperature 5780\n",
            b="dMass -1\ndRadius -1\ndRotPeriod 0.0027\ndSemi 1\n",
        ),
        fwd=0,
    )
    assert log["star"]["HZLimRunaway"] / AU == pytest.approx(sqrt(1.0 / 1.0385), rel=1e-4)
    assert log["star"]["HZLimMaxGreenhouse"] / AU == pytest.approx(
        sqrt(1.0 / 0.3507), rel=1e-4
    )


def test_bondi_radius_semi_scaling(tmp_path):
    rb = {}
    for a in (0.025, 0.1, 0.4):
        d = tmp_path / ("a_%s" % str(a).replace(".", "_"))
        d.mkdir()
        p = (
            "dMass -5\ndRadius -2\ndRotPeriod 0.0027\ndSemi %g\n"
            "saModules atmesc\ndEnvelopeMass -0.5\nsPlanetRadiusModel lopez12\n"
            "dXFrac 1\nbHaltEnvelopeGone 0\n" % a
        )
        log, _ = vplanet(d, dict(star=SUN, b=p), fwd=0)
        rb[a] = log["b"]["BondiRadius"]
    assert rb[0.4] / rb[0.1] == pytest.approx(2.0, rel=0.01)
    assert rb[0.025] / rb[0.1] == pytest.approx(0.5, rel=0.01)


def test_force_flag(tmp_path):
    vplanet(tmp_path, dict(star=SUN), args=("-q", "-f"))


def test_hz_eccentricity_limits(tmp_path):
    def p(a):
        return (
            "dMass -1\ndRadius -1\ndRotPeriod 0.0027\ndSemi %.12g\ndEcc 0.5\n"
            "saModules atmesc\ndSurfWaterMass -1\n" % a
        )

    d1 = tmp_path / "at1"
    d1.mkdir()
    log1, _ = vplanet(d1, dict(star=SUN + "dTemperature 5780\n", b=p(1.0)), fwd=0)
    a_rg = log1["b"]["RGLimit"] / AU
    d2 = tmp_path / "atrg"
    d2.mkdir()
    log2, _ = vplanet(d2, dict(star=SUN + "dTemperature 5780\n", b=p(a_rg)), fwd=0)
    assert log2["b"]["Instellation"] / log2["b"]["RunawayGreenhouseFlux"] == pytest.approx(
        1.0, rel=1e-4
    )
    a_dry = log1["b"]["HZLimitDryRunaway"]
    absorbed = LSUN / (16.0 * pi * a_dry * a_dry * sqrt(0.75))
    assert absorbed == pytest.approx(415.0, rel=1e-4)


def test_poise_default_climate_model(tmp_path):
    vplanet(
        tmp_path,
        dict(
            star=SUN,
            e=(
                "dMass -1\ndRadius -1\ndRotPeriod -1\ndSemi 1\ndObliquity 23\n"
                "saModules poise\niLatCellNum 40\n"
                "saOutputOrder Time TGlobal AreaIceCov\n"
            ),
        ),
        stop=2,
    )


def test_poise_olr_hm16_annual_and_sms09(tmp_path):
    d1 = tmp_path / "hm16"
    d1.mkdir()
    e_hm = (
        "dMass -1\ndRadius -1\ndRotPeriod 0.00273\ndSemi 1\ndObliquity 23.5\n"
        "saModules poise\niLatCellNum 40\nsClimateModel ann\nbCalcAB 1\n"
        "iOLRModel hm16\ndpCO2 3.3e-4\nsaOutputOrder Time TGlobal\n"
    )
    vplanet(d1, dict(star=SUN, e=e_hm), stop=2, out=1, dolog=0)

    # With bCalcAB 1 and bMEPDiff 1, sms09 OLR slope sets the MEP diffusion
    # and shifts polar equilibrium temperature (~268.38 K vs ~269.06 K before fix).
    d2 = tmp_path / "sms09"
    d2.mkdir()
    e_sms = (
        "dMass -1\ndRadius -1\ndRotPeriod 0.00273\ndSemi 1\ndObliquity 23.5\n"
        "saModules poise\niLatCellNum 40\nsClimateModel sea\niNumYears 5\n"
        "iNStepInYear 40\nbSeaIceModel 0\nbCalcAB 1\nbMEPDiff 1\n"
        "iOLRModel sms09\nsaOutputOrder Time TGlobal\n"
        "saGridOutput Time Latitude TempLat\n"
    )
    vplanet(d2, dict(star=SUN, e=e_sms), stop=1, out=1, dolog=0)
    clim_files = glob.glob(str(d2 / "*.Climate"))
    assert clim_files
    rows = [[float(x) for x in l.split()] for l in open(clim_files[0])][-40:]
    assert rows[0][2] == pytest.approx(268.382, abs=0.1)


def test_poise_meridional_flux(tmp_path):
    n = 60
    s_si = (
        "dMass 1.988416e30\ndRadius 6.957e8\ndRotPeriod 2.2e6\n"
        "saModules stellar\nsStellarModel none\ndLuminosity -1\n"
    )
    e_si = (
        "dMass -1\ndRadius -1\ndRotPeriod -1\ndSemi -1\ndObliquity 23.5\n"
        "dEcc 0.0\nsaModules poise\niLatCellNum 60\nsClimateModel ann\n"
        "saOutputOrder Time TGlobal\n"
        "saGridOutput Time Latitude TempLat FluxMerid FluxIn FluxOut\n"
    )
    vplanet(
        tmp_path,
        dict(star=s_si, e=e_si),
        stop=7e7,
        out=3.5e7,
        dolog=0,
        umass="kg",
        ulen="m",
        utime="sec",
    )
    clim_files = glob.glob(str(tmp_path / "*.Climate"))
    assert clim_files
    rows = [[float(x) for x in l.split()] for l in open(clim_files[0])][-n:]
    area = 2.0 * pi * REARTH * REARTH * 2.0 / n
    cum = 0.0
    checked = 0
    for i, r in enumerate(rows):
        if i in (n // 4, n - n // 6):
            expected = cum + 0.5 * (r[4] - r[5]) * area
            assert r[3] == pytest.approx(expected, rel=0.05)
            checked += 1
        cum += (r[4] - r[5]) * area
    assert checked == 2


def test_poise_sea_ice_belt(tmp_path):
    e_belt = (
        "dMass 3.00316726e-06\ndRadius -1.0\ndRotPeriod -1.0\n"
        "dObliquity 85\ndSemi 1.01\ndEcc 0.0\nsaModules poise\n"
        "iLatCellNum 101\nsClimateModel sea\ndTGlobalInit 14.85\n"
        "iNumYears 4\niNStepInYear 60\nbIceSheets 0\n"
        "bSeaIceModel 0\nbSkipSeasEnabled 0\n"
        "dDiffusion 0.1\ndNuLandWater 0.8\ndPlanckA 203.3\ndPlanckB 2.09\n"
        "bCalcAB 0\ndAlbedoLand 0.363\ndAlbedoWater 0.263\n"
        "dHeatCapLand 1.55e7\ndHeatCapWater 4.428e6\ndMixingDepth 70\n"
        "saOutputOrder Time IceBeltSea IceBeltNorthLatSea IceBeltSouthLatSea\n"
    )
    _, fw = vplanet(tmp_path, dict(star=SUN, e=e_belt), stop=1, out=1, dolog=0, eta=0.1)
    row = fw["e"][-1]
    assert row[1] == 1.0
    assert row[2] > 30.0
    assert row[3] < -30.0


def test_auxiliary_output_no_lag(tmp_path):
    star = (
        "dMass 0.2\ndRotPeriod 0.003\ndAge 1e7\nsaModules stellar\n"
        "sStellarModel baraffe\nsXUVModel none\ndSatXUVFrac 1e-3\n"
        "saOutputOrder Time -Luminosity -LXUVStellar\n"
    )
    planet = (
        "dMass -1\ndRadius -1\ndSemi 0.05\nsaModules atmesc\n"
        "dSurfWaterMass -5\nsaOutputOrder Time FXUV\n"
    )
    _, fw = vplanet(
        tmp_path,
        dict(star=star, p=planet),
        stop=1e8,
        out=2e7,
        eta=0.1,
    )
    for row in fw["star"]:
        assert row[2] / row[1] == pytest.approx(1e-3, rel=1e-5)
