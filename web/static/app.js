"use strict";
const $ = id => document.getElementById(id);
const translations = {
  "en": {
    "name": "English",
    "strings": {
      "language": "Language",
      "warning": "Unencrypted. Do not include secrets. Up to 3,313 bytes per image.",
      "create": "Create",
      "read": "Read",
      "title": "Create a VD code",
      "reader": "Read a VD code",
      "lead": "Turn text or a small file into a PNG. Share it as an original file attachment.",
      "readLead": "Use the original PNG. Cropping, screenshots or compression can prevent recovery.",
      "source": "Your content",
      "restore": "Recovered data",
      "choose": "Import file",
      "open": "Open PNG",
      "png": "Choose the original VD code image",
      "preview": "Card preview",
      "placeholder": "Type or paste text here…",
      "blank": "Your verified PNG will appear here",
      "readBlank": "Open a PNG to inspect it here",
      "generate": "Generate card",
      "download": "Download PNG",
      "bytes": "Download recovered file",
      "verified": "Verified",
      "new": "New text",
      "unit": "bytes",
      "exact": "Original file bytes are preserved.",
      "hint": "For exact file bytes, use Import file.",
      "privacy": "Processed on this device. No uploads. Cards are unencrypted.",
      "loading": "Starting…",
      "offline": "Offline cache present",
      "cacheInfo": "Only cache entries are checked. File contents are not verified. The first visit requires a connection.",
      "online": "Online only",
      "unavailable": "Could not start Godot. Check WebGL 2 and reload.",
      "large": "Maximum 3313 bytes. Choose a smaller file or shorten your text.",
      "imageLarge": "The image exceeds 16 MB. Choose an original PNG.",
      "invalid": "Could not verify this PNG. Try the original file.",
      "error": "Could not read this file. Please try again.",
      "working": "Verifying locally…",
      "empty": "Empty file",
      "binary": "Binary file",
      "recovered": "Keep the original file extension when saving.",
      "grid": "Grid",
      "fit": "Fit",
      "zoomIn": "Zoom in",
      "zoomOut": "Zoom out",
      "cancel": "Selection cancelled.",
      "failed": "Generation failed. Please try again."
    }
  },
  "zh_CN": {
    "name": "简体中文",
    "strings": {
      "language": "界面语言",
      "warning": "明文未加密，请勿输入秘密信息。每张最多 3,313 字节。",
      "create": "生成",
      "read": "读取",
      "title": "生成 VD 码",
      "reader": "读取 VD 码",
      "lead": "把文字或小文件存入 PNG，再以原图附件分享。",
      "readLead": "请选择原始 PNG。裁剪、截图或压缩可能导致读取失败。",
      "source": "输入内容",
      "restore": "恢复内容",
      "choose": "导入文件",
      "open": "打开 PNG",
      "png": "选择 VD 码原图",
      "preview": "卡片预览",
      "placeholder": "在这里输入或粘贴文字…",
      "blank": "验证通过后，在这里预览 PNG",
      "readBlank": "打开 PNG 后可在这里检查图像",
      "generate": "生成卡片",
      "download": "下载 PNG",
      "bytes": "下载原始字节",
      "verified": "已验证",
      "new": "新建文本",
      "unit": "字节",
      "exact": "按原始字节导入，保留文件内容。",
      "hint": "如需保留原始字节，请用“导入文件”。",
      "privacy": "仅在本机处理，不上传文件。卡片内容未加密。",
      "loading": "正在启动…",
      "offline": "离线缓存条目齐全",
      "cacheInfo": "仅检查缓存条目是否存在，不验证文件内容的完整性。首次访问需要联网。",
      "online": "离线缓存不可用",
      "unavailable": "启动失败。请确认已启用 WebGL 2 后刷新。",
      "large": "最多 3313 字节，请换小文件或缩短文字。",
      "imageLarge": "图像超过 16 MB，请选择原始 PNG。",
      "invalid": "PNG 未通过验证，请尝试原始文件。",
      "error": "无法读取文件，请重新选择。",
      "working": "正在本机验证…",
      "empty": "空文件",
      "binary": "二进制文件",
      "recovered": "保存时请使用原文件的扩展名。",
      "grid": "网格",
      "fit": "适应",
      "zoomIn": "放大",
      "zoomOut": "缩小",
      "cancel": "已取消选择。",
      "failed": "生成失败，请重试。"
    }
  },
  "ja": {
    "name": "日本語",
    "strings": {
      "language": "表示言語",
      "warning": "暗号化されません。機密情報は入力しないでください。1 枚あたり最大 3,313 バイトです。",
      "create": "生成",
      "read": "読み取り",
      "title": "VD コードを作成",
      "reader": "VD コードを読み取る",
      "lead": "テキストや小さなファイルを PNG に変換します。元の PNG をファイルとして送ってください。",
      "readLead": "元の PNG を使用してください。切り抜き、スクリーンショット、圧縮により復元できなくなる場合があります。",
      "source": "入力内容",
      "restore": "復元データ",
      "choose": "ファイルを選択",
      "open": "PNG を開く",
      "png": "元の VD コード画像を選択",
      "preview": "プレビュー",
      "placeholder": "テキストを入力または貼り付け…",
      "blank": "検証後に PNG を表示します",
      "readBlank": "PNG を開くとここで確認できます",
      "generate": "カードを生成",
      "download": "PNG をダウンロード",
      "bytes": "元のファイルをダウンロード",
      "verified": "検証済み",
      "new": "新規テキスト",
      "unit": "バイト",
      "exact": "元のバイトをそのまま保持します。",
      "hint": "ファイルのバイトを保つには「ファイルを選択」を使ってください。",
      "privacy": "端末内で処理します。アップロードなし。カードは暗号化されません。",
      "loading": "起動中…",
      "offline": "オフライン用キャッシュあり",
      "cacheInfo": "キャッシュ項目の有無のみを確認します。ファイルの内容の完全性は検証しません。初回は接続が必要です。",
      "online": "オンラインのみ",
      "unavailable": "起動できません。WebGL 2 を確認して再読み込みしてください。",
      "large": "上限は 3313 バイトです。内容を短くしてください。",
      "imageLarge": "画像が 16 MB を超えています。元の PNG を選んでください。",
      "invalid": "検証できません。元の PNG を使用してください。",
      "error": "ファイルを読み取れません。再度お試しください。",
      "working": "端末で検証中…",
      "empty": "空のファイル",
      "binary": "バイナリファイル",
      "recovered": "保存時に元の拡張子を使用してください。",
      "grid": "グリッド",
      "fit": "全体",
      "zoomIn": "拡大",
      "zoomOut": "縮小",
      "cancel": "選択をキャンセルしました。",
      "failed": "生成できません。再度お試しください。"
    }
  }
};
const languages = Object.keys(translations);
const browser = navigator.language.split("-")[0];
let lang = languages.find(k => k.split("_")[0] === browser) || languages[0];
try {
  const saved = localStorage.getItem("visualdata-language");
  if (languages.includes(saved)) lang = saved;
} catch { /* Private browsing may disable storage. */ }
const t = k => translations[lang].strings[k] || translations.en.strings[k];
const encoder = new TextEncoder();
let call, limit = 3313, revision = 0, source = "text", mode = "create";
let busy = false, fileLength = 0, message = "", state = "loading", verified = false;
let decoded = "", recoveredSize = 0;

