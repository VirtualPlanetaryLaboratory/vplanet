import pathlib
import shutil
import subprocess

import astropy.units as u
import vplanet

TEST_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = TEST_DIR.parents[2]
VPLANET_BIN = REPO_ROOT / "bin" / "vplanet"


def _run_vplanet(workdir):
    return subprocess.run(
        [str(VPLANET_BIN), "vpl.in"],
        cwd=workdir,
        capture_output=True,
        text=True,
        check=True,
    )


def _copy_base_inputs(dst):
    for name in ("vpl.in", "sun.in", "earth.in"):
        shutil.copy2(TEST_DIR / name, dst / name)


def test_poise_default_halt_max_ecc(vplanet_output):
    """POISE halts by default once eccentricity reaches 0.9."""
    final_time = vplanet_output.log.final.system.Time
    final_ecc = vplanet_output.log.final.earth.Eccentricity
    ecc_series = vplanet_output.earth.Eccentricity

    assert final_time < 60.0 * u.yr
    assert final_ecc >= 0.9
    assert ecc_series[-1] >= 0.9
    assert ecc_series[-2] < 0.9


def test_poise_custom_stricter_halt_max_ecc(tmp_path):
    """An explicit stricter dHaltMaxEcc overrides POISE's 0.9 default."""
    _copy_base_inputs(tmp_path)
    with open(tmp_path / "earth.in", "a") as f:
        f.write("dHaltMaxEcc       0.87\n")

    proc = _run_vplanet(tmp_path)
    assert "HALT: e[1]" in proc.stdout
    assert "max e = 0.870000" in proc.stdout
    assert proc.stdout.endswith("Simulation completed.\n")

    out = vplanet.get_output(path=str(tmp_path), sysname="haltmaxecc")
    assert out.log.final.system.Time < 17.0 * u.yr
    assert 0.87 <= out.log.final.earth.Eccentricity < 0.9


def test_poise_explicit_higher_and_disabled_halt_max_ecc(tmp_path):
    """Explicit dHaltMaxEcc > 0.9 or == 1 overrides POISE's 0.9 default."""
    higher_dir = tmp_path / "higher"
    higher_dir.mkdir()
    _copy_base_inputs(higher_dir)
    with open(higher_dir / "earth.in", "a") as f:
        f.write("dHaltMaxEcc       0.93\n")

    proc_higher = _run_vplanet(higher_dir)
    assert "HALT: e[1]" in proc_higher.stdout
    assert "max e = 0.930000" in proc_higher.stdout
    out_higher = vplanet.get_output(path=str(higher_dir), sysname="haltmaxecc")
    assert 20.0 * u.yr < out_higher.log.final.system.Time < 60.0 * u.yr
    assert out_higher.log.final.earth.Eccentricity >= 0.93

    disabled_dir = tmp_path / "disabled"
    disabled_dir.mkdir()
    _copy_base_inputs(disabled_dir)
    with open(disabled_dir / "earth.in", "a") as f:
        f.write("dHaltMaxEcc       1.0\n")

    proc_disabled = _run_vplanet(disabled_dir)
    assert "HALT:" not in proc_disabled.stdout
    assert "Evolution completed." in proc_disabled.stdout
    out_disabled = vplanet.get_output(
        path=str(disabled_dir), sysname="haltmaxecc"
    )
    assert out_disabled.log.final.system.Time >= 60.0 * u.yr
    assert out_disabled.log.final.earth.Eccentricity > 0.94


def test_poise_below_default_threshold_completes(tmp_path):
    """POISE runs to completion when eccentricity stays below 0.9."""
    _copy_base_inputs(tmp_path)
    earth_text = (tmp_path / "earth.in").read_text()
    earth_text = earth_text.replace(
        "dEcc              0.85", "dEcc              0.20"
    )
    earth_text = earth_text.replace(
        "dEccAmp           0.20", "dEccAmp           0.10"
    )
    (tmp_path / "earth.in").write_text(earth_text)

    proc = _run_vplanet(tmp_path)
    assert "HALT:" not in proc.stdout
    assert "Evolution completed." in proc.stdout
    out = vplanet.get_output(path=str(tmp_path), sysname="haltmaxecc")
    assert out.log.final.system.Time >= 60.0 * u.yr


def test_multiple_poise_bodies_default_halt(tmp_path):
    """Multiple POISE bodies do not conflict and each gets the 0.9 default."""
    _copy_base_inputs(tmp_path)
    vpl_text = (tmp_path / "vpl.in").read_text().replace(
        "saBodyFiles   sun.in earth.in",
        "saBodyFiles   sun.in earth.in mars.in",
    )
    (tmp_path / "vpl.in").write_text(vpl_text)

    # Keep earth below 0.9 while mars crosses 0.9.
    mars_text = (
        (tmp_path / "earth.in")
        .read_text()
        .replace("sName             earth", "sName             mars")
        .replace("dSemi             1.0", "dSemi             1.5")
    )
    (tmp_path / "mars.in").write_text(mars_text)

    earth_text = (tmp_path / "earth.in").read_text()
    earth_text = earth_text.replace(
        "dEcc              0.85", "dEcc              0.20"
    )
    earth_text = earth_text.replace(
        "dEccAmp           0.20", "dEccAmp           0.10"
    )
    (tmp_path / "earth.in").write_text(earth_text)

    proc = _run_vplanet(tmp_path)
    assert "HALT: e[2]" in proc.stdout
    assert "max e = 0.900000" in proc.stdout
    out = vplanet.get_output(path=str(tmp_path), sysname="haltmaxecc")
    assert out.log.final.system.Time < 60.0 * u.yr
    assert out.log.final.mars.Eccentricity >= 0.9


