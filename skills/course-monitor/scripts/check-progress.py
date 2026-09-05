#!/usr/bin/env python3
"""
快速查看课程学习进度
用法: python3 check-progress.py
"""
import asyncio
import json
import websockets
import urllib.request

PORT = 9229

async def main():
    tabs = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/json/list').read())
    page = next((t for t in tabs if t.get('type') == 'page'), None)
    if not page:
        print("❌ 找不到 Chrome 页面")
        return

    ws = await websockets.connect(page['webSocketDebuggerUrl'], ping_interval=30, ping_timeout=10)

    msg_id = 0

    async def cdp(method, params=None):
        nonlocal msg_id
        msg_id += 1
        msg = {"id": msg_id, "method": method}
        if params:
            msg["params"] = params
        await ws.send(json.dumps(msg))
        while True:
            resp = json.loads(await ws.recv())
            if resp.get("id") == msg_id:
                return resp

    async def eval_js(expr):
        resp = await cdp("Runtime.evaluate", {
            "expression": expr,
            "returnByValue": True,
            "awaitPromise": True
        })
        return resp.get("result", {}).get("result", {}).get("value")

    await cdp("Runtime.enable")

    # Check login
    url = await eval_js("location.href")
    if url and 'login' in url:
        print("❌ 会话已过期，请在 Chrome 窗口中重新登录")
        await ws.close()
        return

    # Navigate to profile
    await cdp("Page.navigate", {"url": "https://course.sdcme.net.cn/profile"})
    await asyncio.sleep(4)

    # Get course data
    data = await eval_js("""
        (function() {
            var items = document.querySelectorAll('[data-video-id]');
            var results = [];
            for (var item of items) {
                var vid = item.getAttribute('data-video-id');
                var title = item.getAttribute('data-title');
                var text = item.innerText;
                var pctMatch = text.match(/(\\d+)%/);
                var pct = pctMatch ? parseInt(pctMatch[1]) : 0;
                var done = text.includes('已完成') || pct >= 100;
                var cats = ['医学人文','医学史','医学家重大发现故事','医学研究伦理与科研诚信','卫生健康政策法规','职业道德与精神','医院感染预防与控制'];
                var cat = '';
                for (var c of cats) { if (text.includes(c)) { cat = c; break; } }
                results.push({vid: vid, title: title, percent: pct, done: done, category: cat});
            }
            return JSON.stringify(results);
        })()
    """)

    if not data:
        print("⚠️  无法获取课程数据")
        await ws.close()
        return

    courses = json.loads(data)
    total = len(courses)
    done = sum(1 for c in courses if c['done'])
    incomplete = [c for c in courses if not c['done']]

    print("=" * 60)
    print("📊 课程学习进度")
    print("=" * 60)
    print(f"  总课程: {total}")
    print(f"  已完成: {done}")
    print(f"  未完成: {len(incomplete)}")
    print(f"  完成率: {done/total*100:.1f}%")
    print()

    if incomplete:
        print("📋 未完成课程：")
        for c in incomplete:
            bar_len = 20
            filled = int(c['percent'] / 100 * bar_len)
            bar = '█' * filled + '░' * (bar_len - filled)
            print(f"  [{bar}] {c['percent']:3d}% | {c['title'][:40]:40s} | {c['category']}")

    print()
    if done == total:
        print("🎉 所有课程已完成！")

    await ws.close()

asyncio.run(main())
