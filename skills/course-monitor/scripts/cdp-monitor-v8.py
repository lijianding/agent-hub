import asyncio
import json
import websockets
import sys
import subprocess
import urllib.request
import base64
from urllib.parse import quote

# ======================== 可配置参数 ========================
SITE_BASE = 'https://course.sdcme.net.cn'
LOGIN_URL = f'{SITE_BASE}/login'
CDP_PORT = 9229

course_categories = [
    ('医学人文', '/course/12'),
    ('医学史', '/course/13'),
    ('医学家重大发现故事', '/course/14'),
    ('医学研究伦理与科研诚信', '/course/15'),
    ('卫生健康政策法规', '/course/16'),
    ('职业道德与精神', '/course/17'),
    ('医院感染预防与控制', '/course/18'),
]
# ==========================================================

msg_id = 0

def log(msg):
    print(msg, flush=True)

def notify(title, message):
    try:
        subprocess.run(['osascript', '-e', f'display notification "{message}" with title "{title}" sound name "Glass"'], capture_output=True, timeout=5)
    except:
        pass

def get_tabs():
    try:
        return json.loads(urllib.request.urlopen(f'http://127.0.0.1:{CDP_PORT}/json/list').read())
    except:
        return []

async def get_page_ws(prefer_course=True):
    tabs = get_tabs()
    if not tabs:
        return None
    if prefer_course:
        for t in tabs:
            if t.get('type') == 'page' and 'sdcme.net.cn' in t.get('url', ''):
                return t['webSocketDebuggerUrl']
    for t in tabs:
        if t.get('type') == 'page':
            return t['webSocketDebuggerUrl']
    return None

async def new_ws(prefer_course=True):
    page_ws = await get_page_ws(prefer_course)
    if not page_ws:
        return None
    return await websockets.connect(page_ws, ping_interval=30, ping_timeout=10)

async def create_new_tab(url):
    try:
        req = urllib.request.Request(f'http://127.0.0.1:{CDP_PORT}/json/new?{url}', method='PUT')
        result = json.loads(urllib.request.urlopen(req).read())
        return result.get('webSocketDebuggerUrl')
    except:
        return None

async def cdp(ws, method, params=None):
    global msg_id
    msg_id += 1
    msg = {"id": msg_id, "method": method}
    if params:
        msg["params"] = params
    await ws.send(json.dumps(msg))
    while True:
        resp = json.loads(await ws.recv())
        if resp.get("id") == msg_id:
            return resp

