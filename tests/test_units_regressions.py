"""Regression tests for input/output unit conversions and energy/fluence outputs."""
import os
import re
import subprocess
from math import pi

import pytest

BIN = os.environ.get(
    "VPLANET", os.path.join(os.path.dirname(__file__), "..", "bin", "vplanet")
)
G = 6.67428e-11
MSUN = 1.988416e30
MEARTH = 5.972186e24
AU = 1.49597870700e11
YR = 3.15576e7
DAY = 86400.0
LSUN = 3.846e26

VPL = """sSystemName s
iVerbose 0
bOverwrite 1
sUnitMass {umass}
sUnitLength {ulen}
sUnitTime {utime}
sUnitAngle deg
bDoLog 1
iDigits 12
bDoForward {fwd}
bVarDt 1
dEta 0.01
dStopTime {stop}
dOutputTime {out}
saBodyFiles {files}
{extra}
"""

STAR = "dMass 1\ndRadius 0.00465\ndRotPeriod 0.1\n"
SUN = STAR + "saModules stellar\nsStellarModel none\ndLuminosity -1\n"
TSTAR = STAR + "saModules eqtide\ndTidalQ 1e5\ndTidalTau 0.01\ndK2 0.5\n"
TPLANET = (
    "dMass -300\ndRadius -10\nsaModules eqtide\nsaTidePerts star\n"
    "dTidalQ 1e4\ndTidalTau 1\ndK2 0.3\ndSemi {a}\ndEcc 0.1\ndRotPeriod 0.01\n"
)


def parse_log_section(text):
    log, units, body = {}, {}, "system"
    for line in text.splitlines():
        m = re.match(r"-+ BODY: (\S+)", line)
        body = m.group(1) if m else body
        m = re.match(r"\((\w+)\) .*\[([^\]]*)\]: (\S+)", line)
        if m:
            units.setdefault(body, {})[m.group(1)] = m.group(2)
            try:
                log.setdefault(body, {})[m.group(1)] = float(m.group(3))
            except ValueError:
                pass
    return log, units


def vplanet(
    path,
    bodies,
    stop=1.0,
    out=None,
    fwd=1,
    extra="",
    umass="solar",
    ulen="AU",
    utime="YEARS",
    args=("-q",),
):
    text = VPL.format(
        fwd=fwd,
        stop=stop,
        out=out if out is not None else stop,
        extra=extra,
        umass=umass,
        ulen=ulen,
        utime=utime,
        files=" ".join(n + ".in" for n in bodies),
    )
    (path / "vpl.in").write_text(text)
    for n, t in bodies.items():
        (path / (n + ".in")).write_text("sName %s\ndRadGyra 0.5\n%s\n" % (n, t))
    r = subprocess.run(
        [BIN, "vpl.in", *args], cwd=path, capture_output=True, text=True, timeout=120
    )
    assert r.returncode == 0, r.stderr
    parts = (path / "s.log").read_text().split("FINAL SYSTEM")
    log, units = parse_log_section(parts[0])
    log_final = parse_log_section(parts[1])[0] if len(parts) > 1 else {}
    fw = {
        n: [
            [float(x) for x in l.split()]
            for l in (path / ("s.%s.forward" % n)).read_text().splitlines()
        ]
        for n in bodies
        if (path / ("s.%s.forward" % n)).exists()
    }
    return log, fw, units, log_final


