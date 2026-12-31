"""Force a state change while app.js is waiting for its first cache reply."""

import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

WEB = Path(__file__).resolve().parents[2] / "web"

# Use the real app, DOM, events and MessagePorts. Only the controller, online
# indicator, visibility and engine lifecycle are controlled in this fixture.
SETUP = """
({html, event, newest}) => {
  document.body.innerHTML = html;
  const sw = new EventTarget();
  sw.register = async () => ({});
  Object.defineProperty(navigator, 'serviceWorker', {value: sw});
  const trace = window.trace = [];
  const NativeChannel = window.MessageChannel;
  let first;
  const current = {postMessage: answer};
  sw.controller = {postMessage: answer};
  window.MessageChannel = class extends NativeChannel {
    constructor() {
      super();
      // Release the old response only once the new response is delivered.
      if (first) this.port1.addEventListener('message', () => first.postMessage(!newest));
    }
  };
  function answer(kind, [port]) {
    if (kind !== 'vdcode:offline-ready') throw Error(kind);
    trace.push(this === current ? 'new' : 'old');
    if (first) return port.postMessage(newest);
    first = port;
    queueMicrotask(() => {
      let target = window;
      if (event === 'controllerchange') {
        sw.controller = current;
        target = sw;
      } else if (event === 'visibilitychange') {
        target = document;
        Object.defineProperty(document, 'hidden', {value: false});
      } else {
        Object.defineProperty(navigator, 'onLine', {value: event === 'online'});
      }
      target.dispatchEvent(new Event(event));
      // The old implementation missed the event. Let it finish as well.
      if (trace.length === 1) first.postMessage(!newest);
    });
  }
  window.Engine = class {
    async startGame() {
      trace.push('start');
      window.VisualData.ready(() => {}, 3313);
    }
  };
}
"""


def exercise(browser):
    body = (WEB / "shell.html").read_text(encoding="utf-8").split("<body>")[1].split("<script")[0]
    body += '<script type="application/json" id="engine-config">{"serviceWorker":"test"}</script>'
    source = (WEB / "static/app.js").read_text(encoding="utf-8")
    failures = []
    for event, newest in (("controllerchange", True), ("online", False),
                          ("offline", True), ("visibilitychange", False)):
        page = browser.new_page(locale="en-US")
        try:
            page.evaluate(SETUP, dict(html=body, event=event, newest=newest))
            page.evaluate("() => {\n" + source + "\n}")
            page.wait_for_selector("body[data-ready=true]", state="attached", timeout=5000)
            trace = page.evaluate("window.trace")
            ready = page.locator("#offline.ready").count() == 1
            expected = ["old", "new" if event == "controllerchange" else "old", "start"]
            print(event, trace, "ready", ready, "expected", newest, flush=True)
            if trace != expected or ready != newest:
                failures.append(event)
        finally:
            page.close()
    if failures:
        raise AssertionError(f"Missed event or stale state: {failures}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("engine", choices=["chromium", "firefox", "webkit"])
    engine = parser.parse_args().engine
    with sync_playwright() as pw:
        options = {"channel": "chrome"} if engine == "chromium" else {}
        browser = getattr(pw, engine).launch(**options)
        print(engine, browser.version, flush=True)
        try:
            exercise(browser)
            print("PASS four cache state transitions before engine ready")
        finally:
            browser.close()
