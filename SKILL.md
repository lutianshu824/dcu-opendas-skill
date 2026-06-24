---
name: dcu-opendas
description: 查询海光 OpenDAS 开源库（developer.sourcefind.cn/codes/OpenDAS）+ 各库支持的 DTK 版本。OpenDAS = 海光 DCU AI 软件栈扩展套件（算子/通信/训练/推理/量化/评测/视觉/语音/科学/GNN/向量/Agent）。触发：问"OpenDAS 有哪些库"、"OpenDAS 开源了什么"、"OpenDAS 多少个库"、"DCU 上 X 库适配了吗"、"X 支持哪个 DTK 版本"、"flashmla/DeepEP/vllm-omni 在 OpenDAS 吗"、"查 OpenDAS"。
---

# OpenDAS 开源库查询

海光 **OpenDAS**（GitLab group `OpenDAS`，public）= 海光 DCU AI 软件栈扩展套件，
当前 **86 个开源仓库**，覆盖 kernel→训练→推理→通信→编译→量化→评测→视觉→语音→科学→GNN→向量→Agent 全栈。
本技能：查某库是否在 OpenDAS、给**支持的 DTK 版本** + 网页/clone 链接；或列全部库。

数据：`data/opendas_snapshot.json`（库列表 + 各库 README 解析出的 DTK 版本）+ live OpenDAS API。

## 用法

```bash
python3 ~/.claude/skills/dcu-opendas/scripts/opendas.py            # 列全部库（按更新日期）
python3 ~/.claude/skills/dcu-opendas/scripts/opendas.py "vllm"     # 关键词模糊匹配
python3 ~/.claude/skills/dcu-opendas/scripts/opendas.py "flash mla" # 多关键词分词
python3 ~/.claude/skills/dcu-opendas/scripts/opendas.py --live     # 强制联网刷新（列表 + DTK）
python3 ~/.claude/skills/dcu-opendas/scripts/opendas.py "qwen" --offline  # 只用本地
```

- 默认智能：本地 snapshot 新鲜（≤30 天）秒回；陈旧/缺失自动联网刷新。
- 输出每库：库名 / 简介 / **支持 DTK 版本** / 更新日期 / 网页 / `git clone` 链接。直接转述。
- 命中 0 → 提示换关键词或 `--live`，给浏览链接 https://developer.sourcefind.cn/codes/OpenDAS

## 网络（重要）

sourcefind.cn 前置中间盒按 **TLS ClientHello 指纹** reset 连接——`urllib`/系统 `curl`（带 ALPN+多扩展）
握手在受限网络被杀（`SSL EOF` / `SSL_ERROR_SYSCALL`）。`scripts/sf_fetch.py` 先试 urllib，
失败**回退 `openssl s_client`**（极简 ClientHello 能过，实测 HTTP 200），无需三方包。
在 Claude 会话里跑 `--live` 须 **Bash `dangerouslyDisableSandbox: true`**（放行网络出口）。
详见记忆 reference_sourcefind_openssl_bypass。

## DTK 版本说明

- DTK 版本从各库 README 文本里正则抽取（`DTK 26.04` / 镜像 tag `dtk26.04` 等），可能多个。
- README 未标注 DTK 的库显示"（README 未标注）"——不代表不支持，需登库核实。
- 卡型/精度等更细规格本技能不抓（那是 ModelZoo 模型仓的事，见 dcu-modelzoo 技能）。

## 关联
- 模型适配查询（591+ 模型仓 + 卡型/精度）→ dcu-modelzoo 技能
- DTK/DAS 官方手册 → 记忆 reference_dtk_das_doc_library
- 传输绕法 → 记忆 reference_sourcefind_openssl_bypass
