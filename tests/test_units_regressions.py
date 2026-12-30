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
