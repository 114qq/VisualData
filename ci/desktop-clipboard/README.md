# Isolated release clipboard check · #67

The [candidate](candidate.json) fixes the product revision, [artifact run](https://github.com/114qq/VisualData/actions/runs/52204180598), both package digests, PCKs, codecs, and the Linux producer's binary and empty cards. This is QA-only. The existing products remain at [#73](https://github.com/114qq/VisualData/pull/73). Do not run the write test on a personal desktop.

The [workflow](../../.github/workflows/visualdata-clipboard.yml) runs on disposable GitHub-hosted Windows and Ubuntu desktops. Its source gate requires a same-repository owner PR and the pinned base. It has read-only repository and artifact permissions. The test fails on unavailable or mismatched archives. For a later candidate, refresh the pin, base branch filter and immutable evidence links together.

The helper builds a separate entry point with the existing interchange packer. The runtime mounts the verified product pack in a temporary extraction and uses the actual Advanced inspection button. A separate OS process must read the expected 64 ASCII bytes immediately after each copy, with no stripping of whitespace. The expected values are computed independently from fixed input bytes. A different second digest detects stale selection data. The reader never prints unknown clipboard contents. The controller waits without blocking the Godot event loop during X11 selection transfer.

The guard and lack of an interactive operator do not make this manual GUI acceptance. The Windows run also imports the binary fixture, generates a verified preview, activates Copy image, requires an external process to read a 720×900 bitmap and pastes it back. On Linux an external X11 selection owner supplies the verified PNG. Both pasted images must trigger a new decode and recover the exact seven bytes. Linux image copy from Create, Wayland, remote desktops and physical experiments remain outside this test.

For #69 require one pending Copy image operation, continued frame progress and restored controls. Report callback time, completion time and maximum observed frame gap separately. Previous pin and hosted results remain in Git history.
