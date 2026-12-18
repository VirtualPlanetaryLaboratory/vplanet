"""Run every test's simulation with a debug build of vplanet that traps floating-point exceptions (invalid
operation, overflow and division by zero on x86-64) and report the tests whose simulation did not exit cleanly.

Usage: python floatingpoint.py   (from the tests directory)
A trapped exception kills vplanet with SIGFPE. When gdb is available, the failing test is rerun under gdb and the
backtrace, which names the source line of the exception, is printed with the SSE status register, whose flags
(IE invalid, ZE divide-by-zero, OE overflow) name the exception.
"""
import os
import shutil
import signal
import subprocess
import sys

sTestsDir = os.path.dirname(os.path.abspath(__file__))
sBinary = os.path.join(sTestsDir, "..", "bin", "vplanet")


def fnBuildVplanet():
    print("Building VPLanet...", end="", flush=True)
    subprocess.run(["make", "debug"], cwd=os.path.join(sTestsDir, ".."), check=True, capture_output=True)
    if not os.path.isfile(sBinary):
        sys.exit("ERROR: make debug did not produce " + sBinary)
    print("done.", flush=True)


def flistTestDirs():
    listTestDirs = []
    for sModule in sorted(next(os.walk(sTestsDir))[1]):
        for sTest in sorted(next(os.walk(os.path.join(sTestsDir, sModule)))[1]):
            if "pycache" not in sTest:
                listTestDirs.append(os.path.join(sModule, sTest))
    return listTestDirs


def fiRunSimulation(sTestDir):
    sOutput = os.path.basename(sTestDir) + ".floatingpoint"
    with open(os.path.join(sTestsDir, sTestDir, sOutput), "w") as fileOutput:
        processRun = subprocess.run([sBinary, "vpl.in"], cwd=os.path.join(sTestsDir, sTestDir),
                                    stdout=fileOutput, stderr=subprocess.STDOUT)
    return processRun.returncode


def fsDescribeExit(iReturnCode):
    if iReturnCode < 0:
        return "killed by " + signal.Signals(-iReturnCode).name
    return "exit status %d" % iReturnCode


def fnPrintBacktrace(sTestDir):
    if shutil.which("gdb") is None:
        print("    (install gdb to see where the exception occurred)")
        return
    listCommand = ["gdb", "-batch", "-ex", "run", "-ex", "bt", "-ex", "info registers mxcsr", "--args", sBinary,
                   "vpl.in"]
    processGdb = subprocess.run(listCommand, cwd=os.path.join(sTestsDir, sTestDir), capture_output=True, text=True)
    for sLine in processGdb.stdout.splitlines():
        if sLine.startswith("#") or "SIGFPE" in sLine or sLine.startswith("mxcsr"):
            print("    " + sLine)


def fbTestPasses(sTestDir):
    iReturnCode = fiRunSimulation(sTestDir)
    if iReturnCode == 0:
        print(sTestDir + ": pass", flush=True)
        return True
    print(sTestDir + ": FAIL (" + fsDescribeExit(iReturnCode) + ")", flush=True)
    fnPrintBacktrace(sTestDir)
    return False


def main():
    fnBuildVplanet()
    listTestDirs = flistTestDirs()
    listFailed = [sTestDir for sTestDir in listTestDirs if not fbTestPasses(sTestDir)]
    if listFailed:
        sys.exit("%d/%d test(s) failed: %s" % (len(listFailed), len(listTestDirs), " ".join(listFailed)))
    print("No floating point errors found!")


if __name__ == "__main__":
    main()