function refresh() {
  const reading = mode === "read";
  const text = source === "text";
  const n = text ? encoder.encode($("text").value).length : fileLength;
  const over = n > limit;
  $("create").setAttribute("aria-pressed", String(!reading));
  $("read").setAttribute("aria-pressed", String(reading));
  $("source").hidden = $("submit").hidden = $("png").hidden = reading;
  $("restore").hidden = $("bytes").hidden = !reading;
  $("text").hidden = !text;
  $("selected").hidden = text;
  $("title").textContent = t(reading ? "reader" : "title");
  $("input-title").textContent = t(reading ? "restore" : "source");
  $("choose").textContent = t(reading ? "open" : "choose");
  $("lead").textContent = t(reading ? "readLead" : "lead");
  $("blank").textContent = t(!call ? (message || "loading") : busy ? "working" : reading ? "readBlank" : "blank");
  $("usage").style.width = Math.min(n / limit * 100, 100) + "%";
  $("usage").classList.toggle("full", over);
  $("amount").textContent = n + " / " + limit + " " + t("unit");
  const status = !call && state === "offline" ? "loading" : state;
  $("offline").textContent = t(status);
  $("offline").title = status === "offline" || status === "online" ? t("cacheInfo") : t(status);
  $("offline").classList.toggle("ready", status === "offline");
  $("submit").disabled = !call || over || busy || source === "failed";
  $("pick").disabled = $("open").disabled = !call || busy;
  $("png").disabled = reading || !verified;
  $("bytes").disabled = !reading || !verified;
  $("inspect").hidden = $("hash").hidden = $("verified").hidden = !verified;
  $("empty").hidden = verified;
  $("grid").hidden = !reading;
  $("open").hidden = verified;
  $("contents").hidden = !(reading && verified);
  $("contents").textContent = reading && verified ? decoded || t(recoveredSize ? "binary" : "empty") : "";
  const note = message || (!reading ? (over ? "large" : text ? "hint" : "exact") : "");
  $("notice").textContent = (verified && reading ? recoveredSize + " " + t("unit") + " · " : "") + (note ? t(note) : "");
  $("notice").classList.toggle("error", ["large","imageLarge","failed","invalid","error","unavailable"].includes(note));
}

