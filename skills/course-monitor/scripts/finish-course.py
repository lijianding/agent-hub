#!/usr/bin/env python3
"""
将某课程的播放视频播放到真正结束（解决"卡在99.5%暂停"问题）。
用法: python3 scripts/finish-course.py <vid> <title>
"""
import asyncio, json, sys, urllib.parse, urllib.request, websockets

PORT = 9229
SITE_BASE = "https://course.sdcme.net.cn"

def log(s): print(s, flush=True)

async def main():
    if len(sys.argv) < 3:
        log("用法: python3 finish-course.py <vid> <title>")
        return
    vid, title = sys.argv[1], sys.argv[2]
    url = f"{SITE_BASE}/play/index.html?vid={vid}&title={urllib.parse.quote(title)}"

    tabs = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/json/list').read())
    page = next((t for t in tabs if t.get('type') == 'page'), None)
    if not page:
        log("❌ 找不到 Chrome 页面"); return
    ws = await websockets.connect(page['webSocketDebuggerUrl'], ping_interval=30, ping_timeout=10)
    mid = 0
    async def cdp(method, params=None):
        nonlocal mid; mid += 1
        msg = {"id": mid, "method": method}
        if params: msg["params"] = params
        await ws.send(json.dumps(msg))
        while True:
            r = json.loads(await ws.recv())
            if r.get("id") == mid: return r
    async def ev(expr):
        r = await cdp("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
        return r.get("result", {}).get("result", {}).get("value")

    await cdp("Page.enable"); await cdp("Runtime.enable")
    await cdp("Page.navigate", {"url": url}); await asyncio.sleep(6)

    # 状态
    st = await ev("""(function(){var v=document.querySelector('video');if(!v)return JSON.stringify({err:'no video'});return JSON.stringify({ct:Math.round(v.currentTime),dur:Math.round(v.duration||0),paused:v.paused,muted:v.muted});})()""")
    st = json.loads(st)
    log(f"初始: ct={st.get('ct')} dur={st.get('dur')} paused={st.get('paused')}")

    # 确保播放：静音 + play()
    await ev("""(function(){var v=document.querySelector('video');if(v){v.muted=true;var p=v.play();if(p&&p.catch)p.catch(function(){});}return true;})()""")
    await asyncio.sleep(2)

    # 轮询直到结束
    for i in range(120):
        await asyncio.sleep(5)
        st = await ev("""(function(){var v=document.querySelector('video');if(!v)return JSON.stringify({err:'no video'});return JSON.stringify({ct:Math.round(v.currentTime),dur:Math.round(v.duration||0),paused:v.paused,ended:v.ended});})()""")
        try:
            d = json.loads(st)
        except Exception:
            continue
        if d.get('err'):
            log(f"  [异常] {d}"); break
        ct, dur = d.get('ct',0), d.get('dur',0)
        pct = (ct/dur*100) if dur else 0
        log(f"  [{pct:.1f}%] {ct}/{dur} paused={d.get('paused')} ended={d.get('ended')}")
        # 真正结束：ended，或进度≥99.9%
        if d.get('ended') or (dur and ct >= dur - 2) or pct >= 99.9:
            log("✅ 视频已播放到结尾")
            break
        # 若中途被暂停，重新播放
        if d.get('paused'):
            await ev("""(function(){var v=document.querySelector('video');if(v){v.muted=true;var p=v.play();if(p&&p.catch)p.catch(function(){});}return true;})()""")
    else:
        log("⚠️  超时未确认结束")

    await ws.close()

asyncio.run(main())
