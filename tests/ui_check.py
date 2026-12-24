"""Browser test of the page. Usage: CHROME=/path python tests/ui_check.py [url] [screenshot_dir]"""
import sys, os, pathlib
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else pathlib.Path(__file__).resolve().parents[1].joinpath('index.html').as_uri()
shots = sys.argv[2] if len(sys.argv) > 2 else None; exe = os.environ.get('CHROME')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else p.chromium.launch()
    pg = b.new_page(viewport={'width': 1320, 'height': 1000}, accept_downloads=True); errs = []; reqs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('request', lambda r: reqs.append(r.url) if r.url.startswith('http') and not r.url.startswith(url.split('/', 3)[0] + '//' + url.split('/')[2]) else None)
    out = lambda: pg.inner_text('#out'); base = url.split('#')[0]
    def shot(n, full=True):
        if shots: pg.screenshot(path=f'{shots}/{n}.png', full_page=full)
    def answer(v='yes'):
        for q in pg.eval_on_selector_all('#checks input[value=yes]', 'a=>a.map(x=>x.name)'): pg.check(f'input[name="{q}"][value="{v}"]', force=True)
        if pg.locator('#mu-0').count(): pg.fill('#mu-0', '700')
        pg.check('#setup')
    pg.goto(url); assert 'mg Fe/g' in out() and '6 of 6' in out() and 'complete' in pg.inner_text('#checkState') and '2 slices' in out(), out()[:400]; shot('calc')
    for ex, word in [('liver-3t-floor', 'Not graded'), ('heart-3t-overload', 'Iron overload'), ('heart-15t-severe', 'Severe iron overload'), ('invalid', ''), ('liver-15t-normal', 'Normal'), ('liver-15t-mild', 'Mild'), ('liver-3t-moderate', 'Moderate')]:
        pg.select_option('#example', ex); t = out(); assert word in t, (ex, t[:300]); 
        if ex == 'invalid': assert 'Indeterminate' in t
        if ex == 'liver-3t-floor': shot('refused'); pg.click('[data-x=clinical]'); r = pg.inner_text('#report'); assert 'Indeterminate' in r and 'Not reported' in r and 'must not be read as normal' in r; shot('clinical-refused'); pg.click('#repBack')
    # pasted data: field and image check are asked again; no grade before both
    pg.click('#showpaste'); pg.fill('#paste', 'TE\tS8 A\tS8 B\n1ms,800,790\n2ms,600,592\n3ms,450,444\n4ms,338,333\n5ms,254,249\n6ms,190,187'.replace('\t', ',')); pg.click('#dopaste'); assert 'Choose the scanner field' in out(); assert pg.input_value('#sl-0') == '8' and pg.input_value('#id-1') == 'B'
    pg.select_option('#field', '1.5'); assert 'Image check needed' in out() and pg.is_disabled('[data-x=clinical]'); shot('pending'); answer(); assert 'Image check needed' not in out(), out()[:300]
    pg.check('input[name="q-visible"][value="no"]', force=True); assert 'Indeterminate' in out(); pg.check('input[name="q-visible"][value="yes"]', force=True)
    # duplicate ROI must be settled
    for i, v in enumerate([800, 600, 450, 338, 254, 190]): pg.fill(f'#s-{i}-1', str(v))
    assert 'identical values' in out() and 'Indeterminate' in out(); shot('duplicate'); pg.click('[data-v=dup]'); assert '1 of 2' in out(); pg.click('[data-v=distinct]'); assert '2 of 2' in out()
    # leave an echo out, undo; leave a ROI out with a reason
    pg.locator('[data-pt="1-5"]').click(force=True); assert pg.evaluate('IronApp.state().rois[1].excl.length') == 1; pg.click('#undo'); assert pg.evaluate('IronApp.state().rois[1].excl.length') == 0
    pg.uncheck('#on-1'); assert 'without a reason' in out(); pg.fill('#why-1', 'vessel'); assert 'vessel' in out() and 'without a reason' not in out(); pg.check('#on-1')
    # lost liver signal: far below muscle blocks the grade
    pg.fill('#mu-0', '9000'); assert 'of muscle' in out() and 'Indeterminate' in out(); pg.fill('#mu-0', ''); assert 'Enter the muscle signal' in out() or 'Muscle signal was not entered' in out(); pg.fill('#mu-0', '700')
    # methods
    for m in ['all', 'truncated', 'loglin', 'logtrunc', 'manual', 'manuallog', 'offset', 'noise', 'truncation', 'auto']: pg.evaluate(f"document.querySelector('#settings').open=true"); pg.select_option('#method', m); assert 'mg Fe/g' in out(), m
    # hostile text must stay text
    pg.fill('#id-0', '<img/x>'); pg.fill('#te-0', '<img src=x onerror=alert(1)>'); pg.fill('#label', '<b>x</b>'); assert pg.locator('#checks .check b b').count() == 0; assert pg.locator('#out img').count() == 0; (answer(), pg.click('[data-x=technical]')); assert pg.locator('#report img').count() == 0 and '<b>x</b>' in pg.inner_text('#report'); pg.click('#repBack')
    # ---- second review: undo, changed data, removed ROIs, stale reports ----
    mk = lambda T, te=[1.2 + i for i in range(12)], S=1000: '\n'.join(['TE,S1 A'] + [f'{x:.2f},{S * __import__("math").exp(-x / T):.1f}' for x in te])
    def paste(txt, field):
        if pg.is_hidden('#paste'): pg.click('#showpaste')
        pg.fill('#paste', txt); pg.click('#dopaste'); pg.select_option('#field', field)
    paste(mk(9.5), '1.5'); answer(); assert 'Mild' in out(), out()[:200]; paste(mk(25), '3'); pg.click('#undo'); assert pg.input_value('#field') == '1.5' and 'Image check needed' in out(), 'undo must restore the field and clear answers'
    answer(); assert 'Mild' in out(); paste(mk(20), '3'); pg.check('#organ-heart', force=True); pg.select_option('#field', '1.5'); pg.click('#undo'); assert pg.is_checked('#organ-liver') and 'Image check needed' in out()
    answer(); pg.fill('#s-0-0', '777'); assert 'Image check needed' in out() or 'Indeterminate' in out(); assert pg.locator('#checks input:checked').count() == 0 and pg.evaluate("document.activeElement.id") == 's-0-0'
    paste(mk(20), '1.5'); answer(); pg.click('[data-x=clinical]'); assert 'within the normal reference range' in pg.inner_text('#report'); pg.click('#repBack'); pg.fill('#mu-0', '9000'); pg.goto(base + '#report'); assert pg.is_visible('#v-calculator') and pg.inner_text('#report') == '', 'stale report'
    two = 'TE,S1 A,S1 B\n' + '\n'.join(f'{1.2 + i:.1f},{1000 * 2.718281828 ** (-(1.2 + i) / 20):.1f},{(( 1000 * 2.718281828 ** (-(1.2 + i) / 1.2)) ** 2 + 900) ** .5:.1f}' for i in range(12)); paste(two, '1.5'); answer(); assert 'Indeterminate' in out(); pg.click('#delR'); answer(); assert 'measured and then removed' in out() and 'Indeterminate' in out(), out()[:500]; (answer(), pg.click('[data-x=technical]')); assert 'measured and then removed' in pg.inner_text('#report'); pg.click('#repBack')
    paste(mk(20), '1.5'); answer(); pg.click('#addS'); assert pg.locator('#mu-1').count() == 1 and 'Image check needed' in out() or 'Indeterminate' in out(); pg.click('#undo'); answer(); pg.check('input[name="q-motion"][value="no"]', force=True); pg.click('[data-x=clinical]'); assert 'Motion, ghosting' in pg.inner_text('#report'); assert 'Synthetic' not in pg.inner_text('#report'); pg.click('#repBack')
    # third review: emptied or removed ROIs, wrong labels, details of the previous patient
    paste(two, '1.5'); answer(); [pg.fill(f'#s-{i}-1', '') for i in range(12)]; pg.press('#s-11-1', 'Tab'); answer(); assert 'measured and then removed' in out() and 'Indeterminate' in out(), out()[:400]; pg.click('#delR'); answer(); assert 'measured and then removed' in out()
    paste(two, '1.5'); answer(); pg.check('#organ-heart', force=True); pg.click('#delR'); pg.check('#organ-liver', force=True); answer(); assert 'measured and then removed' in out()
    pg.fill('#label', 'PT-A'); paste(mk(20), '1.5'); assert pg.input_value('#label') == ''; pg.fill('#label', 'PT-B'); pg.click('#undo'); assert pg.input_value('#label') == 'PT-A', pg.input_value('#label')
    pg.select_option('#example', 'liver-15t-normal'); pg.check('#mode-map', force=True); pg.select_option('#mapKind', 'corrected'); pg.fill('#mgrid [data-m=value][data-k="0"]', '80'); pg.click('#mAdd'); pg.fill('#mgrid [data-m=value][data-k="1"]', '700'); pg.press('#mgrid [data-m=value][data-k="1"]', 'Tab'); answer(); pg.click('[data-x=clinical]'); assert 'Synthetic' not in pg.inner_text('#report'); pg.click('#repBack'); pg.fill('#mgrid [data-m=value][data-k="1"]', ''); pg.press('#mgrid [data-m=value][data-k="1"]', 'Tab'); pg.click('#mDel'); answer(); assert 'measured and then removed' in out() and 'Indeterminate' in out()
    pg.check('#mode-signal', force=True); pg.select_option('#example', 'liver-15t-normal'); open('/tmp/add.csv', 'w').write(mk(20)); pg.evaluate("document.querySelector('#openSlice').click()") if False else None
    with pg.expect_file_chooser() as fc: pg.click('#openSlice')
    fc.value.set_files('/tmp/add.csv'); pg.wait_for_timeout(200); assert 'synthetic example' in pg.inner_text('#ioMsg'); assert pg.evaluate('IronApp.state().rois.length') == 3; paste(mk(20), '1.5'); assert pg.evaluate('IronApp.state().map.length') == 1
    # fourth review: a column pasted over old signals must not keep muscle value or study code; settings reset with new data
    paste(mk(20), '1.5'); answer(); pg.fill('#label', 'PT-A'); assert 'Normal' in out(); pg.evaluate("document.querySelector('#settings').open=true"); pg.select_option('#method', 'loglin')
    col = '\n'.join(f'{900 * 2.718281828 ** (-(1.2 + i) / 9):.1f}' for i in range(12)); pg.evaluate("t=>{const d=new DataTransfer();d.setData('text',t);document.querySelector('#s-0-0').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}", col)
    assert pg.input_value('#mu-0') == '' and pg.input_value('#label') == '' and 'Image check needed' in out(), (pg.input_value('#mu-0'), pg.input_value('#label')); assert pg.input_value('#s-1-0') != '' ; paste(mk(20), '1.5'); assert pg.input_value('#method') == 'auto'
    pg.select_option('#example', 'liver-15t-mild'); pg.fill('#label', 'PT-C'); paste(mk(20), '1.5'); assert pg.input_value('#label') == 'PT-C'; pg.fill('#s-3-0', '830'); assert pg.input_value('#label') == 'PT-C'
    # fifth review: the confirmation names the study code, so a code can never move to another patient unconfirmed
    conf = lambda: pg.inner_text('#checks .check')
    pg.goto(base + '#calculator'); pg.reload(); pg.evaluate("t=>{const d=new DataTransfer();d.setData('text',t);document.querySelector('#s-0-0').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}", col); pg.fill('#label', 'CODE-A'); assert 'CODE-A' in conf(); answer(); paste(mk(20), '1.5'); assert not pg.is_checked('#setup') and (pg.input_value('#label') == '' or 'CODE-A' in conf())
    paste(mk(20), '1.5'); pg.check('#mode-map', force=True); pg.fill('#mgrid [data-m=value][data-k="0"]', '45'); pg.fill('#label', 'CODE-A'); pg.select_option('#mapKind', 'corrected'); answer(); assert 'Normal' in out(); pg.fill('#mgrid [data-m=value][data-k="0"]', '600'); assert not pg.is_checked('#setup') and 'Image check needed' in out() and 'CODE-A' in conf(); pg.check('#mode-signal', force=True); paste(mk(9), '1.5'); assert not pg.is_checked('#setup') and (pg.input_value('#label') == '' or 'CODE-A' in conf())
    paste(mk(20), '1.5'); pg.fill('#label', 'CODE-A'); answer(); pg.evaluate("t=>{const d=new DataTransfer();d.setData('text',t);document.querySelector('#s-0-0').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}", col); pg.fill('#label', 'CODE-B'); pg.click('#undo'); assert pg.input_value('#label') == 'CODE-A', pg.input_value('#label')
    answer(); assert 'Normal' in out(); pg.fill('#label', 'CODE-X'); assert not pg.is_checked('#setup') and 'Image check needed' in out() and pg.is_checked('input[name="q-clean"][value="yes"]')
    sev = 'TE,S1 A\n' + '\n'.join(f'{1.2 + i:.1f},{((1000 * 2.718281828 ** (-(1.2 + i) / 1.1)) ** 2 + 1600) ** .5:.1f}' for i in range(12)); paste(mk(20), '1.5'); pg.fill('#label', 'CODE-A'); answer(); paste(sev, '1.5'); assert 'Indeterminate' in out() and pg.is_disabled('[data-x=clinical]'); answer(); assert pg.is_enabled('[data-x=clinical]')
    # reports and exports on the two-slice example, with and without the 1.5 T equivalent
    pg.select_option('#example', 'liver-3t-slices'); pg.fill('#label', 'DEMO-01'); pg.fill('#edate', '2026-12-24'); assert '2026-12-24' in conf(); pg.check('#setup'); pg.fill('#seq', 'Multi-echo GRE'); pg.click('[data-x=clinical]'); r = pg.inner_text('#report'); assert 'Synthetic example' in r and 'Equivalent at 1.5 T' not in r and 'Mild' in r and 'in two slices' in r and '(3T)' in r and '24 December 2026' in r and 'below 1.8' in r, r; shot('clinical')
    if shots: pg.pdf(path=f'{shots}/clinical.pdf', format='A4', print_background=True)
    pg.click('#repBack'); pg.check('#eqv'); pg.click('[data-x=clinical]'); assert 'mathematically converted estimate, not measured' in pg.inner_text('#report'); pg.click('#repBack'); (answer(), pg.click('[data-x=technical]')); r = pg.inner_text('#report'); assert all(w in r for w in ['Technique', 'Detailed quantitative analysis', 'Each slice', 'Fitting methods compared', 'Calibrations compared', 'References', 'Image check']); shot('technical')
    if shots: pg.pdf(path=f'{shots}/technical.pdf', format='A4', print_background=True)
    with pg.expect_download() as d: pg.click('#repSave')
    assert d.value.suggested_filename == 'MRI-liver-iron-2026-12-24-full-report.html'; pg.click('#repBack')
    for k, ext in [('xlsx', '.xlsx'), ('csv', '.csv')]:
        with pg.expect_download() as d: pg.click(f'[data-x={k}]')
        assert d.value.suggested_filename.endswith(ext); f = f'/tmp/export{ext}'; d.value.save_as(f)
    pg.set_input_files('#file', '/tmp/export.xlsx'); pg.wait_for_timeout(300); print('xlsx reimport:', pg.inner_text('#ioMsg'))
    # map workflow
    pg.check('#mode-map', force=True); pg.select_option('#field', '3'); pg.fill('#mgrid [data-m=value][data-k="0"]', '400'); assert 'Image check needed' in out(); pg.select_option('#mapKind', 'corrected'); assert pg.input_value('#cal') == 'hernando30'; answer(); assert '5.4' in out() and 'Mild' in out(), out()[:300]; pg.click('#mAdd'); pg.fill('#mgrid [data-m=value][data-k="1"]', '430'); assert 'Image check needed' in out(); answer(); shot('map'); pg.select_option('#mapKind', 'unknown'); assert pg.input_value('#cal') == 'garbowski'; (answer(), pg.click('[data-x=technical]')); pg.click('#repBack')
    pg.check('#organ-heart', force=True); pg.select_option('#dkind', 'T2'); pg.fill('#mgrid [data-m=value][data-k="0"]', '8'); pg.fill('#mgrid [data-m=value][data-k="1"]', '8.2'); answer(); assert 'Iron overload' in out(); pg.click('[data-x=clinical]'); pg.click('#repBack'); pg.check('#organ-liver', force=True); pg.check('#mode-signal', force=True)
    for v in ['roi', 'acquisition', 'ranges', 'methods', 'validation', 'faq', 'about']: pg.goto(base + '#' + v); pg.wait_for_timeout(80); assert pg.is_visible('#v-' + v); shot(v)
    pg.set_viewport_size({'width': 375, 'height': 800}); pg.goto(base + '#calculator'); pg.reload()
    for v in ['calculator', 'roi', 'acquisition', 'ranges', 'methods', 'validation', 'about']:
        pg.goto(base + '#' + v); pg.wait_for_timeout(80); w = pg.evaluate('document.documentElement.scrollWidth'); assert w <= 376, (v, w)
        if v == 'calculator': shot('mobile')
    assert not errs, errs; assert not reqs, reqs; print('UI checks passed; no console errors, no outside requests')
