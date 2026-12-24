"""Browser test of the page. Usage: python tests/ui_check.py [url] [screenshot_dir]"""
import sys, os, pathlib
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
shots = sys.argv[2] if len(sys.argv) > 2 else None
exe = os.environ.get('CHROME')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else p.chromium.launch()
    pg = b.new_page(viewport={'width': 1320, 'height': 1000}, accept_downloads=True); errs = []; reqs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('request', lambda r: reqs.append(r.url) if r.url.startswith('http') and not r.url.startswith(url.split('/', 3)[0] + '//' + url.split('/')[2]) else None)
    pg.goto(url); assert 'Acceptable' in pg.inner_text('#out')
    def shot(n, full=True):
        if shots: pg.screenshot(path=f'{shots}/{n}.png', full_page=full)
    shot('calc')
    for ex, word in [('liver-3t-floor', 'Not graded'), ('heart-3t-overload', 'Iron overload'), ('heart-15t-severe', 'Severe iron overload'), ('invalid', 'Not graded'), ('liver-15t-normal', 'Normal')]:
        pg.select_option('#example', ex); assert word in pg.inner_text('#out .head'), ex; shot(ex) if ex == 'liver-3t-floor' else None
    # paste
    pg.click('#showpaste'); pg.fill('#paste', '\tRoi A,Roi B\n1ms,800,790\n2ms,600,500\n3ms,450,320\n4ms,338,200\n5ms,254,128\n6ms,190,82'); pg.click('#dopaste'); assert 'Choose the scanner field' in pg.inner_text('#out'); pg.select_option('#field', '1.5'); assert pg.input_value('#te-0') == '1' and pg.input_value('#s-5-1') == '82'
    # click a point to exclude, then undo
    pg.locator('[data-pt="0-5"]').click(force=True); assert pg.evaluate('IronApp.state().excl[0].length') == 1; pg.click('#undo'); assert pg.evaluate('IronApp.state().excl[0].length') == 0
    # paste into a cell as a user would from Excel
    pg.evaluate("""()=>{const d=new DataTransfer();d.setData('text','1\\t500\\n2\\t400\\n3\\t320\\n4\\t256\\n5\\t205');document.querySelector('#te-0').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}"""); assert pg.evaluate('IronApp.state().te.length') == 5
    # hostile text must stay text
    pg.fill('#te-0', '<img src=x onerror=alert(1)>'); assert pg.locator('#out img').count() == 0; pg.click('#undo')
    for k, ext in [('report', '.html'), ('xlsx', '.xlsx'), ('csv', '.csv')]:
        with pg.expect_download() as d: pg.click(f'[data-x={k}]')
        assert d.value.suggested_filename.endswith(ext)
        if shots: d.value.save_as(f'{shots}/export{ext}')
    if shots: pg.set_input_files('#file', f'{shots}/export.xlsx'); pg.wait_for_timeout(200); print('xlsx reimport:', pg.inner_text('#ioMsg'))
    pg.check('#mode-direct', force=True); pg.fill('#dval', '6'); assert 'not assessed' in pg.inner_text('#out'); pg.check('#mode-signal', force=True)
    for v in ['roi', 'acquisition', 'ranges', 'methods', 'validation', 'faq', 'about']: pg.goto(url.split('#')[0] + '#' + v); pg.wait_for_timeout(80); assert pg.is_visible('#v-' + v); shot(v)
    pg.set_viewport_size({'width': 375, 'height': 800}); 
    for v in ['calculator', 'roi', 'acquisition', 'ranges', 'methods', 'about']:
        pg.goto(url.split('#')[0] + '#' + v); pg.wait_for_timeout(80); w = pg.evaluate('document.documentElement.scrollWidth'); assert w <= 376, (v, w)
        if v == 'calculator': shot('mobile')
    if '--csv' in sys.argv:
        pg.set_viewport_size({'width': 1320, 'height': 1000}); pg.goto(url.split('#')[0] + '#calculator'); pg.set_input_files('#file', sys.argv[sys.argv.index('--csv') + 1]); pg.select_option('#field', '3'); pg.wait_for_timeout(200); print(pg.inner_text('#out')[:600]); shot('real')
    assert not errs, errs; assert not reqs, reqs; print('UI checks passed; no console errors, no outside requests')
