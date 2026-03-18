# 业务工程测试工作流规范

## 项目基本信息

| 配置项 | 值 |
|------|---|
| 后端服务地址 | http://127.0.0.1:5000（Flask，注意用 127.0.0.1 而非 localhost） |
| 前端地址 | http://localhost:5173（Vite dev server） |
| API 测试平台地址 | http://127.0.0.1:5000 |
| 后端源码目录 | `../backend/` |
| 前端源码目录 | `../frontend/src/` |

## 工作流入口

| 命令 | 作用 |
|------|------|
| `/qa-workflow` | 后端 API 自动化测试工作流 |
| `/qa-workflow-frontend` | 前端 UI 自动化测试工作流 |

将需求文档放入对应目录后运行：
- 后端需求 → `backend/requirements/`，然后运行 `/qa-workflow`
- 前端需求 → `frontend/requirements/`，然后运行 `/qa-workflow-frontend`

## 目录结构

```
qa-workflow/
  backend/
    requirements/     ← 后端需求文档（PDF/MD）
    test-reports/     ← 后端测试产物
  frontend/
    requirements/     ← 前端需求文档（PDF/MD）
    test-reports/     ← 前端测试产物
  scripts/
    prepare_cache.py  ← 缓存数据构造工具（后端）
  .claude/
    commands/
      qa-workflow.md
      qa-workflow-frontend.md
```

## 各阶段职责（后端 /qa-workflow）

### 阶段一：需求评审
- 读取 `backend/requirements/` 最新文档
- 输出：接口列表、业务规则、���收标准、疑问点
- 产物：`backend/test-reports/requirement-review.md`

### 阶段二：代码评审
- 定位 `../backend/routes/`、`../backend/services/` 对应文件
- 检查：逻辑正确性、缓存使用、异常处理、与需求偏差
- 产物：`backend/test-reports/code-review.md`

### 阶段三：用例设计与导入
- 设计用例并导入 API 测试平台（http://127.0.0.1:5000）
- 产物：`backend/test-reports/test-cases.md`

### 阶段四：造数
- 缓存：`python scripts/prepare_cache.py --key <key> --value <json> --ttl 3600`
- 数据库：通过业务接口或 SQL 脚本

### 阶段五：执行测试
- 通过 API 测试平台发起 test run（base_url 用 127.0.0.1）
- 失败诊断 → 修复数据 → 重跑
- 产物：`backend/test-reports/test-result.md`

## 各阶段职责（前端 /qa-workflow-frontend）

### 阶段一：需求评审
- 读取 `frontend/requirements/` 最新文档
- 产物：`frontend/test-reports/requirement-review.md`

### 阶段二：代码评审
- 审查 `../frontend/src/views/`、`../frontend/src/components/`、`../frontend/src/api/`
- 检查：路由、API 调用、数据绑定、错误处理、加载状态
- 产物：`frontend/test-reports/code-review.md`

### 阶段三：用例设计
- 设计页面级交互用例（导航、表单、列表、弹窗等）
- 产物：`frontend/test-reports/test-cases.md`

### 阶段四：造数（前端）
- 确保后端服务运行，必要时提前写入测试数据
- 确保前端 dev server 在 localhost:5173 运行

### 阶段五：执行测试
- 使用 browser-automation skill 驱动浏览器执行用例
- 截图记录，失败时对比前端源码定位原因
- 产物：`frontend/test-reports/test-result.md`

## 缓存数据构造规范

```bash
python scripts/prepare_cache.py --key <cache_key> --value <json_value> --ttl 3600
```

## 注意事项

- 后端 base_url 必须用 `http://127.0.0.1:5000`，不能用 `localhost`（Windows IPv6 解析问题）
- 前端 dev server 需先手动启动：`cd ../frontend && npm run dev`
- browser-automation 使用 headless Puppeteer，不干扰用户鼠标键盘
