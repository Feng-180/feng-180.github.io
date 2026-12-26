import datetime
import os
import sys
import urllib.request
import urllib.error
import html
import concurrent.futures
from typing import Tuple, List, Dict, Any

# ================= 配置区域 =================
SOURCE_FILE = "sources.txt"      # 输入：源文件
HTML_FILE = "nodes.html"         # 输出1：网页
TXT_FILE = "sub_all.txt"         # 输出2：纯订阅链接文件
CHECK_TIMEOUT = 10               # URL 可用性检测超时（秒）

# 默认源 (如果用户没有 sources.txt)
DEFAULT_SOURCES = """
节点池_多协议聚合#https://raw.githubusercontent.com/peasoft/NoMoreWalls/master/list.txt
全球节点_自动抓取#https://raw.githubusercontent.com/mfuu/v2ray/master/v2ray
高速订阅_每日更新#https://raw.githubusercontent.com/aiboboxx/v2rayfree/main/v2
多国节点_精选合集#https://raw.githubusercontent.com/barry-far/V2ray-Servers/main/Sub
电报采集_大量节点#https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/normal/mix
混合协议_稳定可用#https://raw.githubusercontent.com/vxiaov/free_proxies/main/subscribe/v2ray.txt
爬虫聚合_自动更新#https://raw.githubusercontent.com/Leon406/SubCrawler/master/sub/share/vless
永久免费_持续维护#https://raw.githubusercontent.com/Alvin9999/pac2/master/xray/config.json
"""
# ===========================================


