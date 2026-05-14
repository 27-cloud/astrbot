# Auto Upload Skill

这个 Skill 包含：

- `SKILL.md`：AstrBot Skill 描述和执行说明
- `upload_helper.py`：用于生成 final Skill 并自动上传到 AstrBot 的辅助脚本

## 使用方式

1. 用户与机器人多轮确认最终版本参数。
2. 调用 `upload_helper.py` 生成 Skill zip。
3. 若提供 `--upload-url`，脚本会自动上传到 AstrBot。
4. 若不提供上传地址，则手动将生成的 zip 上传到 AstrBot Skill 页面。

## 例子

```bash
python3 upload_helper.py \
  --name final_skill \
  --desc "这是最终确认的 Skill" \
  --author your_name \
  --version 1.0.0 \
  --output-dir /tmp/astrbot-final-skill \
  --upload-url http://65.108.227.139:6185/api/v1/file \
  --api-key YOUR_API_KEY
```