def test_input_units(tmp_path):
    b = (
        "dMass -1\ndRadius -1\ndMeanMotion 6.283185\nsaModules atmesc\n"
        "dEnvelopeMass 1e-8\ndSurfWaterMass 1e-9\ndOxygenMass 1e-8\n"
    )
    log, _, _, _ = vplanet(
        tmp_path,
        dict(star=SUN.replace("dRotPeriod 0.1", "dRotVel -2"), b=b),
        fwd=0,
    )
    assert log["b"]["EnvelopeMass"] == pytest.approx(1e-8 * MSUN)
    assert log["b"]["SurfWaterMass"] == pytest.approx(1e-9 * MSUN)
    assert log["b"]["OxygenMass"] == pytest.approx(1e-8 * MSUN)
    assert log["b"]["SemiMajorAxis"] == pytest.approx(AU, rel=1e-3)
    assert log["star"]["RotVel"] == pytest.approx(2e3)

    # Positive dWaterMassAtm in kg (previously passed value as unit enum)
    d2 = tmp_path / "magmoc"
    d2.mkdir()
    sun_kg = (
        "dMass 1.988416e30\ndRadius 0.00465\ndRotPeriod 0.1\n"
        "saModules stellar\nsStellarModel none\ndLuminosity -1\n"
    )
    p_mm = (
        "dMass -1\ndRadius -1\ndSemi 1\nsaModules magmoc atmesc\n"
        "dSurfTemp 4000\ndSurfWaterMass -1\ndWaterMassAtm 5\n"
    )
    log2, _, _, _ = vplanet(
        d2,
        dict(star=sun_kg, b=p_mm),
        fwd=0,
        umass="kg",
        ulen="AU",
        utime="YEARS",
    )
    assert log2["b"]["WaterMassMOAtm"] == pytest.approx(5.0, rel=1e-6)

    # dLXUVFlareConst uses power units, not energy flux
    d3 = tmp_path / "flare"
    d3.mkdir()
    s_fl = (
        "dMass 1\ndRadius 0.00465\ndRotPeriod 0.1\nsaModules flare stellar\n"
        "sStellarModel none\ndLuminosity -1\nsFlareFFD NONE\n"
        "dLXUVFlareConst 1e-12\n"
    )
    log3, _, _, _ = vplanet(d3, dict(star=s_fl), fwd=0)
    expected_w = 1e-12 * MSUN * AU * AU / (YR ** 3)
    assert log3["star"]["LXUVFlare"] == pytest.approx(expected_w, rel=1e-5)


def test_negative_outputs(tmp_path):
    d_ref = tmp_path / "ref"
    d_ref.mkdir()
    b_base = TPLANET.format(a=0.05) + "dObliquity 23\n"
    ref_log, _, _, _ = vplanet(
        d_ref, dict(star=TSTAR + "saTidePerts b\n", b=b_base), fwd=0
    )
    b = b_base + "saOutputOrder Time -Obliquity -RotVel -OrbEnergy -DRotPerDtEqtide\n"
    _, fw, _, _ = vplanet(tmp_path, dict(star=TSTAR + "saTidePerts b\n", b=b))
    v = 2 * pi * 10 * 6.3781e6 / (0.01 * YR)
    assert fw["b"][0][1] == pytest.approx(23.0)
    assert fw["b"][0][2] == pytest.approx(v / 1e3)
    assert fw["b"][0][3] == pytest.approx(
        -1e7 * 0.5 * G * MSUN * 300 * MEARTH / (0.05 * AU), rel=1e-4
    )
    drotper_si = ref_log["b"]["DRotPerDtEqtide"]
    assert fw["b"][0][4] == pytest.approx(drotper_si * (YR * 1e6) / DAY, rel=1e-4)


