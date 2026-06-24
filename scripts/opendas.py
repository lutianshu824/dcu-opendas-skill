#!/usr/bin/env python3
"""查询海光 OpenDAS 开源库（developer.sourcefind.cn/codes/OpenDAS）+ 各库支持的 DTK 版本。

OpenDAS = 海光 DCU AI 软件栈扩展套件（算子/通信/训练/推理/量化/评测/视觉/语音/科学/GNN/向量/Agent）。
用法:
  python3 opendas.py                  # 列全部库（数据源：本地 snapshot，陈旧自动联网）
  python3 opendas.py "vllm"           # 关键词模糊匹配
  python3 opendas.py "flash mla"      # 多关键词分词
  python3 opendas.py --live           # 强制联网刷新（重抓库列表 + 各库 README 里 DTK 版本）
  python3 opendas.py "qwen" --offline # 只用本地，不联网

输出：库名 / 简介 / 支持 DTK 版本 / 更新日期 / 网页 / clone 链接。
联网走 sf_fetch（urllib 直连，失败回退 openssl s_client，绕 sourcefind TLS 指纹拦截）。
"""
import json, sys, re, pathlib, datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sf_fetch import get_json, get_text

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
SNAP = DATA / "opendas_snapshot.json"
META = DATA / "snapshot_meta.json"
STALE_DAYS = 30
API = ("https://developer.sourcefind.cn/codes/api/v4/groups/OpenDAS/projects"
       "?per_page=100&include_subgroups=true&order_by=name&sort=asc&page=")
RAW = "https://developer.sourcefind.cn/codes/OpenDAS/{path}/-/raw/{br}/{f}"
BRANCHES = ("main", "master", "develop")
FILES = ("README.md", "readme.md", "README_cn.md", "README_zh.md", "README_en.md",
         "README.zh.md", "docs/install.md", "docs/Installation_dcu.md", "INSTALL.md")
DTK_RE = re.compile(r"DTK\D{0,8}(\d{2}\.\d{2}(?:\.\d+)?)", re.I)


def norm(s):
    return re.sub(r"[^a-z0-9一-鿿]", "", s.lower())


def fetch_readme(path, branch=None):
    brs = ([branch] if branch else []) + [b for b in BRANCHES if b != branch]
    for br in brs:
        for f in FILES:
            try:
                t = get_text(RAW.format(path=path, br=br, f=f), timeout=20)
                if t and len(t) > 40 and "redirected" not in t[:120] and "sign_in" not in t[:200]:
                    return t
            except Exception:
                continue
    return None


def parse_dtk(md):
    return sorted(set(DTK_RE.findall(md)), reverse=True) if md else []


def load_live():
    repos = []
    for p in range(1, 8):
        data = _get(API + str(p))
        if not data:
            break
        for r in data:
            repos.append({
                "id": r["id"], "name": r["name"], "path": r["path"], "url": r["web_url"],
                "desc": (r.get("description") or "").replace("\n", " ").strip(),
                "updated": r["last_activity_at"][:10],
                "branch": r.get("default_branch") or "main",
                "clone": f'https://developer.sourcefind.cn/codes/{r["path_with_namespace"]}.git',
            })
        if len(data) < 100:
            break
    # 并发抓各库 README（优先 default_branch），抽 DTK 版本
    def work(r):
        md = fetch_readme(r["path"], r.pop("branch", None))
        r["dtk"] = parse_dtk(md)
        return r
    with ThreadPoolExecutor(max_workers=12) as ex:
        futs = [ex.submit(work, r) for r in repos]
        for _ in as_completed(futs):
            pass
    repos.sort(key=lambda x: x["name"].lower())
    return repos


def _get(url):
    last = None
    for _ in range(4):
        try:
            return get_json(url, timeout=60)
        except Exception as e:
            last = e
            import time
            time.sleep(3)
    raise last


def save_snapshot(rows):
    try:
        json.dump(rows, open(SNAP, "w"), ensure_ascii=False, indent=0)
        json.dump({"fetched": datetime.date.today().isoformat(), "count": len(rows)},
                  open(META, "w"), ensure_ascii=False)
    except Exception:
        pass


def snapshot_age_days():
    try:
        f = json.load(open(META, encoding="utf-8"))["fetched"]
        return (datetime.date.today() - datetime.date.fromisoformat(f)).days
    except Exception:
        return None


def get_rows(force_live=False, offline=False):
    age = snapshot_age_days()
    stale = (age is None) or (age > STALE_DAYS) or (not SNAP.exists())
    if not offline and (force_live or stale):
        try:
            rows = load_live()
            save_snapshot(rows)
            why = "强制刷新" if force_live else ("无本地数据，已联网获取" if age is None else f"本地 {age} 天前，已刷新")
            return rows, f"LIVE OpenDAS API（{why}，{len(rows)} 库）"
        except Exception as e:
            if SNAP.exists():
                return json.load(open(SNAP, encoding="utf-8")), f"本地 snapshot（联网失败回退：{str(e)[:50]}）"
            raise SystemExit(f"❌ 无本地 snapshot 且联网失败：{e}")
    rows = json.load(open(SNAP, encoding="utf-8"))
    tag = f"{age} 天前" if age is not None else "未知日期"
    return rows, f"本地 snapshot（{tag}，{len(rows)} 库）"


def search(q, rows):
    nq = norm(q)
    toks = [norm(t) for t in re.split(r"[\s\-_/]+", q) if norm(t)]
    scored = []
    for r in rows:
        nn = norm(r["name"]); nd = norm(r.get("desc", ""))
        s = 0
        if nq and nq == nn: s += 200
        if nq and nq in nn: s += 100
        if toks and all(t in nn for t in toks): s += 60
        if toks and all(t in (nn + nd) for t in toks): s += 20
        if nq and nq in nd: s += 10
        if s:
            scored.append((s, r))
    scored.sort(key=lambda x: (-x[0], x[1]["name"].lower()))
    return [r for _, r in scored]


def show(r):
    print(f"## {r['name']}")
    if r.get("desc"):
        print(f"- 简介：{r['desc']}")
    dtk = r.get("dtk") or []
    print(f"- 支持 DTK：{' / '.join(dtk) if dtk else '（README 未标注）'}")
    print(f"- 更新：{r['updated']}")
    print(f"- 网页：{r['url']}")
    print(f"- clone：`git clone {r['clone']}`\n")


def main():
    flags = {"--live", "--offline"}
    args = [a for a in sys.argv[1:] if a not in flags]
    rows, src = get_rows(force_live="--live" in sys.argv, offline="--offline" in sys.argv)
    q = " ".join(args).strip()
    print("# OpenDAS 开源库查询" + (f"：「{q}」" if q else "（全部）"))
    print(f"数据源：{src}")
    withdtk = sum(1 for r in rows if r.get("dtk"))
    print(f"共 {len(rows)} 库，{withdtk} 个 README 标注了 DTK 版本\n")
    res = search(q, rows) if q else sorted(rows, key=lambda x: x["updated"], reverse=True)
    if q and not res:
        print(f"❌ 未找到「{q}」。换关键词，或 --live 查最新；人工浏览 https://developer.sourcefind.cn/codes/OpenDAS")
        return
    if q:
        print(f"✅ 命中 {len(res)} 库：\n")
        for r in res[:30]:
            show(r)
        if len(res) > 30:
            print(f"... 另 {len(res) - 30} 库，缩小关键词。")
    else:
        for r in res:
            show(r)


if __name__ == "__main__":
    main()
