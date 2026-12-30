"""Regression tests for tides, DistOrb, DistRot, SpiNBody, and Binary fixes."""
import os
import re
import subprocess
from math import cos, degrees, hypot, pi, radians, sin, sqrt

import pytest

BIN = os.environ.get(
    "VPLANET", os.path.join(os.path.dirname(__file__), "..", "bin", "vplanet")
)
G = 6.67428e-11
MSUN = 1.988416e30
MEARTH = 5.972186e24
AU = 1.49597870700e11
YR = 3.15576e7
LSUN = 3.846e26

VPL = """sSystemName s
iVerbose 0
bOverwrite 1
sUnitMass solar
sUnitLength AU
sUnitTime YEARS
sUnitAngle deg
bDoLog 1
iDigits 12
bDoForward {fwd}
bVarDt {vardt}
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


def vplanet(path, bodies, stop=1.0, out=None, fwd=1, extra="", vardt=1, args=("-q",)):
    text = VPL.format(
        fwd=fwd,
        vardt=vardt,
        stop=stop,
        out=out if out is not None else stop,
        extra=extra,
        files=" ".join(n + ".in" for n in bodies),
    )
    (path / "vpl.in").write_text(text)
    for n, t in bodies.items():
        (path / (n + ".in")).write_text("sName %s\ndRadGyra 0.5\n%s\n" % (n, t))
    r = subprocess.run(
        [BIN, "vpl.in", *args], cwd=path, capture_output=True, text=True, timeout=120
    )
    assert r.returncode == 0, r.stderr
    log, units, body = {}, {}, "system"
    for line in (path / "s.log").read_text().split("FINAL SYSTEM")[0].splitlines():
        m = re.match(r"-+ BODY: (\S+)", line)
        body = m.group(1) if m else body
        m = re.match(r"\((\w+)\) .*\[([^\]]*)\]: (\S+)", line)
        if m:
            units.setdefault(body, {})[m.group(1)] = m.group(2)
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
    return log, fw, units


def orbit(a, e, inc, lp, la, extra="", modules="distorb"):
    return (
        "dMass -10\ndRadius -3\ndRotPeriod 0.0027\nsaModules %s\n"
        "dSemi %g\ndEcc %g\ndInc %g\ndLongP %g\ndLongA %g\n%s"
        "saOutputOrder Time Eccentricity -LongP Inc\n"
        % (modules, a, e, inc, lp, la, extra)
    )


def test_rd4_f4_apsidal_rate(tmp_path):
    p_in = (
        "dMass 1e-9\ndRadius -3\ndRotPeriod 0.0027\nsaModules distorb\n"
        "dSemi 0.4\ndEcc 0.5\ndInc 1\ndLongP 0\ndLongA 0\nsOrbitModel rd4\n"
        "saOutputOrder Time Eccentricity -LongP\n"
    )
    p_out = (
        "dMass 1e-3\ndRadius -3\ndRotPeriod 0.0027\nsaModules distorb\n"
        "dSemi 1.0\ndEcc 0.0\ndInc 1\ndLongP 0\ndLongA 0\n"
        "saOutputOrder Time Eccentricity -LongP\n"
    )
    _, fw, _ = vplanet(tmp_path, dict(star=STAR, b=p_in, c=p_out), stop=2000)
    rate_deg_per_kyr = ((fw["b"][-1][2] - fw["b"][0][2]) % 360.0) / 2.0
    assert rate_deg_per_kyr == pytest.approx(89.7175, rel=0.005)


def test_ll2_nonzero_age(tmp_path):
    a = "dAge 1e6\n"
    _, fw, _ = vplanet(
        tmp_path,
        dict(
            star=STAR + a,
            b=orbit(0.5, 0.05, 2, 30, 40, a + "sOrbitModel ll2\n"),
            c=orbit(1, 0.08, 1, 200, 300, a),
        ),
        stop=50,
    )
    assert fw["b"][-1][1] == pytest.approx(0.05, rel=0.01)
    assert fw["b"][-1][2] == pytest.approx(30.48, rel=0.05)


def test_default_orbit_model_runs(tmp_path):
    vplanet(
        tmp_path,
        dict(star=STAR, b=orbit(0.5, 0.05, 1, 30, 0), c=orbit(1, 0.08, 1, 200, 90)),
    )


def test_halt_max_mutual_inc(tmp_path):
    _, fw, _ = vplanet(
        tmp_path,
        dict(
            star=STAR,
            b=orbit(0.5, 0.05, 20, 30, 0, "sOrbitModel rd4\n"),
            c=orbit(1, 0.08, 20, 200, 180),
        ),
        stop=1e4,
        extra="dHaltMaxMutualInc 10",
    )
    assert fw["b"][-1][0] < 1e4


def test_inv_plane_coplanar(tmp_path):
    _, fw, _ = vplanet(
        tmp_path,
        dict(
            star=STAR,
            b=orbit(0.5, 0.05, 0, 30, 0, "sOrbitModel rd4\nbInvPlane 1\n"),
            c=orbit(1, 0.08, 0, 200, 0),
        ),
    )
    assert fw["b"][0][1:3] == pytest.approx([0.05, 30])


def test_spinbody_coplanar_elements(tmp_path):
    star = STAR + "saModules spinbody\nbUseOrbParams 1\ndMeanA 0\n"
    planet = (
        "dMass -1\ndRadius -1\ndRotPeriod 0.0027\ndSemi 1\nsaModules spinbody\n"
        "dEcc 0.1\ndInc 0\ndLongA 0\ndLongP 100\ndMeanA 40\nbUseOrbParams 1\n"
        "saOutputOrder Time -LongP -ArgP -MeanAnomaly\n"
    )
    _, fw, _ = vplanet(tmp_path, dict(star=star, p=planet), stop=0.01)
    assert fw["p"][0][1] == pytest.approx(100.0, rel=1e-4)
    assert fw["p"][0][2] == pytest.approx(100.0, rel=1e-4)
    assert fw["p"][0][3] == pytest.approx(40.0, rel=1e-4)


def test_ll2_force_prec_rate(tmp_path):
    p_b = (
        "dMass -10\ndRadius -3\ndRotPeriod 0.0027\nsaModules distorb distrot\n"
        "dSemi 0.5\ndEcc 0.0\ndInc 0.001\ndLongP 0\ndLongA 0\n"
        "sOrbitModel ll2\ndObliquity 20\ndPrecA 10\n"
        "bForcePrecRate 1\ndPrecRate 1e-11\n"
        "saOutputOrder Time -PrecA -Obliquity\n"
    )
    p_c = orbit(10.0, 0.0, 0.001, 0, 0)
    _, fw, _ = vplanet(tmp_path, dict(star=STAR, b=p_b, c=p_c), stop=1000)
    delta_prec = (fw["b"][-1][1] - fw["b"][0][1]) % 360.0
    expected = degrees(1e-11 * 1000 * YR) % 360.0
    assert delta_prec == pytest.approx(expected, rel=0.02)


def test_cosobl_with_default_rotation(tmp_path):
    p_b = (
        "dMass -1\ndRadius -1\nsaModules distorb distrot\n"
        "dSemi 1\ndLongP 0\ndLongA 0\nsOrbitModel rd4\ndCosObl 0.5\n"
    )
    p_c = orbit(5.0, 0.01, 1.0, 0, 0)
    log, _, _ = vplanet(tmp_path, dict(star=STAR, b=p_b, c=p_c), fwd=0)
    assert degrees(log["b"]["Obliquity"]) == pytest.approx(60.0, rel=1e-4)


def test_force_eq_spin_false(tmp_path):
    log, _, _ = vplanet(
        tmp_path,
        dict(
            star=TSTAR + "saTidePerts b\n",
            b=TPLANET.format(a=0.05) + "bForceEqSpin 0\n",
        ),
        fwd=0,
    )
    assert log["b"]["RotPer"] == pytest.approx(0.01 * YR)


def test_ctl_power_is_additive(tmp_path):
    def power(names):
        d = tmp_path / "".join(names)
        d.mkdir()
        b = {n: TPLANET.format(a=dict(b=0.05, c=0.1)[n]) for n in names}
        log, _, _ = vplanet(
            d,
            dict(
                star=TSTAR + "sTideModel t8\nsaTidePerts %s\n" % " ".join(names),
                **b,
            ),
            fwd=0,
        )
        return log["star"]["PowerEqtide"]

    assert power(["b", "c"]) == pytest.approx(power(["b"]) + power(["c"]), rel=1e-6)


def test_eqtide_power_matches_equilibrium(tmp_path):
    log, _, units = vplanet(
        tmp_path,
        dict(
            star=TSTAR + "saTidePerts b\n",
            b=TPLANET.format(a=0.05) + "bForceEqSpin 1\n",
        ),
        fwd=0,
    )
    assert log["b"]["EqTidePower"] == pytest.approx(log["b"]["PowerEqtide"], rel=1e-6)
    assert units["b"]["EqTidePower"] == units["b"]["PowerEqtide"]


def test_star_dobl_dt_eqtide_outputs(tmp_path):
    star = (
        TSTAR
        + "saTidePerts b\ndObliquity 20\n"
        + "saOutputOrder Time DOblDtEqtide DXoblDtEqtide DYoblDtEqtide DZoblDtEqtide\n"
    )
    _, fw, _ = vplanet(
        tmp_path,
        dict(star=star, b=TPLANET.format(a=0.05)),
        stop=1.0,
    )
    row = fw["star"][0]
    assert row[4] == pytest.approx(-sin(radians(20.0)) * radians(row[1]), rel=1e-4)


def test_atmesc_keeps_tidal_q(tmp_path):
    p = (
        TPLANET.format(a=0.05).replace("saModules eqtide", "saModules atmesc eqtide")
        + "dSurfWaterMass -1\n"
    )
    log, _, _ = vplanet(
        tmp_path,
        dict(
            star=TSTAR.replace("eqtide", "eqtide stellar")
            + "sStellarModel none\ndLuminosity -1\nsaTidePerts b\n",
            b=p,
        ),
        fwd=0,
    )
    assert log["b"]["ImK2"] == pytest.approx(-0.3 / 1e4)


def test_atmesc_envelope_default_benvtides(tmp_path):
    p = (
        "dMass -5\ndRadius -2\ndRotPeriod 0.0027\ndSemi 0.05\n"
        "saModules atmesc eqtide\nsaTidePerts star\n"
        "dEnvelopeMass -0.1\ndTidalQ 100\ndK2 0.3\n"
        "sPlanetRadiusModel lopez12\n"
    )
    log, _, _ = vplanet(
        tmp_path,
        dict(
            star=TSTAR.replace("eqtide", "eqtide stellar")
            + "sStellarModel none\ndLuminosity -1\nsaTidePerts b\n",
            b=p,
        ),
        fwd=0,
    )
    assert log["b"]["ImK2"] == pytest.approx(-0.3 / 100.0)


def test_ocean_tidal_q_output(tmp_path):
    p = (
        "dMass -5\ndRadius -2\ndRotPeriod 0.0027\ndSemi 0.05\n"
        "saModules atmesc eqtide\nsaTidePerts star\n"
        "bOceanTides 1\nbUseOuterTidalQ 1\ndSurfWaterMass -1\n"
        "dK2Ocean 0.3\ndTidalQOcean 12\n"
    )
    log, _, _ = vplanet(
        tmp_path,
        dict(
            star=TSTAR.replace("eqtide", "eqtide stellar")
            + "sStellarModel none\ndLuminosity -1\nsaTidePerts b\n",
            b=p,
        ),
        fwd=0,
    )
    assert log["b"]["OceanTidalQ"] == pytest.approx(12.0, rel=1e-6)
    assert log["b"]["TidalQ"] == pytest.approx(12.0, rel=1e-6)


def test_binary_periastron_and_flux(tmp_path):
    s = "dMass %g\ndRadius 0.003\ndRotPeriod 0.1\nsaModules binary\niBodyType 1\n"
    _, fw, _ = vplanet(
        tmp_path,
        dict(
            a=s % 0.7 + "saOutputOrder Time -BinPriR\n",
            b=s % 0.3 + "dSemi 0.2\ndEcc 0.3\ndLongP 50\ndLL13PhiAB 0\n",
            c="dMass -1\ndRadius -1\ndRotPeriod 0.1\nsaModules binary\niBodyType 0\ndSemi 1\n",
        ),
        stop=1e-6,
    )
    assert fw["a"][0][1] == pytest.approx(0.3 * 0.2 * 0.7)

    # Orbit-averaged instellation around a tight binary (a_bin << a_cbp)
    d2 = tmp_path / "flux"
    d2.mkdir()
    sb = (
        "dMass 0.5\ndRadius 0.003\ndRotPeriod 0.1\nsaModules binary stellar\n"
        "sStellarModel none\ndLuminosity -0.5\niBodyType 1\n"
    )
    cbp = (
        "dMass -1\ndRadius -1\ndRotPeriod 0.1\nsaModules binary\n"
        "iBodyType 0\ndSemi 1.0\ndFreeEcc 0.4\n"
    )
    log, _, _ = vplanet(
        d2,
        dict(a=sb, b=sb + "dSemi 1e-4\ndEcc 0.0\n", c=cbp),
        fwd=0,
    )
    a = log["c"]["SemiMajorAxis"]
    e = log["c"]["Eccentricity"]
    expected = LSUN / (4.0 * pi * a * a * sqrt(1.0 - e * e))
    assert log["c"]["Instellation"] == pytest.approx(expected, rel=0.005)


def test_binary_ll13_dk0_sign(tmp_path):
    m0, m1 = 0.7 * MSUN, 0.2 * MSUN
    a_bin = 0.22 * AU
    n_ab = sqrt(G * (m0 + m1) / (a_bin ** 3))
    h_sec = 2000.0
    h_yr = h_sec / YR
    n_steps = 120

    s_a = "dMass 0.7\ndRadius 0.003\ndRotPeriod 0.1\nsaModules binary\niBodyType 1\n"
    s_b = (
        "dMass 0.2\ndRadius 0.002\ndRotPeriod 0.1\nsaModules binary\niBodyType 1\n"
        "dSemi 0.22\ndEcc 0.0\ndLongP 0.0\ndLL13PhiAB 0.0\n"
    )
    cbp = (
        "dMass -1e-6\ndRadius -1\ndRotPeriod 0.1\nsaModules binary\niBodyType 0\n"
        "dSemi 0.9\ndFreeEcc 0.0\nsaOutputOrder Time CBPR CBPPhi\n"
    )
    _, fw, _ = vplanet(
        tmp_path,
        dict(a=s_a, b=s_b, c=cbp),
        stop=n_steps * h_yr,
        out=h_yr,
        vardt=0,
        extra="dTimeStep %.16e" % h_yr,
    )
    rows = fw["c"]
    xs = [r[1] * AU * cos(radians(r[2])) for r in rows]
    ys = [r[1] * AU * sin(radians(r[2])) for r in rows]
    err_sq, ref_sq = 0.0, 0.0
    for i in range(1, len(rows) - 1):
        t = rows[i][0] * YR
        ax = (xs[i + 1] - 2.0 * xs[i] + xs[i - 1]) / (h_sec * h_sec)
        ay = (ys[i + 1] - 2.0 * ys[i] + ys[i - 1]) / (h_sec * h_sec)
        th = n_ab * t
        x1 = a_bin * m0 / (m0 + m1) * cos(th)
        y1 = a_bin * m0 / (m0 + m1) * sin(th)
        x0 = -a_bin * m1 / (m0 + m1) * cos(th)
        y0 = -a_bin * m1 / (m0 + m1) * sin(th)
        d0 = hypot(xs[i] - x0, ys[i] - y0)
        d1 = hypot(xs[i] - x1, ys[i] - y1)
        gx = -G * (m0 * (xs[i] - x0) / d0 ** 3 + m1 * (xs[i] - x1) / d1 ** 3)
        gy = -G * (m0 * (ys[i] - y0) / d0 ** 3 + m1 * (ys[i] - y1) / d1 ** 3)
        err_sq += (ax - gx) ** 2 + (ay - gy) ** 2
        ref_sq += gx ** 2 + gy ** 2
    assert sqrt(err_sq / ref_sq) < 2e-3
