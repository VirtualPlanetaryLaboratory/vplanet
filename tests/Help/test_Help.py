"""
Raise an error if the long help fails, does not end, or prints a table row of
the wrong width. vplot depends on -H working.

The output is read in chunks and the run is stopped once it passes
iMaxHelpBytes or dTimeoutSeconds, so a help that prints without end fails
the test instead of filling the memory.
"""
import os
import select
import subprocess
import time

import pytest

iMaxHelpBytes = 20000000  # the whole help is ~1.4 MB
dTimeoutSeconds = 120.0
iTableWidth = 88


def fsReadBoundedOutput(process):
    """Read the output until it ends, passes iMaxHelpBytes or dTimeoutSeconds."""
    listChunks, iBytes = [], 0
    dDeadline = time.monotonic() + dTimeoutSeconds
    while iBytes <= iMaxHelpBytes and time.monotonic() < dDeadline:
        listReady, _, _ = select.select([process.stdout], [], [], 1.0)
        if not listReady:
            continue
        bytesChunk = os.read(process.stdout.fileno(), 65536)
        if not bytesChunk:
            break
        listChunks.append(bytesChunk)
        iBytes += len(bytesChunk)
    return b"".join(listChunks).decode(errors="replace")


@pytest.fixture(scope="module")
def tLongHelp():
    """Run vplanet -H from the top-level directory; return its output and exit
    code, None if it had to be stopped."""
    process = subprocess.Popen(
        ["bin/vplanet", "-H"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    )
    iExitCode = None
    try:
        sOutput = fsReadBoundedOutput(process)
        iExitCode = process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass
    finally:
        process.kill()  # does nothing once the process has exited
        process.wait()
    return sOutput, iExitCode


def test_Help(tLongHelp):
    sOutput, iExitCode = tLongHelp
    assert len(sOutput) <= iMaxHelpBytes, (
        f"vplanet -H printed more than {iMaxHelpBytes} bytes: runaway output"
    )
    assert iExitCode == 0, (
        f"vplanet -H failed or did not end within {dTimeoutSeconds} s "
        f"(exit code {iExitCode})"
    )


def test_HelpTableRowsHaveOneWidth(tLongHelp):
    sOutput, _ = tLongHelp
    listWrongRows = [
        sLine
        for sLine in sOutput.splitlines()
        if sLine.startswith(("|", "+")) and len(sLine) != iTableWidth
    ]
    assert not listWrongRows, (
        f"{len(listWrongRows)} help table rows are not {iTableWidth} characters "
        f"wide (a value longer than its field?), e.g.: {listWrongRows[0]}"
    )
