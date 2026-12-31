"""Record WASM response events in both the local page and its installing worker."""
import argparse
import json
from pathlib import Path
import sys
import threading

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "web"))
from serve import server


def require(value, reason):
    if not value:
        raise AssertionError(reason)


class Trace:
    def __init__(self, cdp, origin):
        self.cdp, self.origin = cdp, origin
        self.rows = {}
        self.worker_events = []
        self.errors = []
        cdp.on("Target.attachedToTarget", self.attach)
        cdp.on("Target.receivedMessageFromTarget", self.message)
        for name in ("requestWillBeSent", "responseReceived", "loadingFinished", "loadingFailed"):
            cdp.on("Network." + name, lambda params, key=name: self.event("page", key, params))
        cdp.on("ServiceWorker.workerVersionUpdated", self.states)
        cdp.send("ServiceWorker.enable")
        cdp.send("Network.enable")
        cdp.send("Target.setAutoAttach", {
            "autoAttach": True, "waitForDebuggerOnStart": True, "flatten": False,
            "filter": [{"type": "service_worker"}, {"exclude": True}]})

    def states(self, event):
        for item in event["versions"]:
            if item["scriptURL"] == self.origin + "/index.service.worker.js":
                self.worker_events.append(item["status"])

    def attach(self, event):
        def send(n, method):
            self.cdp.send("Target.sendMessageToTarget", {
                "sessionId": event["sessionId"], "message": json.dumps({"id": n, "method": method})})
        try:
            if event["targetInfo"]["url"] == self.origin + "/index.service.worker.js":
                send(1, "Network.enable")
        finally:
            send(2, "Runtime.runIfWaitingForDebugger")

    def message(self, event):
        item = json.loads(event["message"])
        if "error" in item:
            self.errors.append(item["error"]["message"])
        if item.get("method", "").startswith("Network."):
            self.event("service_worker", item["method"].split(".")[1], item["params"])

    def event(self, target, method, params):
        key = (target, params.get("requestId"))
        if method == "requestWillBeSent" and params["request"]["url"] == self.origin + "/index.wasm":
            self.rows[key] = dict(target=target, requestId=key[1], type=params["type"],
                                  initiator=params["initiator"]["type"])
        if key not in self.rows:
            return
        row = self.rows[key]
        if method == "responseReceived":
            reply = params["response"]
            headers = {k.lower(): v for k, v in reply["headers"].items()}
            row.update(status=reply["status"], fromServiceWorker=reply.get("fromServiceWorker"),
                       fromDiskCache=reply.get("fromDiskCache"), encoding=headers.get("content-encoding"),
                       contentLength=headers.get("content-length"))
        elif method == "loadingFinished":
            row["encodedDataLength"] = params["encodedDataLength"]
        elif method == "loadingFailed":
            row["failure"] = params["errorText"]


def observe(browser, ctx, http, limit):
    page = ctx.new_page()
    cdp = ctx.new_cdp_session(page)
    origin = f"http://127.0.0.1:{http.server_port}"
    trace = Trace(cdp, origin)
    target = dict(origin=origin)
    if limit:
        cdp.send("Storage.overrideQuotaForOrigin", dict(target, quotaSize=limit))
    try:
        usage = cdp.send("Storage.getUsageAndQuota", target)
        require(usage["overrideActive"] == bool(limit), "Unexpected quota override")
        if limit:
            require(usage["quota"] == limit, "Unexpected quota")
        page.goto(origin + "/")
        page.wait_for_selector("body[data-ready=true]", timeout=95000)
        label = page.locator("#offline").inner_text()
        rows = list(trace.rows.values())
        bodies = [n for path, n, _ in http.deliveries if path == "/index.wasm"]
        print(json.dumps(dict(chrome=browser.version, limit=limit, marker=label,
                              worker=trace.worker_events, serverBodyLengths=bodies,
                              observations=rows, errors=trace.errors), indent=2))
        require(not trace.errors, "CDP error")
        require(label == ("Online only" if limit else "Offline ready"), "Unexpected cache status")
        require(("redundant" if limit else "activated") in trace.worker_events, "Worker status")
        require(len(bodies) == (2 if limit else 1), "Unexpected server request count")
        live = [r for r in rows if r.get("fromServiceWorker") is False and not r.get("fromDiskCache")]
        require(len(live) == len(bodies), "Missing network response")
        require({r["target"] for r in live} == ({"page", "service_worker"} if limit
                else {"service_worker"}), "Unexpected source")
        for r in live:
            require(r["status"] == 200 and r["encoding"] == "gzip", "Unexpected response")
            require(int(r["contentLength"]) in bodies and "encodedDataLength" in r, "Incomplete trace")
    finally:
        if limit:
            cdp.send("Storage.overrideQuotaForOrigin", target)
            require(not cdp.send("Storage.getUsageAndQuota", target)["overrideActive"], "Quota reset")
            print("Origin quota reset")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site", type=Path)
    parser.add_argument("--limit", type=int, choices=(0, 2097152), default=0)
    args = parser.parse_args()
    http = server(args.site)
    thread = threading.Thread(target=http.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as pw, pw.chromium.launch(
                channel="chrome", args=["--enable-unsafe-swiftshader"]) as browser:
            with browser.new_context(locale="en") as ctx:
                observe(browser, ctx, http, args.limit)
    finally:
        http.shutdown()
        http.server_close()
        thread.join()


if __name__ == "__main__":
    main()
