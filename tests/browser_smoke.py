"""Optional local Playwright browser smoke test; no network or GPU required once browser dependencies installed."""
import argparse
import os
import sys
import threading
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from launch_demo import make_server
from playwright.sync_api import sync_playwright


def main():
    p=argparse.ArgumentParser();p.add_argument('--archive',type=Path);p.add_argument('--static',action='store_true',help='Render HTML directly in a blank browser page (no HTTP integration)');args=p.parse_args()
    if args.static and args.archive: p.error('--archive requires normal HTTP mode')
    server=make_server(0);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    url=f'http://127.0.0.1:{server.server_port}/'
    try:
        with sync_playwright() as pw:
            opts={'headless':True}
            if os.environ.get('CHROMIUM_PATH'):opts['executable_path']=os.environ['CHROMIUM_PATH']
            browser=pw.chromium.launch(**opts)
            page=browser.new_page(viewport={'width':1440,'height':920})
            errors=[];external=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.route('**/*',lambda route: route.continue_() if route.request.url.startswith(url) else (external.append(route.request.url),route.abort()))
            if args.static:
                page.set_content((ROOT/'demo/index.html').read_text())
            else:
                page.goto(url);page.wait_for_selector('#mode:text("本机服务 · RUNNING")')
            def nav(name): page.locator(f'nav [data-view="{name}"]').click(); assert page.locator(f'#{name}').is_visible()
            nav('memory');assert '11.501' in page.locator('#memory-out').inner_text()
            page.locator('[data-preset="p10"]').click();assert '7.188' in page.locator('#memory-out').inner_text()
            page.locator('#w').fill('0');assert '参数不合法' in page.locator('#memory-error').inner_text();page.locator('[data-preset="p16"]').click()
            nav('kv');assert '5.625' in page.locator('#kv-out').inner_text();page.locator('[data-length="8192"]').click();assert '1.125' in page.locator('#kv-out').inner_text()
            nav('parallel')
            for x in ['fsdp','dp','tp','pp','cp']:
                page.locator('#strategy').select_option(x);assert page.locator('#parallel-out .metric').count()==2
            nav('optimizer');assert '10.400' in page.locator('#optimizer-out').inner_text()
            nav('benchmark');assert '1.915' in page.locator('#bench-out').inner_text();page.locator('#ba').fill('100, 3, 5');page.locator('#bb').fill('100, 2, 2');page.locator('#warm').fill('1');assert '2.000×' in page.locator('#bench-out').inner_text()
            nav('logs');page.locator('#example-log').click();assert '缺失 Rank 的已观察 Step\n1' in page.locator('#log-out').inner_text();assert '损坏片段 / 非JSON行\n1 / 0' in page.locator('#log-out').inner_text()
            nav('evidence');assert page.locator('#verify-btn').is_enabled() != args.static
            if args.archive:
                page.locator('#archive').set_input_files(str(args.archive));page.locator('#verify-btn').click();page.wait_for_function('document.querySelector("#verify-result").textContent.includes("files_verified")',timeout=30000)
                assert '"files_verified": 339' in page.locator('#verify-result').inner_text();assert '"matches_official_archive_sha256": true' in page.locator('#verify-result').inner_text()
            nav('learn');assert '32K 单步训练' in page.locator('#cases').inner_text()
            nav('home');page.screenshot(path=os.environ.get('SCREENSHOT_PATH','/tmp/heterotrain-home.png'))
            page.set_viewport_size({'width':390,'height':844});nav('memory');assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.screenshot(path=os.environ.get('MOBILE_SCREENSHOT_PATH','/tmp/heterotrain-mobile.png'))
            assert not errors,errors;assert not external,external
            browser.close()
            print(('BROWSER_STATIC_SMOKE_PASS' if args.static else 'BROWSER_HTTP_SMOKE_PASS') + ': 9 views, presets, invalid input, benchmark, logs, responsive layout, no external requests' + (', real archive 339/339' if args.archive else ''))
    finally: server.shutdown();server.server_close();thread.join(timeout=2)

if __name__=='__main__':main()