function translate() {
  document.documentElement.lang = lang.replace("_", "-");
  for (const el of document.querySelectorAll("[data-i]")) el.textContent = t(el.dataset.i);
  $("language").setAttribute("aria-label", t("language"));
  $("text").placeholder = t("placeholder");
  $("canvas").setAttribute("aria-label", t("preview"));
  $("in").setAttribute("aria-label", t("zoomIn"));
  $("out").setAttribute("aria-label", t("zoomOut"));
  refresh();
}

function reset() {
  revision++;
  verified = false;
  busy = false;
  decoded = message = $("digest").textContent = $("dimensions").textContent = "";
  $("grid").setAttribute("aria-pressed", "false");
  if (call) call("clear");
}

function choose() {
  reset();
  const purpose = mode === "read" ? "read" : "file";
  if (purpose === "file") {
    source = "failed";
    fileLength = 0;
    $("filename").textContent = "";
  }
  refresh();
  call(purpose);
}

function finish(digest, dimensions) {
  busy = false;
  verified = true;
  $("digest").textContent = digest;
  $("dimensions").textContent = dimensions;
  refresh();
  if (matchMedia("(max-width: 820px)").matches && mode === "create") {
    document.querySelector(".output").scrollIntoView({block: "start"});
  }
}

window.VisualData = {
  ready(handler, capacity) {
    call = handler;
    limit = capacity;
    document.body.dataset.ready = "true";
    refresh();
  },
  pick(purpose, max, ticket, reply) {
    const input = document.createElement("input");
    input.type = "file";
    if (purpose === "read") input.accept = ".png,image/png";
    input.hidden = true;
    document.body.appendChild(input);
    const seq = revision;
    let done = false;
    const send = (status, name = "", buffer = null) => {
      if (done) return;
      done = true;
      input.remove();
      if (seq === revision) reply(ticket, purpose, status, name, buffer);
    };
    input.oncancel = () => send("cancel");
    input.onchange = async () => {
      const file = input.files[0];
      if (!file) return send("cancel");
      if (seq !== revision) return send("cancel");
      if (file.size > max) return send(purpose === "file" ? "large" : "imageLarge");
      if (!file.size && purpose === "read") return send("invalid");
      busy = true;
      message = "working";
      refresh();
      try {
        const buffer = await file.arrayBuffer();
        if (buffer.byteLength !== file.size) return send("error");
        await new Promise(resolve => setTimeout(resolve, 24));
        send("selected", file.name, buffer);
      } catch { send("error"); }
    };
    input.click();
  },
  imported(name, n) {
    fileLength = n;
    source = "file";
    busy = false;
    message = "";
    $("filename").textContent = name;
    refresh();
  },
  generated(n, hash, w, h) {
    message = "";
    finish(hash, w + " × " + h + " px");
  },
  recovered(n, hash, text, grid, rotation) {
    message = "recovered";
    decoded = text;
    recoveredSize = n;
    finish(hash, grid + " × " + grid + " · " + rotation + "°");
  },
  failed(purpose, reason) {
    busy = false;
    if (purpose === "file" && reason === "cancel") source = "text";
    message = reason === "invalid" && purpose === "file" ? "failed" : reason;
    refresh();
  },
  emptyDownload(name) {
    const a = document.createElement("a");
    const url = URL.createObjectURL(new Blob([], {type: "application/octet-stream"}));
    a.href = url;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 15000);
  }
};

