"""
Hook: PostToolUse on Write/Edit
检测写入路径是否在 backend/requirements/ 或 frontend/requirements/ 目录，
若是则提示用户启动对应的 QA 工作流。
"""
import sys
import json

try:
    data = json.load(sys.stdin)
    fp = (
        data.get("tool_input", {}).get("file_path")
        or data.get("tool_response", {}).get("filePath")
        or ""
    )
    fp_normalized = fp.replace("\\", "/")

    if "backend/requirements/" in fp_normalized:
        print(json.dumps(
            {"systemMessage": "后端需求文档已就绪，运行 /qa-workflow 启动后端测试工作流"},
            ensure_ascii=False
        ))
    elif "frontend/requirements/" in fp_normalized:
        print(json.dumps(
            {"systemMessage": "前端需求文档已就绪，运行 /qa-workflow-frontend 启动前端测试工作流"},
            ensure_ascii=False
        ))
except Exception:
    pass
