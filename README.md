# dcu-opendas — 海光 OpenDAS 开源库查询 Claude Code 技能

查海光 **OpenDAS**（GitLab group `OpenDAS`，public）开源了哪些库、各库**支持的 DTK 版本**，给网页 / `git clone` 链接。

OpenDAS = 海光 DCU AI 软件栈扩展套件，当前 **86 个开源仓库**，覆盖 kernel→训练→推理→通信→编译→量化→评测→视觉→语音→科学→GNN→向量→Agent 全栈（tilelang / flash-attention / flashmla / DeepEP / ktransformers / vllm-omni / TransformerEngine / LLaMA-Factory …）。

适用：[Claude Code](https://claude.com/claude-code) 技能。也可纯命令行用脚本。

## 用法

```bash
python3 scripts/opendas.py             # 列全部库（按更新日期）
python3 scripts/opendas.py "vllm"      # 关键词模糊匹配
python3 scripts/opendas.py "flash mla" # 多关键词分词
python3 scripts/opendas.py --live      # 强制联网刷新（重抓列表 + 各库 DTK）
python3 scripts/opendas.py "qwen" --offline  # 只用本地不联网
```

输出每库：库名 / 简介 / **支持 DTK 版本** / 更新日期 / 网页 / clone 链接。

依赖：Python 3.8+（仅标准库）。联网回退另需系统 `openssl` CLI。

## 数据

- `data/opendas_snapshot.json` — 库列表 + 各库 README 解析出的 DTK 版本。
- 本地新鲜（≤30 天）秒回；陈旧/缺失自动联网刷新；`--live` 强制刷新。

## 网络

抓取走 `scripts/sf_fetch.py`：**先试 `urllib`，失败回退 `openssl s_client`**。

原因：sourcefind.cn 前置中间盒按 TLS **ClientHello 指纹** reset 连接——`urllib`/`curl`（带 ALPN+多扩展）握手在部分受限网络被杀（`SSL EOF` / `SSL_ERROR_SYSCALL`），而 `openssl s_client` 的极简 ClientHello 能通（实测 HTTP 200）。

## DTK 版本

从各库 README 文本正则抽取（`DTK 26.04` / 镜像 tag `dtk26.04`），可能多个。README 未标注的显示"（README 未标注）"，不代表不支持。卡型/精度等模型级规格见姊妹技能 **dcu-modelzoo**。

## 数据来源

海光开发者社区 OpenDAS：https://developer.sourcefind.cn/codes/OpenDAS
（公开 GitLab，API `developer.sourcefind.cn/codes/api/v4/groups/OpenDAS/projects`）

## License

MIT
