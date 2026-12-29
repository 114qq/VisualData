"""Render the two sets of editorial HTML into a new, self-contained static folder."""
import argparse
import hashlib
from html import escape
import json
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


def package(platform, build, zh):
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


def build(target):
    metadata = json.loads((ROOT / "builds.json").read_text(encoding="utf8"))
    sample = (ROOT / "assets/hello.txt").read_bytes()
    if sample != b"Hello, VDCode!":
        raise ValueError("The original sample must match the recorded round trip")
    shell = Template((ROOT / "layout.html").read_text(encoding="utf8"))
    target.mkdir(parents=True, exist_ok=False)
    shutil.copytree(ROOT / "assets", target / "assets")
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
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(ROOT):
        parser.error("Choose a new directory outside launch/")
    build(args.output)