async def eval_js(ws, expr):
    resp = await cdp(ws, "Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
    return resp.get("result", {}).get("result", {}).get("value")

async def click_element_cdp(ws, selector):
    bbox_raw = await eval_js(ws, f"""(function() {{ var el = document.querySelector('{selector}'); if (!el) return null; var rect = el.getBoundingClientRect(); return JSON.stringify({{x: rect.x + rect.width/2, y: rect.y + rect.height/2}}); }})()""")
    if not bbox_raw:
        return False
    bbox = json.loads(bbox_raw)
    x, y = bbox['x'], bbox['y']
    await cdp(ws, "Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1})
    await cdp(ws, "Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1})
    return True

async def ensure_playing(ws):
    for attempt in range(3):
        unmute_visible = await eval_js(ws, "(function() { var btn = document.querySelector('.prism-unmute-btn'); if (!btn) return 'none'; var style = getComputedStyle(btn); return style.display !== 'none' && style.visibility !== 'hidden' ? 'visible' : 'hidden'; })()")
        if unmute_visible == 'visible':
            await click_element_cdp(ws, '.prism-unmute-btn')
            await asyncio.sleep(0.5)
        is_paused = await eval_js(ws, "(function(){var v=document.querySelector('video'); return v ? v.paused : null})()")
        if not is_paused:
            break
        await click_element_cdp(ws, '.prism-big-play-btn')
        await asyncio.sleep(1)
        is_paused2 = await eval_js(ws, "(function(){var v=document.querySelector('video'); return v ? v.paused : true})()")
        if is_paused2:
            await click_element_cdp(ws, 'video')
            await asyncio.sleep(1)
        await eval_js(ws, "(function(){var v=document.querySelector('video'); if(v&&v.paused){v.play().catch(function(){});}})()")
        await asyncio.sleep(1)
    await eval_js(ws, "(function(){var v=document.querySelector('video'); if(v){v.muted=true;v.volume=0;}})()")
    result = await eval_js(ws, "(function() { var v = document.querySelector('video'); if (!v) return JSON.stringify({error: 'no video'}); return JSON.stringify({playing: !v.paused, muted: v.muted, time: Math.round(v.currentTime)}); })()")
    return result

async def get_video_status(ws):
    return await eval_js(ws, "(function() { var video = document.querySelector('video'); if (!video) return JSON.stringify({error: 'no video'}); return JSON.stringify({paused: video.paused, muted: video.muted, currentTime: Math.round(video.currentTime), duration: Math.round(video.duration), progress: (video.currentTime / video.duration * 100).toFixed(1) + '%', remainingMin: Math.round((video.duration - video.currentTime) / 60), ended: video.ended}); })()")

async def finish_stuck_videos(ws):
    """盲点修复：课程卡显示 100%（平台按“已观看”计），但底层视频可能
    暂停在 99.x% 未真正播完。逐门打开播放器，若视频未真正 ended
    （进度≥99% 且未结束），补播到结尾。
    调用时机：仅当 profile 层面已全部“完成”时（play_list 为空），
    以避免正常部分未完成运行时的额外开销。"""
    courses = await get_profile_courses(ws)
    if not courses:
        return 0
    log(f"  校验 {len(courses)} 门已“完成”课程的真实视频状态...")
    fixed = 0
    for c in courses:
        vid = c['vid']; title = c['title']
        href = f"{SITE_BASE}/play/index.html?vid={vid}&title={quote(title)}"
        for attempt in range(2):
            try:
                await cdp(ws, "Page.navigate", {"url": href})
                break
            except:
                ws = await safe_connect()
                if not ws:
                    return fixed
        await asyncio.sleep(6)
        status = await get_video_status(ws)
        if not status:
            continue
        try:
            d = json.loads(status)
        except:
            continue
        if d.get('error') or d.get('duration') in (None, 0):
            continue
        if d.get('ended'):
            continue
        pct = 0
        try:
            pct = float(str(d.get('progress', '0%')).replace('%', ''))
        except:
            pct = 0
        if pct < 99.0:
            continue  # 只补播 99% 附近卡顿的（与 finish-all-99 一致）
        log(f"  ⚠️  {title[:30]} 卡在 {pct:.1f}%，补播...")
        await ensure_playing(ws)
        await asyncio.sleep(3)
        res = await smart_sleep(ws, 600)
        after = await get_video_status(ws)
        ended_ok = (res == 'ended')
        if not ended_ok and after:
            try:
                ended_ok = json.loads(after).get('ended', False)
            except:
                ended_ok = False
        if ended_ok:
            fixed += 1
            log(f"  ✅ 补播完成")
    log(f"  校验完成：补播 {fixed} 门")
    return fixed

async def get_captcha_from_page(ws):
    b64 = await eval_js(ws, '(function() { var canvas = document.createElement("canvas"); var img = document.getElementById("captchaImg"); if (!img) return null; canvas.width = img.naturalWidth || img.width; canvas.height = img.naturalHeight || img.height; var ctx = canvas.getContext("2d"); ctx.drawImage(img, 0, 0); return canvas.toDataURL("image/png").split(",")[1]; })()')
    return b64

def preprocess_captcha_image(img_bytes):
    """轻微预处理：仅放大 2 倍，不做二值化（避免丢失浅色字符）"""
    try:
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(img_bytes))
        w, h = img.size
        img = img.resize((w * 2, h * 2), Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        return buf.getvalue()
    except ImportError:
        return img_bytes
    except Exception as e:
        log(f"  [OCR] 预处理失败: {e}")
        return img_bytes

async def recognize_captcha(ws):
    try:
        import ddddocr
    except ImportError:
        log("  [dddr] ddddocr 未安装")
        return None
    ocr = ddddocr.DdddOcr()
    for retry in range(5):
        b64 = await get_captcha_from_page(ws)
        if not b64:
            await asyncio.sleep(2)
            continue
        img_bytes = base64.b64decode(b64)
        processed = preprocess_captcha_image(img_bytes)
        result = ocr.classification(processed)
        log(f"  [OCR] 识别: {result} ({len(result)}位, 第{retry+1}次)")
        if 3 <= len(result) <= 4:
            return result.upper()  # 验证码通常大写
        # 位数不对，刷新重试
        if retry < 4:
            await click_element_cdp(ws, '#refreshCaptchaLink')
            await asyncio.sleep(2)
    log(f"  [OCR] 5次均未得到3-4位结果，返回最后一次")
    return result.upper() if result else None

async def auto_fill_captcha(ws):
    captcha_text = await recognize_captcha(ws)
    if not captcha_text:
        return False
    await eval_js(ws, "(function() { var input = document.querySelector('input[name=\"captcha\"]'); if (input) { input.focus(); input.value = ''; var s = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set; s.call(input, '" + captcha_text + "'); input.dispatchEvent(new Event('input', {bubbles:true})); input.dispatchEvent(new Event('change', {bubbles:true})); return true; } return false; })()")
    log(f"  [OCR] 已填入: {captcha_text} ({len(captcha_text)}位)")
    return True

async def auto_submit_login(ws):
    clicked = await eval_js(ws, "(function() { var btn = document.getElementById('aliyunLoginBtn') || document.querySelector('button[type=\"submit\"]') || document.querySelector('.login-btn') || Array.from(document.querySelectorAll('button')).find(b => b.innerText.includes('登录')); if (btn) { btn.click(); return true; } return false; })()")
    if clicked:
        log("  [登录] 已点击登录按钮")
    else:
        log("  [登录] 未找到登录按钮")
    return clicked

async def check_login(ws):
    try:
        url = await eval_js(ws, "location.href")
        return url and 'login' not in url
    except:
        return False

async def check_login_via_http():
    tabs = get_tabs()
    for t in tabs:
        if t.get('type') == 'page' and 'sdcme.net.cn' in t.get('url', ''):
            url = t.get('url', '')
            if 'login' in url:
                continue
            try:
                ws = await websockets.connect(t['webSocketDebuggerUrl'], ping_interval=30, ping_timeout=10)
                await cdp(ws, "Page.navigate", {"url": f"{SITE_BASE}/profile"})
                await asyncio.sleep(3)
                has_courses = await eval_js(ws, "(function() { return document.querySelectorAll('[data-video-id]').length > 0; })()")
                await ws.close()
                if has_courses:
                    return True
            except:
                continue
    return False

async def auto_navigate_to_login():
    tabs = get_tabs()
    for t in tabs:
        if t.get('type') == 'page' and 'sdcme.net.cn' in t.get('url', ''):
            try:
                ws = await websockets.connect(t['webSocketDebuggerUrl'], ping_interval=30, ping_timeout=10)
                await cdp(ws, "Page.navigate", {"url": LOGIN_URL})
                log("  [登录] 已导航到登录页")
                await ws.close()
                return True
            except:
                continue
    ws_url = await create_new_tab(LOGIN_URL)
    if ws_url:
        log("  [登录] 已新建标签页")
        return True
    return False

async def check_login_error(ws):
    """检查登录页是否有错误提示（验证码错误等）"""
    error_msg = await eval_js(ws, """(function() {
        var els = document.querySelectorAll('.error-message, .alert-danger, [class*="error"], [class*="alert"]');
        for (var el of els) {
            var text = el.innerText || '';
            if (text.includes('验证码') || text.includes('错误') || text.includes('失败')) {
                return text.trim().substring(0, 50);
            }
        }
        return null;
    })()""")
    return error_msg

async def wait_for_login(ws):
    log("  [登录] 会话过期，自动处理...")
    await auto_navigate_to_login()
    await asyncio.sleep(3)

    ws = await new_ws(prefer_course=True)
    if not ws:
        return False
    await cdp(ws, "Runtime.enable")
    await asyncio.sleep(3)

    max_login_attempts = 8
    for login_attempt in range(max_login_attempts):
        # 自动识别并填入验证码
        captcha_ok = await auto_fill_captcha(ws)
        if not captcha_ok:
            log("  [OCR] 验证码识别失败，刷新重试...")
            await click_element_cdp(ws, '#refreshCaptchaLink')
            await asyncio.sleep(2)
            continue

        # 自动提交登录
        await auto_submit_login(ws)
        log(f"  [登录] 等待响应 (尝试 {login_attempt+1}/{max_login_attempts})...")

        # 等待 5 秒检查登录结果
        login_success = False
        for i in range(5):
            await asyncio.sleep(5)

            # 重新连接 WebSocket
            ws_new = await new_ws(prefer_course=True)
            if ws_new:
                await ws.close()
                ws = ws_new
                await cdp(ws, "Runtime.enable")

            # 检查是否已离开登录页（登录成功）
            url = await eval_js(ws, "location.href")
            if url and 'login' not in url:
                log("  [登录] 成功!")
                notify("公需课监控", "登录成功")
                login_success = True
                break

            if i == 0:
                log(f"  [登录] 响应中...")

        if login_success:
            await asyncio.sleep(2)
            return True

        # 登录失败，刷新验证码重试
        log(f"  [登录] 验证码错误或登录失败，刷新重试...")
        await click_element_cdp(ws, '#refreshCaptchaLink')
        await asyncio.sleep(2)
    return False

async def safe_connect():
    for attempt in range(3):
        try:
            ws = await new_ws()
            if ws:
                await cdp(ws, "Runtime.enable")
                return ws
        except Exception as e:
            await asyncio.sleep(2)
    return None

async def get_profile_courses(ws):
    await cdp(ws, "Page.navigate", {"url": f"{SITE_BASE}/profile"})
    await asyncio.sleep(4)
    data = await eval_js(ws, "(function() { var items = document.querySelectorAll('[data-video-id]'); var results = []; for (var item of items) { var vid = item.getAttribute('data-video-id'); var title = item.getAttribute('data-title'); var text = item.innerText; var pctMatch = text.match(/(\\d+)%/); var pct = pctMatch ? parseInt(pctMatch[1]) : 0; var done = text.includes('已完成') || pct >= 100; var durMatch = text.match(/(\\d+分\\d+秒|\\d+分|\\d+秒)/); var dur = durMatch ? durMatch[1] : ''; var cats = ['医学人文','医学史','医学家重大发现故事','医学研究伦理与科研诚信','卫生健康政策法规','职业道德与精神','医院感染预防与控制']; var cat = ''; for (var c of cats) { if (text.includes(c)) { cat = c; break; } } results.push({vid: vid, title: title, percent: pct, done: done, duration: dur, category: cat}); } return JSON.stringify(results); })()")
    return json.loads(data) if data else []

async def get_all_video_links(ws):
    vid_to_href = {}
    for cat_name, cat_path in course_categories:
        url = f'{SITE_BASE}{cat_path}'
        await cdp(ws, "Page.navigate", {"url": url})
        await asyncio.sleep(3)
        if not await check_login(ws):
            if not await wait_for_login(ws):
                return vid_to_href
            ws_new = await safe_connect()
            if not ws_new:
                return vid_to_href
            await ws.close()
            ws = ws_new
            await cdp(ws, "Page.navigate", {"url": url})
            await asyncio.sleep(3)
        links = await eval_js(ws, "(function() { var links = Array.from(document.querySelectorAll('a[href*=\"/play/\"]')); return JSON.stringify(links.map(a => { var href = a.href; var urlMatch = href.match(/vid=([^&]+)/); var titleMatch = href.match(/title=([^&]+)/); return { vid: urlMatch ? urlMatch[1] : '', title: titleMatch ? decodeURIComponent(titleMatch[1]) : '', href: href }; })); })()")
        if links:
            for l in json.loads(links):
                if l['vid']:
                    vid_to_href[l['vid']] = {'href': l['href'], 'title': l['title'], 'category': cat_name}
    return vid_to_href

async def smart_sleep(ws, seconds):
    elapsed = 0
    chunk = min(60, seconds)
    while elapsed < seconds:
        await asyncio.sleep(chunk)
        elapsed += chunk
        chunk = min(60, seconds - elapsed)
        try:
            url = await eval_js(ws, "location.href")
            if url and 'login' in url:
                return 'login_needed'
            status = await get_video_status(ws)
            if status:
                data = json.loads(status)
                duration = data.get('duration')
                remaining = data.get('remainingMin')
                progress_str = data.get('progress', '0%')
                progress_pct = float(progress_str.replace('%', '')) if isinstance(progress_str, str) and '%' in progress_str else 0
                if duration and isinstance(duration, (int, float)) and duration > 0:
                    if data.get('ended') or (progress_pct >= 99.5 and remaining is not None and isinstance(remaining, (int, float)) and remaining <= 0):
                        return 'ended'
                if data.get('paused'):
                    await ensure_playing(ws)
        except:
            return 'disconnected'
    return 'ok'

async def main():
    global msg_id
    log("=" * 60)
    log("公需课自动学习 v9 - 按课件分组，完成一个再开下一个")
    log("=" * 60)

    ws = await safe_connect()
    if not ws:
        log("错误：无法连接 Chrome")
        return

    if not await check_login(ws):
        if not await wait_for_login(ws):
            return
        ws = await safe_connect()
        if not ws:
            return

    log("\n[步骤1] 获取课程...")
    profile_courses = await get_profile_courses(ws)
    profile_vids = set(c['vid'] for c in profile_courses)
    incomplete = [c for c in profile_courses if not c['done']]
    log(f"  已 enroll: {len(profile_vids)}, 未完成: {len(incomplete)}")

    log("\n[步骤2] 扫描分类...")
    vid_to_href = await get_all_video_links(ws)
    log(f"  总链接: {len(vid_to_href)}")

    await ws.close()
    await asyncio.sleep(1)

    # 按课件分组：完成一个课件所有视频后再开始下一个
    from collections import defaultdict
    course_groups = defaultdict(list)
    for c in incomplete:
        vid = c['vid']
        if vid in vid_to_href:
            info = vid_to_href[vid]
            course_groups[c['title']].append({'vid': vid, 'title': c['title'], 'percent': c['percent'], 'category': c['category'], 'duration': c['duration'], 'href': info['href']})

    new_courses = []
    for vid, info in vid_to_href.items():
        if vid not in profile_vids:
            new_courses.append({'vid': vid, 'title': info['title'], 'percent': 0, 'category': info['category'], 'duration': '', 'href': info['href']})

    log(f"\n未完成: {len(incomplete)}, 新课程: {len(new_courses)}")
    for c in new_courses:
        log(f"  + [{c['category']}] {c['title'][:50]}")

    # 课件排序：先按课件内最低进度降序（最接近完成的优先），同课件内按视频进度降序
    sorted_groups = sorted(course_groups.items(), key=lambda x: -min(v['percent'] for v in x[1]))
    play_list = []
    for course_title, videos in sorted_groups:
        videos.sort(key=lambda v: -v['percent'])
        play_list.extend(videos)

    # 新课程放在最后，同样按标题分组
    if new_courses:
        new_groups = defaultdict(list)
        for c in new_courses:
            new_groups[c['title']].append(c)
        for course_title, videos in sorted(new_groups.items(), key=lambda x: x[0]):
            play_list.extend(videos)

    log(f"\n待播放: {len(play_list)} (共 {len(course_groups)} 个课件)")
    for course_title, videos in sorted_groups:
        avg_pct = sum(v['percent'] for v in videos) / len(videos)
        log(f"  📚 {course_title}: {len(videos)}个视频, 平均{avg_pct:.0f}%")

    if not play_list:
        # 盲点修复：profile 层面已全部“完成”时，仍可能有视频卡在 99.x% 暂停，
        # 此时 play_list 为空，主循环不会处理；此处逐门校验并补播到真正 ended。
        log("\n[步骤3] 校验已“完成”课程视频是否真正播完（防 99% 卡顿）...")
        ws_v = await safe_connect()
        if ws_v:
            await finish_stuck_videos(ws_v)
            await ws_v.close()
        log("\n所有课程已完成!")
        notify("公需课监控", "所有课程已完成!")
        return

    video_num = 1
    total = len(play_list)
    completed_count = 0
    failed_count = 0
    current_course = None
    course_completed = 0

    for v in play_list:
        # 检测课件切换
        if v['title'] != current_course:
            current_course = v['title']
            course_completed += 1
            course_total_videos = len(course_groups.get(current_course, [v]))
            log(f"\n{'#'*60}")
            log(f"### 课件 {course_completed}: {current_course} ({course_total_videos}个视频)")
            log(f"{'#'*60}")

        log(f"\n{'='*40}")
        log(f"--- 视频 {video_num}/{total} [{v['category']}] ---")
        log(f"  {v['title']} ({v['percent']}%)")

        ws = await safe_connect()
        if not ws:
            failed_count += 1
            video_num += 1
            continue

        try:
            await cdp(ws, "Page.navigate", {"url": v['href']})
        except:
            ws = await safe_connect()
            if not ws:
                failed_count += 1
                video_num += 1
                continue
            await cdp(ws, "Page.navigate", {"url": v['href']})

        await asyncio.sleep(10)

        # 登录检查
        if not await check_login(ws):
            if not await wait_for_login(ws):
                await ws.close()
                failed_count += 1
                video_num += 1
                continue
            ws = await safe_connect()
            if not ws:
                failed_count += 1
                video_num += 1
                continue
            await cdp(ws, "Page.navigate", {"url": v['href']})
            await asyncio.sleep(10)

        video_ready = False
        for i in range(30):
            try:
                if await eval_js(ws, "!!document.querySelector('video')"):
                    video_ready = True
                    break
            except:
                await asyncio.sleep(3)
        if not video_ready:
            log("  [错误] 视频加载超时")
            await ws.close()
            failed_count += 1
            video_num += 1
            continue

        log("  [加载] 视频就绪")

        try:
            play_result = await ensure_playing(ws)
            log(f"  [播放] {play_result}")
            await asyncio.sleep(3)
            verify = await eval_js(ws, "(function() { var v = document.querySelector('video'); if (!v) return JSON.stringify({error: 'no video'}); return JSON.stringify({playing: !v.paused, time: Math.round(v.currentTime)}); })()")
            log(f"  [验证] {verify}")
            if verify:
                vdata = json.loads(verify)
                if not vdata.get('playing'):
                    await ensure_playing(ws)
        except Exception as e:
            log(f"  [错误] {e}")
            await ws.close()
            failed_count += 1
            video_num += 1
            continue

        ended = False
        stuck_count = 0
        last_time = 0
        check_interval = 60

        while not ended:
            try:
                if not await check_login(ws):
                    if not await wait_for_login(ws):
                        break
                    ws = await safe_connect()
                    if not ws:
                        break
                    await cdp(ws, "Page.navigate", {"url": v['href']})
                    await asyncio.sleep(5)
                    await ensure_playing(ws)
                    last_time = 0
                    continue

                status = await get_video_status(ws)
            except:
                await asyncio.sleep(2)
                ws = await safe_connect()
                if not ws:
                    break
                continue

            if not status:
                await asyncio.sleep(10)
                continue

            try:
                data = json.loads(status)
            except:
                await asyncio.sleep(10)
                continue

            if data.get('error'):
                break

            duration = data.get('duration')
            current_time = data.get('currentTime')
            remaining_min = data.get('remainingMin')
            if duration is None or current_time is None or not isinstance(duration, (int, float)) or not isinstance(current_time, (int, float)):
                await asyncio.sleep(10)
                continue
            if duration <= 0:
                await asyncio.sleep(10)
                continue

            remaining_sec = duration - current_time
            check_interval = 30 if remaining_sec <= 300 else max(60, remaining_sec - 30)
            if last_time == 0:
                log(f"  [间隔] {duration}s, 剩余 {remaining_sec}s, 间隔 {check_interval}s")

            progress = data.get('progress', '?')
            playing_str = '播放中' if not data.get('paused') else '已暂停'
            log(f"  [{progress}] {current_time}s/{duration}s | 剩余 {remaining_min}分 | {playing_str}")

            # 严格完成条件：必须视频真正结束 (ended) 或进度>=99.5% 且剩余<=10 秒
            progress_pct = float(progress.replace('%', '')) if isinstance(progress, str) and '%' in progress else 0
            if data.get('ended') or (progress_pct >= 99.5 and remaining_sec <= 10):
                log("  [完成]!")
                ended = True
                break

            if current_time == last_time:
                stuck_count += 1
                if stuck_count >= 3:
                    await ensure_playing(ws)
                    stuck_count = 0
            else:
                stuck_count = 0
            last_time = current_time

            if data.get('paused'):
                await ensure_playing(ws)

            result = await smart_sleep(ws, check_interval)
            if result == 'ended':
                ended = True
                break
            elif result == 'login_needed':
                if await wait_for_login(ws):
                    ws = await safe_connect()
                    if not ws:
                        break
                    await cdp(ws, "Page.navigate", {"url": v['href']})
                    await asyncio.sleep(5)
                    await ensure_playing(ws)
                    last_time = 0
                    continue
                else:
                    break
            elif result == 'disconnected':
                await asyncio.sleep(2)
                ws = await safe_connect()
                if not ws:
                    break

        if ended:
            completed_count += 1
        else:
            failed_count += 1

        await ws.close()
        video_num += 1

    log("\n" + "=" * 60)
    log(f"完成: {completed_count}, 失败: {failed_count}, 总计: {total}")
    log("=" * 60)
    notify("公需课监控", f"完成 {completed_count}/{total}")

asyncio.run(main())
