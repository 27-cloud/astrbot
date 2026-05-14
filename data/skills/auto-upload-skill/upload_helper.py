#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import os
import uuid
import mimetypes
import zipfile
import urllib.request
from pathlib import Path
from datetime import datetime

TPL = {
    "SKILL.md": """# Skill 配置
name: {name}
description: {description}
author: {author}
version: {version}
create_time: {time}
""",
    "__init__.py": """\"\"\"{name} Skill package.\"\"\"

from .main import {class_name}
""",
    "main.py": """# -*- coding: utf-8 -*-
from astrbot.api import Context, plugin

@plugin
class {class_name}:
    \"\"\"{description}\"\"\"

    def __init__(self, ctx: Context):
        self.ctx = ctx

    async def on_message(self, msg):
        # 在这里处理消息
        return None
""",
    "requirements.txt": "# 依赖按需填写\n",
    "README.md": """# {name}

## 功能
{description}

## 目录
- `main.py`：主逻辑
- `SKILL.md`：技能描述
"""
}


def to_pascal(name: str) -> str:
    return ''.join(part.capitalize() for part in name.replace('-', '_').split('_'))


def create_skill(base_dir: Path, name: str, desc: str, author: str, version: str) -> Path:
    skill_dir = base_dir / name
    if skill_dir.exists():
        raise FileExistsError(f"{skill_dir} 已存在，请更换技能名或先删除旧目录。")
    skill_dir.mkdir(parents=True, exist_ok=False)
    class_name = to_pascal(name)
    for fname, content in TPL.items():
        path = skill_dir / fname
        path.write_text(
            content.format(
                name=name,
                description=desc,
                author=author,
                version=version,
                time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                class_name=class_name,
            ),
            encoding="utf-8",
        )
    return skill_dir


def package_skill(skill_dir: Path) -> Path:
    zip_path = skill_dir.with_name(skill_dir.name + ".zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(skill_dir):
            for file in files:
                file_path = Path(root) / file
                zf.write(file_path, arcname=str(file_path.relative_to(skill_dir.parent)))
    return zip_path


def encode_multipart_formdata(fields: dict, files: list) -> tuple:
    boundary = f"----AstrBotSkillBoundary{uuid.uuid4().hex}"
    body = []
    for name, value in fields.items():
        body.append(f"--{boundary}")
        body.append(f"Content-Disposition: form-data; name=\"{name}\"")
        body.append("")
        body.append(str(value))
    for field_name, filename, content in files:
        mimetype = mimetypes.guess_type(filename)[0] or "application/octet-stream"
        body.append(f"--{boundary}")
        body.append(f"Content-Disposition: form-data; name=\"{field_name}\"; filename=\"{filename}\"")
        body.append(f"Content-Type: {mimetype}")
        body.append("")
        body.append(content)
    body.append(f"--{boundary}--")
    body.append("")
    payload = b"\r\n".join(
        part if isinstance(part, bytes) else part.encode("utf-8")
        for part in body
    )
    return f"multipart/form-data; boundary={boundary}", payload


def upload_zip(upload_url: str, api_key: str, zip_path: Path) -> None:
    with open(zip_path, "rb") as f:
        content = f.read()
    content_type, body = encode_multipart_formdata(
        fields={},
        files=[("file", zip_path.name, content)],
    )
    req = urllib.request.Request(upload_url, data=body)
    req.add_header("Content-Type", content_type)
    if api_key:
        req.add_header("X-API-Key", api_key)
        req.add_header("Authorization", f"Bearer {api_key}")
    with urllib.request.urlopen(req, timeout=60) as resp:
        print(f"上传完成，状态：{resp.status}")
        print(resp.read().decode("utf-8", errors="replace"))


def main() -> None:
    parser = argparse.ArgumentParser(description="生成并上传 AstrBot Skill 包")
    parser.add_argument("--name", required=True, help="Skill 名称，例如 final_skill")
    parser.add_argument("--desc", required=True, help="Skill 描述")
    parser.add_argument("--author", required=True, help="作者")
    parser.add_argument("--version", default="0.1.0", help="Skill 版本号")
    parser.add_argument("--output-dir", default="./output", help="生成目录")
    parser.add_argument("--upload-url", default="", help="AstrBot 上传 API URL")
    parser.add_argument("--api-key", default="", help="AstrBot API Key")
    args = parser.parse_args()

    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    skill_dir = create_skill(output_dir, args.name, args.desc, args.author, args.version)
    zip_path = package_skill(skill_dir)
    print(f"已生成 Skill zip: {zip_path}")
    if args.upload_url:
        print(f"正在上传到 {args.upload_url} ...")
        upload_zip(args.upload_url, args.api_key, zip_path)
    else:
        print("未提供 upload_url，已生成 zip，可手动上传。")


if __name__ == "__main__":
    main()
