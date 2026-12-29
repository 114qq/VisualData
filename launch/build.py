"""Render the two sets of editorial HTML into a new, self-contained static folder."""
import argparse
import hashlib
from html import escape
import json
import re
from pathlib import Path
import shutil
from string import Template

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/114qq/VisualData"
PAGES = ("index", "start", "guide", "faq", "privacy", "downloads", "feedback")
LABELS = {
    "zh-CN": ("首页", "快速上手", "使用指南", "常见问题", "隐私", "下载", "反馈"),
    "en": ("Home", "Quick start", "Guides", "FAQ", "Privacy", "Downloads", "Feedback"),
}


def validate_manifest(metadata):
    if metadata == {"windows": {}, "web": {}}:
        return
    if set(metadata) != {"windows", "web"} or not all(metadata.values()):
        raise ValueError("Both platforms are required")
    windows, web = metadata["windows"], metadata["web"]
    if windows["run"] != web["run"] or windows["source"] != web["source"] or windows["id"] == web["id"]:
        raise ValueError("The two packages must have distinct IDs in one run on the same source")
    for platform, prefix in (("windows", "VisualData-P0-Windows-"), ("web", "VisualData-Web-")):
        entry = metadata[platform]
        if not all(type(entry[k]) is int and entry[k] > 0 for k in ("id", "run", "bytes")):
            raise ValueError("Invalid download ID or size")
        if (not re.fullmatch("[0-9a-f]{40}", entry["source"])
                or not re.fullmatch("[0-9a-f]{64}", entry["sha256"])
                or entry["name"] != prefix + entry["source"]):
            raise ValueError("Unexpected package or digest")
        for key in ("created", "expires"):
            if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", entry[key]):
                raise ValueError("Expected a UTC artifact timestamp")
        if entry["created"] >= entry["expires"]:
            raise ValueError("Invalid expiration")


def package(platform, build, zh):
    if not build:
        return "<p>预览包清单待生成。</p>" if zh else "<p>Preview manifest pending.</p>"
    run = f"{REPO}/actions/runs/{build['run']}"
    name = {"windows": "Windows x64", "web": "Web / PWA"}[platform]
    button = f"下载 {name} 预览包" if zh else f"Download {name} preview"
    expires = build["expires"]
    return f"""
    <section class="package" id="{platform}">
      <h2>{name} <small>Preview</small></h2>
      <p>{'外层 ZIP' if zh else 'Outer ZIP'} · {build['bytes']:,} {'字节' if zh else 'bytes'}</p>
      <p><a class="btn primary" href="{run}" data-artifact="{build['id']}" data-expires="{expires}"
            data-label="{button}">{'在 GitHub 查看构建' if zh else 'View build on GitHub'} ↗</a></p>
      <p>{'预计到期' if zh else 'Scheduled expiry'} · <time datetime="{expires}">{expires[:10]} {expires[11:19]} UTC</time></p>
      <dl>
        <dt>{'源码提交' if zh else 'Source commit'}</dt>
        <dd><a href="{REPO}/commit/{build['source']}"><code>{build['source']}</code></a></dd>
        <dt>SHA-256 · ZIP</dt><dd><code>{build['sha256']}</code></dd>
        <dt>GitHub Actions</dt><dd><a href="{run}">Run {build['run']}</a> · Artifact {build['id']}</dd>
      </dl>
    </section>"""


def build(target, manifest=ROOT / "builds.json"):
    metadata = json.loads(manifest.read_text(encoding="utf8"))
    validate_manifest(metadata)
    sample = (ROOT / "assets/hello.txt").read_bytes()
    if sample != b"Hello, VDCode!":
        raise ValueError("The original sample must match the recorded round trip")
    shell = Template((ROOT / "layout.html").read_text(encoding="utf8"))
    target.mkdir(parents=True, exist_ok=False)
    shutil.copytree(ROOT / "assets", target / "assets")
    shutil.copyfile(manifest, target / "builds.json")
    for lang, labels in LABELS.items():
        zh = lang == "zh-CN"
        prefix = "" if zh else "../"
        folder = target if zh else target / "en"
        folder.mkdir(exist_ok=True)
        for page, title in zip(PAGES, labels, strict=True):
            def link(key):
                attrs = ' aria-current="page"' if page == key else ""
                return f'<a href="{key}.html"{attrs}>{labels[PAGES.index(key)]}</a>'

            source = ROOT / "content" / lang / (page + ".html")
            values = dict(
                build_date=metadata["web"].get("created", "Preview")[:10],
                windows_zip="VisualData-0.1-" + metadata["windows"].get("source", "…")[:12] + "-windows-x64.zip",
                assets=prefix + "assets", lang=lang, repo=REPO,
                checksum=hashlib.sha256(sample).hexdigest(),
                windows=package("windows", metadata["windows"], zh),
                web=package("web", metadata["web"], zh),
            )
            article = Template(source.read_text(encoding="utf8")).substitute(values)
            html = shell.substitute(
                values, title=escape(title), page=page, body=article.strip(),
                nav="".join(link(k) for k in ("start", "guide", "faq", "privacy", "downloads")),
                feedback=link("feedback"), home=labels[0],
                switch_lang="en" if zh else "zh-CN", switch_name="English" if zh else "简体中文",
                switch_url=("en/" if zh else "../") + page + ".html",
                skip="跳到正文" if zh else "Skip to content",
                menu="主导航" if zh else "Main",
                notice="试用版 · 请保留原文件" if zh else "Preview · Keep the original file",
                script=(f'<script src="{prefix}assets/downloads.js" defer></script>'
                        if page == "downloads" else ""),
            )
            # WebKit on Windows skips implicit links when tabbing. Keep DOM order.
            html = html.replace("<a ", '<a tabindex="0" ').replace(
                "<summary>", '<summary tabindex="0">')
            (folder / (page + ".html")).write_text(html, encoding="utf8", newline="\n")
    print(f"Rendered {len(PAGES) * len(LABELS)} pages")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="A new directory outside launch/")
    parser.add_argument("--manifest", type=Path, default=ROOT / "builds.json")
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(ROOT):
        parser.error("Choose a new directory outside launch/")
    build(args.output, args.manifest)
