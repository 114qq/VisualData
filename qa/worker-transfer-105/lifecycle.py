"""Exercise the #126 boot logic with controlled worker events and real browser timers."""
from pathlib import Path
from playwright.sync_api import sync_playwright

WEB = Path(__file__).resolve().parents[2] / "web"

SETUP = """
({html, scenario}) => {
  document.body.innerHTML = html;
  window.t0 = performance.now();
  const log = window.trace = [];
  const sw = new EventTarget(), pending = new EventTarget(), active = new EventTarget();
  const registration = {installing: pending};
  pending.state = 'installing';
  active.state = 'activated';
  active.postMessage = (_kind, [port]) => { log.push('old cache'); port.postMessage(true); };
  sw.controller = null;
  if (scenario === 'absent') registration.installing = null;
  if (scenario === 'already failed') pending.state = 'redundant';
  if (scenario === 'update failed') registration.active = active;
  if (scenario === 'controlled update') {
    registration.active = sw.controller = active;
    active.postMessage = (_kind, [port]) => { log.push('current cache'); port.postMessage(false); };
  }
  sw.register = async () => {
    if (scenario === 'controlled update') throw Error('test registration failed');
    if (['failed', 'update failed', 'claimed'].includes(scenario)) {
      setTimeout(() => {
        pending.state = scenario === 'claimed' ? 'activated' : 'redundant';
        log.push(pending.state);
        pending.dispatchEvent(new Event('statechange'));
        if (scenario === 'claimed') setTimeout(() => {
          pending.postMessage = (_kind, [port]) => { log.push('new cache'); port.postMessage(true); };
          log.push('claim');
          sw.controller = pending;
          sw.dispatchEvent(new Event('controllerchange'));
        }, 0);
      }, 0);
    }
    return registration;
  };
  Object.defineProperty(navigator, 'serviceWorker', {value: sw});
  window.Engine = class {
    async startGame() {
      window.elapsed = performance.now() - t0;
      log.push('start');
      window.VisualData.ready(() => {}, 3313);
    }
  };
}
"""

CASES = {
    "absent": [],
    "already failed": [],
    "failed": ["redundant"],
    "claimed": ["activated", "claim", "new cache"],
    "update failed": ["redundant"],
    "controlled update": ["current cache"],
    "stuck": [],
}


def main():
    body = (WEB / "shell.html").read_text(encoding="utf-8").split("<body>")[1].split("<script")[0]
    body += '<script type="application/json" id="engine-config">{"serviceWorker":"test"}</script>'
    source = (WEB / "static/app.js").read_text(encoding="utf-8")
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        print("Chrome", browser.version)
        for scenario, trace in CASES.items():
            page = browser.new_page(locale="en-US")
            try:
                page.evaluate(SETUP, dict(html=body, scenario=scenario))
                page.evaluate("() => {\n" + source + "\n}")
                stuck = scenario == "stuck"
                page.wait_for_selector("body[data-ready=true]", state="attached",
                                       timeout=80000 if stuck else 5000)
                elapsed, events = page.evaluate("[window.elapsed, window.trace]")
                label = page.locator("#offline").inner_text()
                print(scenario, round(elapsed, 1), "ms", events, label, flush=True)
                if events != trace + ["start"]:
                    raise AssertionError("Wrong worker observed")
                if label != ("Offline ready" if scenario == "claimed" else "Online only"):
                    raise AssertionError("Wrong cache indicator")
                if stuck and elapsed < 59900:
                    raise AssertionError("Fallback fired early")
            finally:
                page.close()
    print("PASS 7 controlled lifecycle cases with real timeout")


if __name__ == "__main__":
    main()
