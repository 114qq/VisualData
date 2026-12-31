"""Check the saved results for the Windows missing component regression."""
import json
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parent / "evidence"


def check(value, name):
    if not value:
        raise ValueError(name)


def lines(name):
    return (EVIDENCE / f"{name}.txt").read_text(encoding="utf-8").splitlines()


def main():
    for tag, failures in (("before", 7), ("after", 0)):
        cli = lines("locked-" + tag + "-01")
        check(len(cli) == 29 and cli[-1] == "exit=" + str(int(bool(failures))), tag)
        check(sum(row.startswith("FAIL ") for row in cli) == failures, "refusals")
        check(sum(row.startswith("PASS ") for row in cli) == 28 - failures, "passes")
        gui = lines("dialog-" + tag + "-01")
        check(gui[-2:] == (["Dialog failures = 6", "exit=1"] if failures else
                           ["Dialog failures = 0", "exit=0"]), "dialogs")
        for lang in ("en", "zh_CN", "ja"):
            for command in ("create", "read"):
                expected = "FAIL" if failures else "PASS"
                check(f"{expected} {lang} {command} localized dialog and workspace cleanup" in gui, lang)
    print("PASS old failures reproduced and 28 CLI / 6 localized dialog results checked")
    for name in ("source-after-01", "early-01", "bridge-01", "decoder-01", "new-bridge-01",
                 "new-cli-01", "export-01", "boot-01", "build-new", "web-build-01"):
        check(lines(name)[-1] == "exit=0", name)
    check(lines("source-before-01")[-1] == "exit=1", "source negative")
    ui = lines("godot/run")
    check(len(set(ui)) == len(ui) == 17 and all(row.endswith("exit=0 alerts=0") for row in ui), "UI")
    sizes = json.loads((EVIDENCE / "size.json").read_bytes())
    check(sizes["library"]["members_equal"] == 151 and
          sizes["after_bytes"] - sizes["before_bytes"] == 475, "inventory")
    print("PASS source, packaged codec, 17 Godot checks and local build sizes")
    for engine in ("chromium", "firefox", "webkit"):
        log = lines("browser-" + engine + "-01")
        for suffix in ("", "-mobile"):
            case = engine + suffix
            record = json.loads((EVIDENCE / "web" / (case + ".json")).read_bytes())
            check("PASS " + case in log and log[-1] == "exit=0", case)
            check(record["status"] == "passed" and not record["errors"], case)
            check(record["codec_sha256"] == sizes["vdcode-codec.exe"]["after"][1], case)
            check(record["network"]["wasm_requests"] == 1 and not record["requests_during_roundtrip"], case)
            check(len(record["runs"]) == (2 if suffix else 5), case)
            for sample in record["runs"][1:]:
                check(sample["input_sha256"] == sample["sha256"] and
                      sample["input_bytes"] == sample["output_bytes"], case)
    print("PASS six browser cases matched to the tested Windows executable")


if __name__ == "__main__":
    main()