def get_html_template(cards_html: str, update_time: str, total_count: int) -> str:
    """
    【赛博矩阵 V4.0】网页模板 - 含搜索、状态筛选、统计、回到顶部
    """
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#05020a">
  <meta name="description" content="全球节点订阅库 - 实时更新的高速节点列表，支持一键复制和Clash导入。">
  <meta name="author" content="Feng-180">
  <meta property="og:title" content="风の数据流 | 节点订阅库">
  <meta property="og:description" content="全球节点订阅库，Matrix代码雨风格界面。">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://xn--b9wx86di3h.top/nodes.html">
  <meta property="og:image" content="https://xn--b9wx86di3h.top/logo.png">
  <link rel="canonical" href="https://xn--b9wx86di3h.top/nodes.html">
  <link rel="icon" type="image/png" href="logo.png">
  <link rel="apple-touch-icon" href="logo.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;700;900&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="style.css">
  <title>风の数据流 | 节点订阅库</title>
  <style>
    :root {{ --cyan: #00f2ff; --pink: #ff0055; --void: #05020a; --card-bg: rgba(16, 20, 30, 0.7); --font-code: "Consolas", monospace; --font-main: "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif; }}
    * {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; outline: none; }}
    body {{ margin: 0; color: #fff; font-family: var(--font-main); min-height: 100vh; display: flex; flex-direction: column; align-items: center; padding-bottom: 80px; overflow-x: hidden; }}
    #matrix-canvas {{ position: fixed; inset: 0; z-index: 0; pointer-events: none; opacity: 0.15; }}
    
    .header-group {{ width: 90%; max-width: 600px; margin-top: 50px; position: relative; z-index: 2; }}
    .status-badge {{ font-family: var(--font-code); font-size: 10px; background: var(--cyan); color: #000; padding: 2px 8px; border-radius: 2px; display: inline-block; font-weight: bold; }}
    .page-title {{ font-size: 24px; margin: 10px 0; font-weight: 800; letter-spacing: 2px; text-transform: uppercase; background: linear-gradient(90deg, #fff, #888); -webkit-background-clip: text; color: transparent; }}
    .update-time {{ font-size: 10px; color: #666; font-family: var(--font-code); margin-bottom: 30px; }}

    .search-box {{ width: 90%; max-width: 600px; z-index: 2; margin-bottom: 15px; position: relative; }}
    .search-input {{ width: 100%; padding: 12px 15px 12px 40px; background: rgba(16, 20, 30, 0.7); border: 1px solid rgba(255,255,255,0.1); border-radius: 6px; color: var(--cyan); font-family: var(--font-code); font-size: 12px; backdrop-filter: blur(10px); transition: 0.3s; }}
    .search-input::placeholder {{ color: #555; }}
    .search-input:focus {{ border-color: var(--cyan); box-shadow: 0 0 15px rgba(0,242,255,0.1); }}
    .search-icon {{ position: absolute; left: 14px; top: 50%; transform: translateY(-50%); color: #555; font-size: 14px; pointer-events: none; }}

    .stats-bar {{ width: 90%; max-width: 600px; z-index: 2; display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; font-family: var(--font-code); font-size: 10px; }}
    .stats-info {{ color: #666; }}
    .stats-info span {{ color: var(--cyan); }}
    .btn-copy-all {{ padding: 6px 14px; border: 1px solid #333; border-radius: 4px; color: #888; font-size: 10px; cursor: pointer; transition: 0.3s; background: transparent; font-family: var(--font-code); }}
    .btn-copy-all:hover {{ border-color: var(--pink); color: var(--pink); background: rgba(255,0,85,0.05); }}

    .card-grid {{ width: 90%; max-width: 600px; z-index: 2; display: grid; gap: 15px; }}
    .card {{ background: var(--card-bg); border: 1px solid rgba(255,255,255,0.08); padding: 15px; border-radius: 6px; backdrop-filter: blur(10px); transition: 0.3s; position: relative; overflow: hidden; }}
    .card:hover {{ transform: translateY(-2px); border-color: var(--cyan); box-shadow: 0 5px 20px rgba(0, 242, 255, 0.1); background: rgba(20, 25, 35, 0.9); }}
    .card::before {{ content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: var(--cyan); opacity: 0; transition: 0.3s; }}
    .card:hover::before {{ opacity: 1; }}
    .card.offline {{ opacity: 0.5; }}
    .card.offline::before {{ background: var(--pink); }}

    .c-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }}
    .c-name {{ font-weight: bold; font-size: 14px; }}
    .c-tag {{ font-size: 9px; padding: 2px 5px; background: rgba(255,255,255,0.1); border-radius: 3px; color: #aaa; }}
    .c-tag.active {{ color: var(--cyan); background: rgba(0,242,255,0.1); }}
    .c-tag.offline {{ color: var(--pink); background: rgba(255,0,85,0.1); }}
    
    .link-box {{ font-family: var(--font-code); font-size: 10px; color: #666; background: #000; padding: 8px; border-radius: 4px; border: 1px dashed #333; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: pointer; }}
    .card:hover .link-box {{ color: var(--cyan); border-color: rgba(0,242,255,0.3); }}
    
    .btn-row {{ margin-top: 10px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }}
    .btn {{ padding: 8px 4px; font-size: 10px; text-align: center; border: 1px solid #333; color: #888; text-decoration: none; border-radius: 4px; transition: 0.2s; cursor: pointer; font-family: var(--font-code); white-space: nowrap; }}
    .btn:hover {{ border-color: var(--cyan); color: var(--cyan); background: rgba(0,242,255,0.05); }}
    .btn.clash:hover {{ border-color: #6272f1; color: #6272f1; background: rgba(98,114,241,0.08); }}
    .btn.rocket:hover {{ border-color: #ff9500; color: #ff9500; background: rgba(255,149,0,0.08); }}
    .btn.v2ray:hover {{ border-color: #58d68d; color: #58d68d; background: rgba(88,214,141,0.08); }}
    .btn.surge:hover {{ border-color: #a855f7; color: #a855f7; background: rgba(168,85,247,0.08); }}
    .btn.quanx:hover {{ border-color: #f472b6; color: #f472b6; background: rgba(244,114,182,0.08); }}

    .back-btn {{ margin-top: 40px; z-index: 5; padding: 10px 30px; border: 1px solid var(--cyan); color: var(--cyan); text-decoration: none; border-radius: 50px; font-size: 12px; transition: 0.3s; }}
    .back-btn:hover {{ background: var(--cyan); color: #000; box-shadow: 0 0 20px var(--cyan); }}

    #toast {{ position: fixed; top: 20px; left: 50%; transform: translateX(-50%) translateY(-100%); background: rgba(10,15,20,0.9); border: 1px solid var(--cyan); color: var(--cyan); padding: 10px 20px; border-radius: 4px; font-size: 12px; z-index: 999; opacity: 0; transition: 0.3s; }}
    #toast.show {{ transform: translateX(-50%) translateY(0); opacity: 1; }}

    .scroll-top {{ position: fixed; bottom: 30px; right: 20px; z-index: 100; width: 40px; height: 40px; border-radius: 50%; background: rgba(16,20,30,0.8); border: 1px solid var(--cyan); color: var(--cyan); font-size: 18px; cursor: pointer; display: none; align-items: center; justify-content: center; transition: 0.3s; backdrop-filter: blur(10px); }}
    .scroll-top:hover {{ background: var(--cyan); color: #000; box-shadow: 0 0 20px var(--cyan); }}
    .scroll-top.visible {{ display: flex; }}

    .no-results {{ display: none; text-align: center; color: #555; font-family: var(--font-code); font-size: 12px; padding: 40px 0; z-index: 2; }}


    .filter-bar {{ width: 90%; max-width: 600px; z-index: 2; display: flex; gap: 8px; margin-bottom: 15px; }}
    .filter-btn {{ padding: 6px 16px; border: 1px solid #333; border-radius: 20px; color: #888; font-size: 11px; cursor: pointer; transition: 0.3s; background: transparent; font-family: var(--font-code); }}
    .filter-btn:hover {{ border-color: var(--cyan); color: var(--cyan); }}
    .filter-btn.active {{ border-color: var(--cyan); color: #000; background: var(--cyan); font-weight: bold; }}
    :focus-visible {{ outline: 2px solid var(--cyan); outline-offset: 2px; }}
    @media (prefers-reduced-motion: reduce) {{
      *, *::before, *::after {{ animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; transition-duration: 0.01ms !important; }}
    }}

    @keyframes cardFadeIn {{ from {{ opacity: 0; transform: translateY(20px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    .card {{ opacity: 0; animation: cardFadeIn 0.4s ease forwards; }}
    .card:nth-child(1) {{ animation-delay: 0.05s; }}
    .card:nth-child(2) {{ animation-delay: 0.1s; }}
    .card:nth-child(3) {{ animation-delay: 0.15s; }}
    .card:nth-child(4) {{ animation-delay: 0.2s; }}
    .card:nth-child(5) {{ animation-delay: 0.25s; }}
    .card:nth-child(6) {{ animation-delay: 0.3s; }}
    .card:nth-child(7) {{ animation-delay: 0.35s; }}
    .card:nth-child(8) {{ animation-delay: 0.4s; }}
  </style>
</head>
<body>
  <canvas id="matrix-canvas"></canvas>
  <div id="toast">链接已复制</div>

  <div class="header-group">
    <div class="status-badge">系统在线</div>
    <div class="page-title">全球节点订阅库</div>
    <div class="update-time">最后检测 / 更新：{update_time}</div>
  </div>

  <div class="search-box">
    <span class="search-icon">&#9906;</span>
    <input type="text" class="search-input" id="searchInput" placeholder="搜索节点..." aria-label="搜索节点" oninput="filterNodes()">
  </div>


  <div class="filter-bar" role="group" aria-label="按状态筛选节点">
    <button type="button" class="filter-btn active" data-status="all" onclick="setStatusFilter('all', this)">全部</button>
    <button type="button" class="filter-btn" data-status="online" onclick="setStatusFilter('online', this)">只看在线</button>
    <button type="button" class="filter-btn" data-status="offline" onclick="setStatusFilter('offline', this)">只看离线</button>
  </div>

  <div class="stats-bar">
    <div class="stats-info">节点：<span id="nodeCount">{total_count}</span> / <span id="totalCount">{total_count}</span> · 在线：<span id="onlineCount">-</span></div>
    <button type="button" class="btn-copy-all" onclick="copyAllLinks()">复制全部链接</button>
  </div>

  <div class="card-grid" id="cardGrid">
    {cards_html}
  </div>

  <div class="no-results" id="noResults">未找到匹配的节点</div>

  <a href="portal.html" class="back-btn">返回主控台</a>

  <div class="scroll-top" id="scrollTop" onclick="window.scrollTo({{top:0,behavior:'smooth'}})">&#8593;</div>

  <script src="effects.js"></script>
  <script>
    const canvas = document.getElementById('matrix-canvas');
    const ctx = canvas.getContext('2d');
    let width = canvas.width = window.innerWidth;
    let height = canvas.height = window.innerHeight;
    const chars = '01ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    const drops = [];
    const fontSize = 14;
    const columns = width / fontSize;
    for(let i=0; i<columns; i++) drops[i] = 1;

    function draw() {{
      ctx.fillStyle = 'rgba(5, 2, 10, 0.1)';
      ctx.fillRect(0, 0, width, height);
      ctx.fillStyle = '#003333';
      ctx.font = fontSize + 'px monospace';
      for(let i=0; i<drops.length; i++) {{
        const text = chars[Math.floor(Math.random()*chars.length)];
        ctx.fillText(text, i*fontSize, drops[i]*fontSize);
        if(drops[i]*fontSize > height && Math.random() > 0.975) drops[i] = 0;
        drops[i]++;
      }}
    }}
    window.FengFX.loop(draw); window.addEventListener('resize', ()=>{{ width=canvas.width=window.innerWidth; height=canvas.height=window.innerHeight; }});

    async function copyText(text) {{
      const t = document.getElementById('toast');
      try {{
        await navigator.clipboard.writeText(text);
        t.innerText = "复制成功";
      }} catch (err) {{
        const ta = document.createElement("textarea");
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
        t.innerText = "复制成功（备用方式）";
      }}
      t.classList.add('show');
      setTimeout(()=>t.classList.remove('show'), 2000);
    }}

    function openClient(scheme, url) {{
      window.location.href = scheme + encodeURIComponent(url);
      const t = document.getElementById('toast');
      t.innerText = '正在唤起客户端...';
      t.classList.add('show');
      setTimeout(()=>t.classList.remove('show'), 2500);
    }}

    function openRocket(url) {{
      const b64 = btoa(url);
      window.location.href = 'sub://' + b64;
      const t = document.getElementById('toast');
      t.innerText = '正在唤起 Shadowrocket...';
      t.classList.add('show');
      setTimeout(()=>t.classList.remove('show'), 2500);
    }}

    let statusFilter = 'all';

    function setStatusFilter(status, btn) {{
      statusFilter = status;
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.toggle('active', b === btn));
      filterNodes();
    }}

    function filterNodes() {{
      const keyword = document.getElementById('searchInput').value.toLowerCase();
      const cards = document.querySelectorAll('#cardGrid .card');
      let visibleCount = 0;
      cards.forEach(card => {{
        const name = card.querySelector('.c-name').textContent.toLowerCase();
        const link = card.querySelector('.link-box').textContent.toLowerCase();
        const isOffline = card.classList.contains('offline');
        const matchKeyword = name.includes(keyword) || link.includes(keyword);
        const matchStatus = statusFilter === 'all' || (statusFilter === 'offline') === isOffline;
        const match = matchKeyword && matchStatus;
        card.style.display = match ? '' : 'none';
        if (match) visibleCount++;
      }});
      document.getElementById('nodeCount').textContent = visibleCount;
      document.getElementById('noResults').style.display = visibleCount === 0 ? 'block' : 'none';
    }}

    document.getElementById('onlineCount').textContent =
      document.querySelectorAll('#cardGrid .card:not(.offline)').length;

    async function copyAllLinks() {{
      const cards = document.querySelectorAll('#cardGrid .card');
      const links = [];
      cards.forEach(card => {{
        if (card.style.display !== 'none') {{
          links.push(card.querySelector('.link-box').textContent.trim());
        }}
      }});
      await copyText(links.join('\\n'));
      const t = document.getElementById('toast');
      t.innerText = `已复制 ${{links.length}} 条链接`;
      t.classList.add('show');
      setTimeout(() => t.classList.remove('show'), 2000);
    }}

    window.addEventListener('scroll', () => {{
      const btn = document.getElementById('scrollTop');
      if (window.scrollY > 300) btn.classList.add('visible');
      else btn.classList.remove('visible');
    }});
  </script>
</body>
</html>
"""


def init_sources_if_missing() -> None:
    """初始化源文件"""
    if not os.path.exists(SOURCE_FILE):
        print(f"[WARN] {SOURCE_FILE} 不存在，生成默认源...")
        try:
            with open(SOURCE_FILE, "w", encoding="utf-8") as f:
                f.write(DEFAULT_SOURCES.strip())
        except OSError as e:
            print(f"[ERROR] 无法写入 {SOURCE_FILE}: {e}")


def check_url(url: str) -> Tuple[bool, Any]:
    """
    检测 URL 是否可达
    返回: (bool, int|str) -> (是否可达, HTTP状态码或错误信息)
    """
    try:
        req = urllib.request.Request(url, method='HEAD')
        req.add_header('User-Agent', 'Mozilla/5.0 (compatible; NodeChecker/1.0)')
        with urllib.request.urlopen(req, timeout=CHECK_TIMEOUT) as resp:
            return True, resp.status
    except urllib.error.HTTPError as e_http:
        # 某些服务器不支持 HEAD，尝试 GET
        try:
            req = urllib.request.Request(url)
            req.add_header('User-Agent', 'Mozilla/5.0 (compatible; NodeChecker/1.0)')
            with urllib.request.urlopen(req, timeout=CHECK_TIMEOUT) as resp:
                return True, resp.status
        except urllib.error.HTTPError as e2:
            return False, e2.code
        except urllib.error.URLError as e2:
            return False, str(e2.reason)[:30]
        except Exception as e2:
            return False, str(e2)[:30]
    except urllib.error.URLError as e:
        return False, str(e.reason)[:30]
    except Exception as e:
        return False, str(e)[:30]


def process_data() -> Tuple[str, List[str], Dict[str, int]]:
    """核心处理逻辑"""
    tasks = []
    with open(SOURCE_FILE, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            try:
                # 解析 Name#URL 或 Name,URL
                if "#" in line:
                    parts = line.split("#", 1)
                elif "," in line:
                    parts = line.split(",", 1)
                else:
                    print(f"  [SKIP] 行 {line_num}: 格式无效 -> {line[:50]}")
                    continue

                name = parts[0].strip()
                url = parts[1].strip()

                if not url.startswith(("http://", "https://")):
                    print(f"  [SKIP] 行 {line_num}: 无效URL -> {url[:50]}")
                    continue

                tasks.append({"name": name, "url": url, "line_num": line_num})
            except Exception as e:
                print(f"  [ERROR] 行 {line_num}: {e}")

    results = [None] * len(tasks)
    stats = {"total": len(tasks), "active": 0, "offline": 0}
    
    print(f"  开始并发检测 {len(tasks)} 个订阅源...")
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_index = {executor.submit(check_url, task["url"]): i for i, task in enumerate(tasks)}
        
        completed_count = 0
        for future in concurrent.futures.as_completed(future_to_index):
            index = future_to_index[future]
            task = tasks[index]
            completed_count += 1
            
            try:
                is_active, status = future.result()
            except Exception as e:
                is_active, status = False, str(e)[:30]
            
            results[index] = (is_active, status)
            
            status_str = f"OK ({status})" if is_active else f"FAIL ({status})"
            print(f"  [{completed_count}/{stats['total']}] 检测: {task['name']} ... {status_str}")

    cards_html = ""
    all_urls = []
    
    for i, task in enumerate(tasks):
        is_active, status = results[i]
        name_escaped = html.escape(task["name"])
        url_escaped = html.escape(task["url"])
        
        if is_active:
            stats["active"] += 1
            tag_class = "active"
            tag_text = "在线"
            card_class = ""
        else:
            stats["offline"] += 1
            tag_class = "offline"
            tag_text = "离线"
            card_class = " offline"
        
        all_urls.append(task["url"])
        
        cards_html += f"""
    <div class="card{card_class}">
      <div class="c-top">
        <span class="c-name">{name_escaped}</span>
        <span class="c-tag {tag_class}">{tag_text}</span>
      </div>
      <div class="link-box" onclick="copyText('{url_escaped}')">{url_escaped}</div>
      <div class="btn-row">
        <div class="btn" onclick="copyText('{url_escaped}')">📋 复制链接</div>
        <a class="btn clash" href="clash://install-config?url={url_escaped}">⚡ Clash</a>
        <div class="btn rocket" onclick="openRocket('{url_escaped}')">🚀 小火箭</div>
        <div class="btn v2ray" onclick="openClient('v2rayng://install-sub?url=','{url_escaped}')">🛡️ V2RayN</div>
        <div class="btn surge" onclick="openClient('surge3:///install-config?url=','{url_escaped}')">🌊 Surge</div>
        <div class="btn quanx" onclick="openClient('quantumult-x:///update-configuration?remote-resource=','{url_escaped}')">📡 QuanX</div>
      </div>
    </div>
"""
    return cards_html, all_urls, stats


def main() -> None:
    print("=" * 50)
    print("  风の数据流 - 节点更新工具 v4.0")
    print("=" * 50)
    
    init_sources_if_missing()
    
    print("\n[STEP 1] 提取并检测订阅源...")
    cards_html, all_urls, stats = process_data()
    
    if stats["total"] == 0:
        print("\n[ERROR] 未找到任何有效源，请检查 sources.txt")
        sys.exit(1)
    
    # 1. 生成网页
    print(f"\n[STEP 2] 生成网页文件...")
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    final_html = get_html_template(cards_html, now, stats["total"])
    try:
        with open(HTML_FILE, "w", encoding="utf-8") as f:
            f.write(final_html)
        print(f"  -> {HTML_FILE}")
    except OSError as e:
        print(f"[ERROR] 无法写入 {HTML_FILE}: {e}")

    # 2. 生成 sub_all.txt (聚合文件)
    print(f"[STEP 3] 生成聚合订阅文件...")
    try:
        with open(TXT_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(all_urls))
        print(f"  -> {TXT_FILE}")
    except OSError as e:
        print(f"[ERROR] 无法写入 {TXT_FILE}: {e}")

    # 3. 输出统计报告
    print(f"\n{'=' * 50}")
    print(f"  完成时间: {now}")
    print(f"  总节点数: {stats['total']}")
    print(f"  在线节点: {stats['active']}")
    print(f"  离线节点: {stats['offline']}")
    print(f"{'=' * 50}")


if __name__ == "__main__":
    main()
