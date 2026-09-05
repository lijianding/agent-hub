#!/usr/bin/env python3
"""
全量扫描：遍历 profile 全部课程，找出"视频未结束且进度>=99%"的，播放到真正结尾。
解决"卡在99%/课程显示100%但视频播放头没播完"的问题。
日志写入 scripts/finish-all-99.log
"""
import asyncio, json, sys, urllib.parse, urllib.request, websockets

PORT = 9229
SITE_BASE = "https://course.sdcme.net.cn"
LOG_PATH = "/Users/mac/Claude/20260719-公需课自动学习监控/scripts/finish-all-99.log"

def log(s):
    line = f"[{__import__('datetime').datetime.now().strftime('%H:%M:%S')}] {s}"
    print(line, flush=True)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")

async def main():
    tabs = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/json/list').read())
    page = next((t for t in tabs if t.get('type') == 'page'), None)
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

    # 1) 取全部课程 vid + title
    await cdp("Page.navigate", {"url": f"{SITE_BASE}/profile"}); await asyncio.sleep(5)
    courses = await ev("""(function(){
        var items=document.querySelectorAll('[data-video-id]');
        var out=[];
        for(var it of items){ out.push({vid:it.getAttribute('data-video-id'), title:(it.getAttribute('data-title')||'').trim()}); }
        return JSON.stringify(out);
    })()""")
    courses = courses if isinstance(courses, list) else json.loads(courses)
    log(f"扫描课程总数: {len(courses)}")

    fixed = 0
    skipped = 0
    for idx, c in enumerate(courses, 1):
        vid = c['vid']; title = c['title']
        url = f"{SITE_BASE}/play/index.html?vid={vid}&title={urllib.parse.quote(title)}"
        await cdp("Page.navigate", {"url": url}); await asyncio.sleep(5)
        st = await ev("""(function(){
            var v=document.querySelector('video');
            if(!v) return JSON.stringify({err:'no-video'});
            return JSON.stringify({ct:Math.round(v.currentTime), dur:Math.round(v.duration||0), paused:v.paused, ended:v.ended});
        })()""")
        try:
            d = json.loads(st)
        except Exception:
            d = {"err": "parse"}
        if d.get('err') or not d.get('dur'):
            log(f"  [{idx}/{len(courses)}] 跳过(无视频): {title[:30]}")
            skipped += 1
            continue
        ct, dur = d.get('ct',0), d.get('dur',0)
        pct = (ct/dur*100) if dur else 0
        if d.get('ended') or ct >= dur - 2 or pct >= 100:
            log(f"  [{idx}/{len(courses)}] 已100%: {title[:30]} ({pct:.1f}%)")
            skipped += 1
            continue
        if pct < 99.0:
            log(f"  [{idx}/{len(courses)}] 非99%跳过: {title[:30]} ({pct:.1f}%)")
            skipped += 1
            continue
        # 进度在 [99%,100%) 且未结束 -> 播放到结尾
        log(f"  [{idx}/{len(courses)}] ⚠️ 99%未完成 开始补播: {title[:30]} ({pct:.1f}%)")
        await ev("""(function(){var v=document.querySelector('video');if(v){v.muted=true;var p=v.play();if(p&&p.catch)p.catch(function(){});}return true;})()""")
        done = False
        for _ in range(120):
            await asyncio.sleep(4)
            st2 = await ev("""(function(){var v=document.querySelector('video');if(!v)return JSON.stringify({err:'no-video'});return JSON.stringify({ct:Math.round(v.currentTime),dur:Math.round(v.duration||0),paused:v.paused,ended:v.ended});})()""")
            try:
                d2 = json.loads(st2)
            except Exception:
                continue
            if d2.get('err'):
                break
            ct2, dur2 = d2.get('ct',0), d2.get('dur',0)
            pct2 = (ct2/dur2*100) if dur2 else 0
            if d2.get('ended') or ct2 >= dur2 - 2 or pct2 >= 100:
                log(f"      ✅ 补播完成: {title[:30]} (100%)")
                done = True
                break
            if d2.get('paused'):
                await ev("""(function(){var v=document.querySelector('video');if(v){v.muted=true;var p=v.play();if(p&&p.catch)p.catch(function(){});}return true;})()""")
        if not done:
            log(f"      ⚠️ 补播超时: {title[:30]}")
        fixed += 1

    log(f"扫描结束: 补播 {fixed} 门, 跳过 {skipped} 门")
    await ws.close()

asyncio.run(main())