def test_distorb_poise_preserves_distorb_limit(tmp_path):
    """DistOrb's stricter 0.6627434 limit still applies unless overridden."""

    def _setup_distorb_poise(case_dir, init_ecc, override_max_ecc):
        case_dir.mkdir()
        shutil.copy2(TEST_DIR / "sun.in", case_dir / "sun.in")
        (case_dir / "vpl.in").write_text(
            "sSystemName   distorbpoise\n"
            "iVerbose      5\n"
            "iDigits       6\n"
            "bOverwrite    1\n"
            "sUnitMass     solar\n"
            "sUnitLength   au\n"
            "sUnitTime     y\n"
            "sUnitAngle    d\n"
            "bDoLog        1\n"
            "saBodyFiles   sun.in earth.in jupiter.in\n"
            "bDoForward    1\n"
            "bVarDt        1\n"
            "dEta          0.1\n"
            "dStopTime     5\n"
            "dOutputTime   5\n"
        )
        (case_dir / "earth.in").write_text(
            "sName             earth\n"
            "saModules         distorb poise\n"
            "sOrbitModel       rd4\n"
            "dMass             3.00316726e-06\n"
            "dRadius           -1.00\n"
            "dRotPeriod        -1.00000\n"
            "dObliquity        23.5\n"
            "dSemi             1.0\n"
            f"dEcc              {init_ecc}\n"
            "dInc              5e-5\n"
            "dLongP            102.94719\n"
            "dLongA            348.73936\n"
            "dDynEllip         0.0\n"
            "dPrecA            0.0\n"
            f"bOverrideMaxEcc   {override_max_ecc}\n"
            "iLatCellNum       31\n"
            "sClimateModel     sea\n"
            "dTGlobalInit      14.85\n"
            "iNumYears         1\n"
            "iNStepInYear      40\n"
            "bIceSheets        0\n"
            "bSeaIceModel      0\n"
            "bSkipSeasEnabled  0\n"
            "dDiffusion        0.58\n"
            "dNuLandWater      0.8\n"
            "dPlanckA          203.3\n"
            "dPlanckB          2.09\n"
            "dAlbedoLand       0.363\n"
            "dAlbedoWater      0.263\n"
            "dHeatCapLand      1.55e7\n"
            "dHeatCapWater     4.428e6\n"
            "dMixingDepth      70\n"
            "saOutputOrder     Time Ecce\n"
        )
        (case_dir / "jupiter.in").write_text(
            "sName             jupiter\n"
            "saModules         distorb\n"
            "dMass             9.54502e-4\n"
            "dRadius           -1.50000\n"
            "dRotPeriod        -1.00000\n"
            "dObliquity        0.0\n"
            "dSemi             5.20336301\n"
            "dEcc              0.04839266\n"
            "dInc              1.30530\n"
            "dLongP            14.75385\n"
            "dLongA            100.55615\n"
            "saOutputOrder     Time Ecce\n"
        )

    # Without bOverrideMaxEcc, DistOrb's 0.6627434 limit triggers at e=0.70.
    default_dir = tmp_path / "distorb_default"
    _setup_distorb_poise(default_dir, init_ecc=0.70, override_max_ecc=0)
    proc_default = _run_vplanet(default_dir)
    assert "HALT: e[1]" in proc_default.stdout
    assert "max e = 0.662743" in proc_default.stdout

    # With bOverrideMaxEcc=1, e=0.70 runs past DistOrb's limit while e=0.91
    # still halts at POISE's 0.9 default.
    override_ok_dir = tmp_path / "distorb_override_ok"
    _setup_distorb_poise(override_ok_dir, init_ecc=0.70, override_max_ecc=1)
    proc_ok = _run_vplanet(override_ok_dir)
    assert "HALT:" not in proc_ok.stdout
    assert "Evolution completed." in proc_ok.stdout

    override_halt_dir = tmp_path / "distorb_override_halt"
    _setup_distorb_poise(override_halt_dir, init_ecc=0.91, override_max_ecc=1)
    proc_halt = _run_vplanet(override_halt_dir)
    assert "HALT: e[1]" in proc_halt.stdout
    assert "max e = 0.900000" in proc_halt.stdout


def test_help_lists_poise_for_halt_max_ecc():
    """vplanet -h lists POISE as a module supporting dHaltMaxEcc."""
    proc = subprocess.run(
        [str(VPLANET_BIN), "-h"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    matching = [
        line for line in proc.stdout.splitlines() if "dHaltMaxEcc" in line
    ]
    assert matching
    assert "POISE" in matching[0]
