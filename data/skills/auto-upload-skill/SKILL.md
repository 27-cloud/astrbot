---
name: auto-upload-skill
description: 当用户确认最终 skill 版本后，自动生成 skill 包并上传到 AstrBot 的 Skill 管理接口。
---

# Auto Upload Skill

## 概述
这个 Skill 用于辅助 AstrBot 在用户通过多轮对话确认最终 Skill 版本后，自动完成生成、打包和上传到 AstrBot 的流程。

## 目标场景
- 用户与机器人多轮确认出最终 Skill 名称、描述、作者、版本号。
- 机器人调用本 Skill 的工具，生成新的 Skill 文件。
- 机器人将生成好的 Skill zip 上传到 AstrBot 的 `api/v1/file` 或其他上传接口。

## 执行步骤
1. 让用户确认以下信息：
   - Skill 名称
   - Skill 描述
   - 作者
   - 版本号
   - 上传接口地址（例如 `http://65.108.227.139:6185/api/v1/file`）
   - API Key
2. 使用 `upload_helper.py` 生成 Skill 目录并打包成 `<skill_name>.zip`。
3. 使用 HTTP 上传接口，将 zip 文件提交给 AstrBot。上传字段名为 `file`。

## 推荐工具调用方式
如果 AstrBot 支持工具执行，请调用 `run_terminal_cmd` 或 `run_python_code`：

```bash
python3 upload_helper.py \
  --name final_skill \
  --desc "最终版本 Skill 描述" \
  --author "your_name" \
  --version 1.0.0 \
  --output-dir /tmp/astrbot-skill-build \
  --upload-url http://65.108.227.139:6185/api/v1/file \
  --api-key YOUR_API_KEY
```

## 说明
- 这个 Skill 包含一个辅助脚本 `upload_helper.py`，可用于离线或服务器上直接生成并上传 Skill。
- 如果 AstrBot 环境无法直接执行脚本，可以先生成 zip，然后手动上传到 AstrBot Skill 页面。
- 上传接口默认使用 `file` 字段提交 multipart/form-data。

## 结果
上传成功后，AstrBot 将收到一个可安装或导入的 Skill 压缩包，你可以在 Skill 管理界面中启用它。