def test_timescales_magmoc_poise_radheat_units(tmp_path):
    # EqTide timescales and rate outputs in non-SI units + decaying timescale
    d1 = tmp_path / "eq"
    d1.mkdir()
    b = (
        TPLANET.format(a=0.03).replace("dRotPeriod 0.01", "dRotPeriod 0.003")
        + "saOutputOrder Time SemiTimeEqtide DMeanMotionDtEqtide DOrbPerDtEqtide\n"
    )
    log1, fw1, _, _ = vplanet(d1, dict(star=TSTAR + "saTidePerts b\n", b=b))
    assert log1["b"]["SemiTimeEqtide"] > 0
    assert fw1["b"][0][1] == pytest.approx(log1["b"]["SemiTimeEqtide"] / YR, rel=1e-5)
    assert fw1["b"][0][2] == pytest.approx(
        log1["b"]["DMeanMotionDtEqtide"] * YR * YR, rel=1e-5
    )
    assert fw1["b"][0][3] == pytest.approx(log1["b"]["DOrbPerDtEqtide"], rel=1e-5)

    # Decaying semi-major axis (da/dt < 0) must give |a / (da/dt)|, not 0
    d1b = tmp_path / "eq_decay"
    d1b.mkdir()
    b_dec = (
        TPLANET.format(a=0.03).replace("dRotPeriod 0.01", "dRotPeriod 0.003")
        + "bForceEqSpin 1\nsaOutputOrder Time SemiMajorAxis DsemiDtEqtide -SemiTimeEqtide\n"
    )
    _, fw1b, _, _ = vplanet(d1b, dict(star=TSTAR + "saTidePerts b\n", b=b_dec))
    assert fw1b["b"][0][2] < 0
    assert fw1b["b"][0][3] == pytest.approx(abs(fw1b["b"][0][1] / fw1b["b"][0][2]), rel=1e-5)

    # MagmOc SurfTemp in K
    d2 = tmp_path / "mm"
    d2.mkdir()
    e_mm = (
        "dMass -1\ndRadius -1\ndSemi 1\nsaModules magmoc atmesc\n"
        "dSurfTemp 4000\ndSurfWaterMass -1\ndWaterMassAtm -5\n"
    )
    log2, _, _, _ = vplanet(d2, dict(star=SUN, e=e_mm), fwd=0)
    assert log2["e"]["SurfTemp"] == pytest.approx(4000.0, rel=1e-5)

    # POISE TGlobal unit label is K, not sec
    d3 = tmp_path / "poise"
    d3.mkdir()
    e_p = (
        "dMass -1\ndRadius -1\ndRotPeriod -1\ndSemi 1\ndObliquity 23\n"
        "saModules poise\nsClimateModel sea\niNumYears 2\niLatCellNum 40\n"
        "saOutputOrder Time TGlobal\n"
    )
    _, _, units3, _ = vplanet(d3, dict(star=SUN, e=e_p), stop=1.0)
    assert units3["e"]["TGlobal"] == "K"

    # RadHeat -40KNumMan in primordial Earth numbers (~1, not 2.6e32)
    d4 = tmp_path / "rh"
    d4.mkdir()
    e_rh = (
        "dMass -1\ndRadius -1\ndRotPeriod 0.0027\nsaModules radheat\n"
        "saOutputOrder Time -40KNumMan\n"
    )
    _, fw4, _, _ = vplanet(d4, dict(e=e_rh), stop=1.0)
    assert fw4["e"][0][1] == pytest.approx(1.0, rel=0.01)


def test_cumulative_xuv_flux_starts_at_zero(tmp_path):
    star = (
        "dMass 1.988416e30\ndRadius 6.957e8\ndRotPeriod 1e6\n"
        "saModules stellar\nsStellarModel none\ndLuminosity -1\n"
        "sXUVModel none\ndSatXUVFrac 1e-3\n"
    )
    planet = (
        "dMass -1\ndRadius -1\ndRotPeriod 86400\ndSemi -1\n"
        "saModules atmesc\ndSurfWaterMass -1\n"
        "saOutputOrder Time CumulativeXUVFlux FXUV\n"
    )
    _, fw, _, log_final = vplanet(
        tmp_path,
        dict(star=star, b=planet),
        stop=1e6,
        out=1e5,
        umass="kg",
        ulen="m",
        utime="sec",
    )
    assert fw["b"][0][1] == pytest.approx(0.0, abs=1e-12)
    fxuv = fw["b"][0][2]
    assert log_final["b"]["CumulativeXUVFlux"] == pytest.approx(fxuv * 1e6, rel=1e-4)


def test_orbkinenergy_output(tmp_path):
    b = (
        TPLANET.format(a=0.05)
        + "saOutputOrder Time OrbKinEnergy TotOrbEnergy\n"
    )
    _, fw, _, _ = vplanet(tmp_path, dict(star=TSTAR + "saTidePerts b\n", b=b))
    expected = (
        G * MSUN * 300 * MEARTH / (2.0 * 0.05 * AU) / (MSUN * AU * AU / (YR * YR))
    )
    assert fw["b"][0][1] == pytest.approx(expected, rel=1e-4)