for (const key of languages) $("language").add(new Option(translations[key].name, key));
$("language").value = lang;
$("language").onchange = event => {
  lang = event.target.value;
  try { localStorage.setItem("visualdata-language", lang); } catch {}
  translate();
};
for (const tab of ["read","create"]) $(tab).onclick = () => {
  if (tab === mode) return;
  reset();
  mode = tab;
  source = "text";
  $("filename").textContent = "";
  refresh();
};
$("pick").onclick = $("open").onclick = choose;
$("new").onclick = () => {
  reset();
  source = "text";
  $("text").value = "";
  refresh();
  $("text").focus();
};
$("text").oninput = () => { reset(); refresh(); };
$("submit").onclick = () => {
  const seq = ++revision;
  busy = true;
  verified = false;
  message = "working";
  refresh();
  setTimeout(() => {
    if (seq !== revision) return;
    if (source === "file") call("generate");
    else call("text", encoder.encode($("text").value).buffer);
  }, 30);
};
for (const id of ["png","bytes","in","out","fit"]) $(id).onclick = () => call(id);
$("grid").onclick = () => {
  const show = $("grid").getAttribute("aria-pressed") !== "true";
  $("grid").setAttribute("aria-pressed", String(show));
  call("grid", show);
};
translate();

// Old controllers and blocked storage must never imply a complete cache.
function offlineReady(worker) {
  if (!worker) return Promise.resolve(false);
  return new Promise(resolve => {
    const {port1, port2} = new MessageChannel();
    const finish = ready => {
      clearTimeout(timeout);
      port1.close();
      resolve(ready);
    };
    const timeout = setTimeout(() => finish(false), 1200);
    port1.onmessage = event => finish(event.data === true && worker === navigator.serviceWorker.controller);
    try { worker.postMessage("vdcode:offline-ready", [port2]); }
    catch { finish(false); }
  });
}

let checkId = 0;
async function checkAvailability() {
  const id = ++checkId;
  let ready = false;
  try { ready = await offlineReady(navigator.serviceWorker.controller); }
  catch { /* Continue without persistent storage. */ }
  if (id !== checkId || state === "unavailable") return;
  state = ready ? "offline" : "online";
  refresh();
}

async function boot() {
  // Install the scoped shell before starting the engine so the WASM is fetched once.
  const config = JSON.parse($("engine-config").textContent);
  const worker = config.serviceWorker;
  config.serviceWorker = "";
  config.persistentPaths = [];
  config.args = ["--audio-driver", "Dummy"];
  try {
    const sw = navigator.serviceWorker;
    const registration = sw.register(worker);
    if (sw.controller) {
      registration.catch(() => {}); // An update can fail when offline.
    } else {
      await registration;
      // An active registration can precede clients.claim(). Starting at
      // sw.ready races the cache and transfers a second copy of the WASM.
      if (!sw.controller) await new Promise((resolve, reject) => {
        const timeout = setTimeout(() => {
          sw.removeEventListener("controllerchange", claimed);
          reject(new Error("Offline cache unavailable"));
        }, 60000);
        function claimed() {
          if (!sw.controller) return;
          clearTimeout(timeout);
          sw.removeEventListener("controllerchange", claimed);
          resolve();
        }
        sw.addEventListener("controllerchange", claimed);
        claimed();
      });
    }
    // The controller can change while the first reply is in flight, even
    // before Godot supplies the callback. checkId discards older replies.
    sw.addEventListener("controllerchange", checkAvailability);
    window.addEventListener("offline", checkAvailability);
    window.addEventListener("online", checkAvailability);
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden) checkAvailability();
    });
    await checkAvailability();
  } catch { state = "online"; }
  refresh();
  try {
    await new Engine(config).startGame({canvas: $("canvas")});
  } catch {
    state = message = "unavailable";
    refresh();
  }
}
boot();
