# WAL 段实验室 · walseg

## 所属领域

- **领域**：系统与存储
- **子方向**：畸形字节流对抗编解码
- **场景**：数据库 WAL 段文件（512 字节定长页、TLV 变长记录、页脚 CRC）

## 一键起栈

```bash
docker compose up -d --build
```

浏览器访问 `http://127.0.0.1:15425/`。

环境变量：`WALSEG_DB` 默认 `data/walseg.sqlite`（容器内为 `/data/walseg.sqlite`）。

## 开发自检

```bash
set PYTHONPATH=backend
set WALSEG_DB=data/walseg.sqlite
set WALSEG_FIXTURES=fixtures
uvicorn walseg.app:app --port 15411
pytest -q
python scripts/count_loc.py
```

## 登录

- 账号：`walseg01`
- 密码：`walseg01`

## 主链路

段卷列表 → 字节投喂 → TLV 解码预览 → 回放日志册。页级畸形由编解码层拒收或隔离，正式段与隔离廊分册记账。

## walseg-15 · 隔离与正式混列禁亮齐套绿（甲路径）

拍板口径（全程不换口）：

- 页头 `flags` 归属标志位（`FLAG_VOL_QUARANTINE=0x08`）与页型卷属冲突，判 `MIX_OWNER_CONFLICT`；
  一致的隔离页混入正式卷流，判 `MIX_CROSS_VOLUME`。两类页当场硬拒，**不留草稿**。
- 硬拒流不写 `segment_files`（无 formal/mixed/draft 任何行）、`used_pages` 零增，坏页原始字节仅入 `quarantine_rows`。
- 齐套绿唯一真源：`walseg.wal.ownership.completeness_green`，经看板下发；隔离台账、正式段列表、分列齐套灯三处同源，任一挂账即灭灯。
- 复现样本 `fixtures/pages/ws_mix_15.bin`（4 页：1 正式好页 + 2 标志错译 + 1 串卷隔离），由 `scripts/build_ws_mix_15.py` 生成。
- 第二目标：线程内 SQLite 连接复用 + `busy_timeout`，高频混列刷新下压测进程不崩，单端点 p95 在 100ms 值班预算内。
- 前端组件冒烟：`NODE_PATH=<jsdom 目录> node scripts/frontend_check/smoke_components.js`。
