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
    out = lambda: pg.inner_text('#res'); base = url.split('#')[0]
    def shot(n, full=True):
        if shots: pg.screenshot(path=f'{shots}/{n}.png', full_page=full)
    def answer(v='yes'):
        for q in pg.eval_on_selector_all('#checks input[value=yes]', 'a=>a.map(x=>x.name)'): pg.check(f'input[name="{q}"][value="{v}"]', force=True)
        for i in range(pg.locator('#checks [data-mu]').count()): pg.fill(f'#mu-{i}', '700')
        pg.check('#setup')
    pend = lambda: 'Quality checks needed' in out() or 'Confirm organ and field strength' in out(); clr = lambda: (pg.click('#clear'), pg.check('#organ-liver', force=True)); mclr = lambda: (pg.click('#mClear'), pg.check('#organ-liver', force=True))
    val = lambda i: pg.input_value('#' + i); demo = lambda ex: (pg.check('#src-demo', force=True), pg.select_option('#example', ex)); real = lambda: pg.check('#src-real', force=True)
    cells = lambda: pg.evaluate("[...document.querySelectorAll('#grid input[data-c]')].map(x=>x.value).join('')")
    # 3.2: opens empty, on real measurements, nothing answered, one heart or three liver ROIs
    opened = lambda: pg.evaluate("document.querySelector('#meta').open=document.querySelector('#repOpt').open=true")
    pg.goto(url); opened(); assert 'Your results will appear here' in out() and cells() == '' and pg.is_checked('#src-real') and pg.input_value('#field') == ''; assert pg.locator('#checks input:checked').count() == 0 and all(pg.is_disabled(f'[data-x={k}]') for k in ['clinical', 'technical', 'xlsx', 'csv']); assert pg.locator('#grid [data-nm=id]').count() == 3; shot('blank')
    # organ and field strength start blank, are marked, and gate the confirmation; the sentence names nothing else
    assert pg.locator('input[name=organ]:checked').count() == 0 and pg.locator('.req').count() == 4 and pg.is_disabled('#setup') and 'Choose the organ and the field strength' in pg.inner_text('#confBox') and pg.locator('#checks fieldset').count() == 0 and pg.is_hidden('#musNote'); pg.select_option('#field', '3'); assert pg.is_disabled('#setup'); pg.check('#organ-heart', force=True); assert pg.is_enabled('#setup') and pg.inner_text('#confBox').strip() == 'I confirm that these measurements are from the Heart, acquired at 3.0 T.'; assert pg.input_value('#method') == 'truncation' and 'Auto' not in pg.inner_text('#method') and 'uscle' not in pg.inner_text('#checks') and pg.locator('#checks fieldset').count() == 3; pg.check('#organ-liver', force=True); assert pg.input_value('#method') == 'auto' and pg.locator('#checks fieldset').count() == 4 and 'Paraspinal muscle signal' in pg.inner_text('#checks') and pg.inner_text('#confBox').strip().startswith('I confirm that these measurements are from the Liver, acquired at 3.0 T'); assert all(w in pg.inner_text('footer') for w in ['FerroQuant Bharat', 'Durgesh K. Dwivedi', 'not a clinically validated medical device']); pg.reload(); opened()
    pg.check('#organ-heart', force=True); assert pg.locator('#grid [data-nm=id]').count() == 1 and 'septum' in pg.inner_text('#roiHelp') and pg.is_hidden('#musNote'); pg.check('#organ-liver', force=True); assert pg.locator('#grid [data-nm=id]').count() == 3 and pg.is_visible('#musNote')
    # real data are set aside in sample mode; every sample is labeled; leaving clears all of it
    pg.select_option('#field', '3'); pg.fill('#label', 'REAL-1'); pg.fill('#te-0', '1.2'); pg.fill('#s-0-0', '555'); demo('liver-3t-slices'); assert val('label') == '' and pg.is_disabled('#label') and pg.is_disabled('#field') and pg.is_hidden('#entry') and not pg.is_editable('#s-0-0'); assert 'Simulated data — educational purposes only' in out() and '6 of 6' in out() and '2 slices' in out() and 'complete' in pg.inner_text('#checkState'); shot('demo')
    for ex, word in [('liver-3t-floor', 'Not graded'), ('liver-3t-vessel', 'Not graded'), ('heart-3t-motion', 'Not graded'), ('invalid', 'Indeterminate'), ('heart-3t-normal', 'Normal'), ('heart-3t-overload', 'Iron overload'), ('heart-3t-severe', 'Severe iron overload'), ('heart-15t-normal', 'Normal'), ('heart-15t-overload', 'Iron overload'), ('heart-15t-severe', 'Severe iron overload'), ('liver-15t-normal', 'Normal'), ('liver-15t-mild', 'Mild overload'), ('liver-15t-moderate', 'Moderate overload'), ('liver-15t-severe', 'Severe overload'), ('liver-3t-normal', 'Normal'), ('liver-3t-borderline', 'Borderline'), ('liver-3t-moderate', 'Moderate overload')]:
        pg.select_option('#example', ex); assert word in pg.inner_text('#out .head .grade') + pg.inner_text('#out .status'), (ex, out()[:300]); assert 'Simulated data' in out()
        for k in ['clinical', 'technical']: pg.click(f'[data-x={k}]'); rr = pg.inner_text('#report'); assert 'Simulated data — educational purposes only' in rr and pg.locator('#report .wm').count() == 1 and 'not a patient' in rr, ex; pg.click('#repBack')
        if ex.startswith('heart'): pg.click('[data-x=technical]'); assert 'muscle on' not in pg.inner_text('#report').lower() and 'Muscle signal' not in pg.inner_text('#report'); pg.click('#repBack')
        if ex == 'liver-3t-floor': shot('refused'); pg.click('[data-x=clinical]'); r = pg.inner_text('#report'); assert 'Indeterminate' in r and 'Not reported' in r and 'must not be read as normal' in r; shot('clinical-refused'); pg.click('#repBack')
    with pg.expect_download() as d: pg.click('[data-x=csv]')
    assert d.value.suggested_filename.startswith('SIMULATED-'); d.value.save_as('/tmp/sim.csv'); assert 'SIMULATED DATA' in open('/tmp/sim.csv', encoding='utf-8').read()
    real(); assert cells() == '' and pg.locator('#checks input:checked').count() == 0 and pg.locator('#mu-0').count() == 0 and pg.locator('input[name=organ]:checked').count() == 0 and val('field') == '' and val('label') == '' and 'Simulated' not in out() and 'Your results' in out(); pg.click('#undo'); assert val('s-0-0') == '555' and val('label') == 'REAL-1' and pg.is_checked('#src-real'); assert pg.is_disabled('#undo') or 'Simulated' not in out()
    while pg.is_enabled('#undo'): pg.click('#undo'); assert pg.is_checked('#src-real') and 'Simulated' not in out()
    # templates and formatting examples
    clr(); assert val('field') == ''
    root = pathlib.Path(__file__).resolve().parents[1]
    for f in ['Heart_ROI_Template', 'Liver_ROI_Template', 'Liver_Multislice_ROI_Template']:
        for x in ['.csv', '.xlsx']: pg.set_input_files('#file', str(root / 'templates' / (f + x))); pg.wait_for_timeout(200); assert 'No rows with an echo time' in pg.inner_text('#ioMsg') and cells() == '', (f, x, pg.inner_text('#ioMsg'))
    # same numbers typed, pasted, from CSV and from Excel give the same result; organ and field set first are kept on a first import
    import math, openpyxl; TE = [round(1.2 + .93 * i, 2) for i in range(16)]; RO = [[round(S * math.exp(-t / T) + 3 * ((i * 7 + k * 3) % 5 - 2) / 10, 1) for i, t in enumerate(TE)] for k, (S, T) in enumerate([(1200, 12.5), (1300, 13), (1100, 12.2)])]
    tab = [['TE (ms)', 'S8 A', 'S8 B', 'S9 A']] + [[t] + [q[i] for q in RO] for i, t in enumerate(TE)]; open('/tmp/in.csv', 'w').write('\n'.join(','.join(map(str, q)) for q in tab)); wb = openpyxl.load_workbook(root / 'templates/Liver_Multislice_ROI_Template.xlsx'); ws = wb.active; [ws.cell(a + 1, b + 1, v) for a, q in enumerate(tab) for b, v in enumerate(q)]; [ws.cell(1, c).__setattr__('value', None) for c in (5, 6, 7)]; wb.save('/tmp/in.xlsx'); got = []
    for how in ['type', 'paste', 'csv', 'xlsx']:
        clr(); pg.select_option('#field', '3')
        if how == 'type':
            pg.fill('#nE', '16'); pg.press('#nE', 'Tab'); [pg.fill(f'#te-{i}', str(t)) for i, t in enumerate(TE)]; [pg.fill(f'#s-{i}-{k}', str(v)) for k, q in enumerate(RO) for i, v in enumerate(q)]; [pg.fill(f'#sl-{k}', z) for k, z in enumerate('889')]; pg.fill('#id-2', 'A'); pg.press('#id-2', 'Tab')
        elif how == 'paste': pg.click('#showpaste'); pg.fill('#paste', '\n'.join('\t'.join(map(str, q)) for q in tab)); pg.click('#dopaste')
        else: pg.set_input_files('#file', '/tmp/in.' + how); pg.wait_for_timeout(250)
        assert val('field') == '3', how; pg.fill('#mu-0', '900'); assert '2 slices' in pg.inner_text('#sum') and '16 echoes' in pg.inner_text('#sum') and '3 ROIs' in pg.inner_text('#sum') and '1.2 to 15.15' in pg.inner_text('#sum'), pg.inner_text('#sum')
        for q0 in pg.eval_on_selector_all('#checks input[value=yes]', 'a=>a.map(x=>x.name)'): pg.check(f'input[name="{q0}"][value="yes"]', force=True)
        pg.check('#setup'); assert 'slice 9' in out() and pg.is_disabled('[data-x=clinical]'), 'muscle needed for each slice'; pg.fill('#mu-1', '900'); assert 'Normal' in pg.inner_text('#out .grade'); got.append(pg.evaluate('JSON.stringify([IronApp.last().T2,IronApp.last().R2,IronApp.last().conc,IronApp.last().qc])'))
    assert len(set(got)) == 1, got; pg.click('[data-ranges]'); assert 'derived' in pg.inner_text('.rng') and 'published' in pg.inner_text('.rng'); pg.click('[data-ranges]')
    # a second import is a new study: field strength is asked again
    pg.set_input_files('#file', '/tmp/in.csv'); pg.wait_for_timeout(250); assert val('field') == '' and pg.locator('#checks input:checked').count() == 0
    # bad entries are named, never dropped in silence; old .xls is refused
    clr(); pg.click('#showpaste') if pg.is_hidden('#paste') else 0; pg.fill('#paste', 'TE,A\n1,800\n2,n/a\n3,0\n3,450\n5,-4\n6,250\n7,200'); pg.click('#dopaste'); assert 'not a number' in pg.inner_text('#ioMsg') and all(w in pg.inner_text('#sum') for w in ['Signal missing (echo 2)', 'Zero or negative signal (echo 3, 5)', 'Repeated echo time (echo 4)']), pg.inner_text('#sum') + pg.inner_text('#ioMsg'); shot('problems')
    open('/tmp/old.xls', 'w').write('x'); pg.set_input_files('#file', '/tmp/old.xls'); pg.wait_for_timeout(100); assert '.xlsx' in pg.inner_text('#ioMsg')
    # slices and echoes can be added and removed; info buttons and reference panel work
    clr(); pg.click('#addS'); assert pg.locator('#grid [data-nm=id]').count() == 6 and pg.locator('#checks [data-mu]').count() == 2; pg.click('#delS'); assert pg.locator('#grid [data-nm=id]').count() == 3; pg.fill('#nE', '24'); pg.press('#nE', 'Tab'); assert pg.locator('#grid tbody tr').count() == 24; pg.click('#delE'); assert val('nE') == '23'
    pg.select_option('#field', '3'); pg.click('#eqvRow .i'); assert 'magnetic field strength' in pg.inner_text('#tip') and not pg.is_checked('#eqv'); pg.keyboard.press('Escape'); assert pg.is_hidden('#tip')
    clr()
    # pasted data: field and image check are asked again; no grade before both
    pg.click('#showpaste') if pg.is_hidden('#paste') else 0; pg.fill('#paste', 'TE\tS8 A\tS8 B\n1ms,800,790\n2ms,600,592\n3ms,450,444\n4ms,338,333\n5ms,254,249\n6ms,190,187'.replace('\t', ',')); pg.click('#dopaste'); assert 'Choose organ and field strength' in out() or 'Confirm organ' in out(); assert pg.input_value('#sl-0') == '8' and pg.input_value('#id-1') == 'B'
    pg.select_option('#field', '1.5'); assert pend() and pg.is_disabled('[data-x=clinical]'); shot('pending'); answer(); assert not pend(), out()[:300]
    pg.check('input[name="q-visible"][value="no"]', force=True); assert 'Indeterminate' in out(); pg.check('input[name="q-visible"][value="yes"]', force=True)
    # duplicate ROI must be settled
    for i, v in enumerate([800, 600, 450, 338, 254, 190]): pg.fill(f'#s-{i}-1', str(v))
    assert pend(); answer(); assert 'identical values' in out() and 'Indeterminate' in out(); shot('duplicate'); pg.click('[data-v=dup]'); assert '1 of 2' in out(); pg.click('[data-v=distinct]'); assert '2 of 2' in out()
    # leave an echo out, undo; leave a ROI out with a reason
    pg.locator('[data-pt="1-5"]').click(force=True); assert pg.evaluate('IronApp.state().rois[1].excl.length') == 1; pg.click('#undo'); assert pg.evaluate('IronApp.state().rois[1].excl.length') == 0
    answer(); pg.uncheck('#on-1'); assert 'without a reason' in out(); pg.fill('#why-1', 'vessel'); assert 'vessel' in out() and 'without a reason' not in out(); pg.check('#on-1')
    # lost liver signal: far below muscle blocks the grade
    pg.fill('#mu-0', '9000'); assert 'of muscle' in out() and 'Indeterminate' in out(); pg.fill('#mu-0', ''); assert 'Enter the muscle signal' in out() or 'Muscle signal was not entered' in out(); pg.fill('#mu-0', '700')
    # methods
    for m in ['all', 'truncated', 'loglin', 'logtrunc', 'manual', 'manuallog', 'offset', 'noise', 'truncation', 'auto']: pg.evaluate(f"document.querySelector('#settings').open=true"); pg.select_option('#method', m); assert 'mg Fe/g' in out(), m
    # hostile text must stay text
    pg.fill('#id-0', '<img/x>'); pg.fill('#te-0', '<img src=x onerror=alert(1)>'); pg.fill('#label', '<b>x</b>'); assert pg.locator('#checks .check b b').count() == 0; assert pg.locator('#out img').count() == 0; (answer(), pg.click('[data-x=technical]')); assert pg.locator('#report img').count() == 0 and '<b>x</b>' in pg.inner_text('#report'); pg.click('#repBack')
    # ---- second review: undo, changed data, removed ROIs, stale reports ----
    mk = lambda T, te=[1.2 + i for i in range(12)], S=1000: '\n'.join(['TE,S1 A'] + [f'{x:.2f},{S * __import__("math").exp(-x / T):.1f}' for x in te])
    def paste(txt, field):
        if not pg.locator('input[name=organ]:checked').count(): pg.check('#organ-liver', force=True)
        if pg.is_hidden('#paste'): pg.click('#showpaste')
        pg.fill('#paste', txt); pg.click('#dopaste'); pg.select_option('#field', field)
    paste(mk(9.5), '1.5'); answer(); assert 'Mild' in out(), out()[:200]; paste(mk(25), '3'); pg.click('#undo'); assert pg.input_value('#field') == '1.5' and pend(), 'undo must restore the field and clear answers'
    answer(); assert 'Mild' in out(); paste(mk(20), '3'); pg.check('#organ-heart', force=True); pg.select_option('#field', '1.5'); pg.click('#undo'); assert pg.is_checked('#organ-liver') and pend()
    answer(); pg.fill('#s-0-0', '777'); assert pend() or 'Indeterminate' in out(); assert pg.locator('#checks input:checked').count() == 0 and pg.evaluate("document.activeElement.id") == 's-0-0'
    paste(mk(20), '1.5'); answer(); pg.click('[data-x=clinical]'); assert 'within the normal reference range' in pg.inner_text('#report'); pg.click('#repBack'); pg.fill('#mu-0', '9000'); pg.goto(base + '#report'); assert pg.is_visible('#v-calculator') and pg.inner_text('#report') == '', 'stale report'
    two = 'TE,S1 A,S1 B\n' + '\n'.join(f'{1.2 + i:.1f},{1000 * 2.718281828 ** (-(1.2 + i) / 20):.1f},{(( 1000 * 2.718281828 ** (-(1.2 + i) / 1.2)) ** 2 + 900) ** .5:.1f}' for i in range(12)); paste(two, '1.5'); answer(); assert 'Indeterminate' in out(); pg.click('#delR'); answer(); assert 'measured and then removed' in out() and 'Indeterminate' in out(), out()[:500]; (answer(), pg.click('[data-x=technical]')); assert 'measured and then removed' in pg.inner_text('#report'); pg.click('#repBack')
    paste(mk(20), '1.5'); answer(); pg.click('#addS'); assert pend(); [pg.fill(f'#s-{i}-1', str(700 - 30 * i)) for i in range(12)]; assert pg.locator('#mu-1').count() == 1 and pg.evaluate('document.activeElement.id') == 's-11-1'; pg.click('#undo'); pg.click('#undo'); answer(); pg.check('input[name="q-motion"][value="no"]', force=True); pg.click('[data-x=clinical]'); assert 'Motion, ghosting' in pg.inner_text('#report'); assert 'Simulated' not in pg.inner_text('#report'); pg.click('#repBack')
    # third review: emptied or removed ROIs, wrong labels, details of the previous patient
    paste(two, '1.5'); answer(); [pg.fill(f'#s-{i}-1', '') for i in range(12)]; pg.press('#s-11-1', 'Tab'); answer(); assert 'measured and then removed' in out() and 'Indeterminate' in out(), out()[:400]; pg.click('#delR'); answer(); assert 'measured and then removed' in out()
    paste(two, '1.5'); answer(); pg.check('#organ-heart', force=True); pg.click('#delR'); pg.check('#organ-liver', force=True); answer(); assert 'measured and then removed' in out()
    pg.fill('#label', 'PT-A'); paste(mk(20), '1.5'); assert pg.input_value('#label') == ''; pg.fill('#label', 'PT-B'); pg.click('#undo'); assert pg.input_value('#label') == 'PT-A', pg.input_value('#label')
    clr(); pg.select_option('#field', '1.5'); pg.check('#mode-map', force=True); pg.select_option('#dkind', 'R2'); pg.select_option('#mapKind', 'corrected'); pg.fill('#mgrid [data-m=value][data-k="0"]', '80'); pg.click('#mAdd'); pg.fill('#mgrid [data-m=value][data-k="1"]', '700'); pg.press('#mgrid [data-m=value][data-k="1"]', 'Tab'); answer(); pg.click('[data-x=clinical]'); assert 'Simulated' not in pg.inner_text('#report'); pg.click('#repBack'); pg.fill('#mgrid [data-m=value][data-k="1"]', ''); pg.press('#mgrid [data-m=value][data-k="1"]', 'Tab'); pg.click('#mDel'); answer(); assert 'measured and then removed' in out() and 'Indeterminate' in out()
    pg.check('#mode-signal', force=True); clr(); paste(mk(20), '1.5'); open('/tmp/add.csv', 'w').write(mk(9)); n0 = pg.evaluate('IronApp.state().rois.length')
    with pg.expect_file_chooser() as fc: pg.click('#openSlice')
    fc.value.set_files('/tmp/add.csv'); pg.wait_for_timeout(200); assert 'Added 1 ROIs' in pg.inner_text('#ioMsg') or 'Added' in pg.inner_text('#ioMsg'); assert pg.evaluate('IronApp.state().rois.length') == n0 + 1; paste(mk(20), '1.5'); assert pg.evaluate('IronApp.state().map.length') == 1
    # empty columns are not failed ROIs; a chart point still maps to its own column
    clr(); pg.select_option('#field', '1.5'); [(pg.fill(f'#te-{i}', str(1.2 + i)), pg.fill(f'#s-{i}-1', f'{1000 * 2.718281828 ** (-(1.2 + i) / 20):.1f}')) for i in range(8)]; answer(); assert 'Normal' in pg.inner_text('#out .grade') and '1 of 1' in out(), out()[:500]; pg.locator('[data-pt="1-7"]').click(force=True); assert pg.evaluate('IronApp.state().rois[1].excl.length') == 1; pg.click('#undo')
    # map values with a study code, then a new signal import: the code must not carry over
    clr(); pg.check('#mode-map', force=True); pg.select_option('#dkind', 'R2'); pg.fill('#mgrid [data-m=value][data-k="0"]', '45'); pg.fill('#label', 'MAP-A'); pg.check('#mode-signal', force=True); paste(mk(20), '1.5'); assert val('label') == ''
    # fourth review: a column pasted over old signals must not keep muscle value or study code; settings reset with new data
    paste(mk(20), '1.5'); answer(); pg.fill('#label', 'PT-A'); assert 'Normal' in out(); pg.evaluate("document.querySelector('#settings').open=true"); pg.select_option('#method', 'loglin')
    col = '\n'.join(f'{900 * 2.718281828 ** (-(1.2 + i) / 9):.1f}' for i in range(12)); pg.evaluate("t=>{const d=new DataTransfer();d.setData('text',t);document.querySelector('#s-0-0').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}", col)
    assert pg.input_value('#mu-0') == '' and pg.input_value('#label') == '' and pend(), (pg.input_value('#mu-0'), pg.input_value('#label')); assert pg.input_value('#s-1-0') != '' ; paste(mk(20), '1.5'); assert pg.input_value('#method') == 'auto'
    clr(); pg.fill('#label', 'PT-C'); paste(mk(20), '1.5'); assert pg.input_value('#label') == 'PT-C'; pg.fill('#s-3-0', '830'); assert pg.input_value('#label') == 'PT-C'
    # a study code is cleared with its data, or stated beside the report button before anything is generated
    why = lambda: pg.inner_text('#why')
    conf = lambda: pg.inner_text('#confBox')
    pg.goto(base + '#calculator'); pg.reload(); opened(); pg.check('#organ-liver', force=True); pg.select_option('#field', '1.5'); pg.evaluate("t=>{const d=new DataTransfer();d.setData('text',t);document.querySelector('#s-0-0').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}", col); pg.fill('#label', 'CODE-A'); assert 'CODE-A' not in conf(); answer(); paste(mk(20), '1.5'); assert not pg.is_checked('#setup') and pg.input_value('#label') == ''
    paste(mk(20), '1.5'); pg.check('#mode-map', force=True); pg.select_option('#dkind', 'R2'); pg.fill('#mgrid [data-m=value][data-k="0"]', '45'); pg.fill('#label', 'CODE-A'); pg.select_option('#mapKind', 'corrected'); answer(); assert 'Normal' in out(); pg.fill('#mgrid [data-m=value][data-k="0"]', '600'); assert not pg.is_checked('#setup') and pend(); answer(); assert val('label') == ''; pg.check('#mode-signal', force=True); paste(mk(9), '1.5'); assert not pg.is_checked('#setup') and pg.input_value('#label') == ''
    paste(mk(20), '1.5'); pg.fill('#label', 'CODE-A'); answer(); pg.evaluate("t=>{const d=new DataTransfer();d.setData('text',t);document.querySelector('#s-0-0').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}", col); pg.fill('#label', 'CODE-B'); pg.click('#undo'); assert pg.input_value('#label') == 'CODE-A', pg.input_value('#label')
    answer(); assert 'Normal' in out(); pg.fill('#label', 'CODE-X'); assert 'CODE-X' in why() and pg.is_checked('#setup')
    sev = 'TE,S1 A\n' + '\n'.join(f'{1.2 + i:.1f},{((1000 * 2.718281828 ** (-(1.2 + i) / 1.1)) ** 2 + 1600) ** .5:.1f}' for i in range(12)); paste(mk(20), '1.5'); pg.fill('#label', 'CODE-A'); answer(); paste(sev, '1.5'); assert pend() and pg.is_disabled('[data-x=clinical]'); answer(); assert 'Indeterminate' in out() and pg.is_enabled('[data-x=clinical]')
    # ---- review of 3.2 ----
    # C1: a map unit has no default, and the heart asks to confirm it; M1: an unreadable value blocks
    clr(); pg.check('#organ-heart', force=True); pg.check('#mode-map', force=True); pg.select_option('#field', '1.5'); assert pg.evaluate("document.querySelector('#dkind').value") == '' and pg.is_disabled('#mgrid [data-m=value][data-k="0"]') and pg.is_disabled('#mAdd') and pg.is_disabled('#mDel') and pg.is_visible('#unitNote') and pg.is_disabled('[data-x=clinical]')
    pg.select_option('#dkind', 'T2'); pg.fill('#mgrid [data-m=value][data-k="0"]', '17'); answer(); assert 'Iron overload' in pg.inner_text('#out .grade') and pg.locator('input[name="q-unit"]').count() == 3; pg.select_option('#dkind', 'R2'); assert pg.locator('#checks input:checked').count() == 0; answer(); assert 'long for heart muscle' in out(); pg.check('input[name="q-unit"][value="unsure"]', force=True); assert 'Indeterminate' in out(); pg.fill('#mgrid [data-m=value][data-k="0"]', '8'); answer(); assert 'Indeterminate' in out() and 'not possible' in out()
    pg.select_option('#dkind', 'T2'); pg.fill('#mgrid [data-m=value][data-k="0"]', '30'); pg.click('#mAdd')
    for bad in ['5.o', '0', '1,005']: pg.fill('#mgrid [data-m=value][data-k="1"]', bad); answer(); assert 'Indeterminate' in out() and 'no valid value' in out(), bad
    mclr(); pg.check('#organ-liver', force=True); pg.check('#mode-signal', force=True)
    # N1: map unit is asked again for another organ, and nothing can be removed until it is chosen; Undo works in map mode
    pg.check('#mode-map', force=True); pg.select_option('#field', '1.5'); pg.select_option('#dkind', 'R2'); pg.select_option('#mapKind', 'corrected'); pg.fill('#mgrid [data-m=value][data-k="0"]', '80'); pg.click('#mAdd'); pg.fill('#mgrid [data-m=value][data-k="1"]', '700'); pg.check('#organ-heart', force=True); assert pg.evaluate("document.querySelector('#dkind').value") == '' and pg.is_disabled('#mDel') and 'Choose the unit' in out(); pg.check('#organ-liver', force=True); assert pg.is_disabled('#mDel'); pg.select_option('#dkind', 'R2'); pg.click('#mDel'); answer(); assert 'measured and then removed' in out() and 'Indeterminate' in out()
    mclr(); pg.click('#mUndo'); assert pg.input_value('#mgrid [data-m=value][data-k="0"]') == '80'; mclr(); pg.check('#mode-signal', force=True)
    # Undo cannot erase a measured high-iron ROI, in map or signal mode; the heart gets one signal column even when map values exist
    pg.check('#mode-map', force=True); pg.select_option('#field', '1.5'); pg.select_option('#dkind', 'R2'); pg.select_option('#mapKind', 'corrected'); pg.fill('#mgrid [data-m=value][data-k="0"]', '80'); pg.click('#mAdd'); pg.fill('#mgrid [data-m=value][data-k="1"]', '700'); pg.press('#mgrid [data-m=value][data-k="1"]', 'Tab'); pg.click('#mUndo'); answer(); assert 'measured and then removed' in out() and 'Indeterminate' in out(); pg.check('#organ-heart', force=True); assert pg.locator('#grid [data-nm=id]').count() == 1; mclr(); pg.check('#organ-liver', force=True); pg.check('#mode-signal', force=True)
    paste(mk(20), '1.5'); pg.click('#addR'); [pg.fill(f'#s-{i}-1', f'{((1000 * 2.718281828 ** (-(1.2 + i) / 1.2)) ** 2 + 900) ** .5:.1f}') for i in range(12)]; pg.press('#s-11-1', 'Tab'); [pg.click('#undo') for _ in range(13)]; assert pg.evaluate('IronApp.state().rois.filter(x=>x.s.some(v=>v)).length') == 1; answer(); assert 'measured and then removed' in out() and 'Indeterminate' in out(); clr()
    # N2: a described ROI is kept; a skipped column is stated in the result, report and export
    dec = lambda T: [1000 * 2.718281828 ** (-(1.2 + i) / T) for i in range(12)]; csvt = lambda H, C: ','.join(['TE'] + H) + '\n' + '\n'.join(f'{1.2 + i:.1f},' + ','.join(f'{c[i]:.1f}' for c in C) for i in range(12)); paste(csvt(['A', 'B', 'Lateral (no vessel)'], [dec(20), dec(21), dec(3)]), '1.5'); assert pg.locator('#grid [data-nm=id]').count() == 3; answer(); assert 'mentions other tissue' in pg.inner_text('#out')
    paste(csvt(['A', 'B', 'Spleen'], [dec(20), dec(21), dec(3)]), '1.5'); answer(); assert '"Spleen" was not used' in pg.inner_text('#out'); pg.click('[data-x=clinical]'); assert '"Spleen" was not used' in pg.inner_text('#report'); pg.click('#repBack'); clr()
    # M2: an ROI removed before field or organ is settled stays on record
    pg.click('#showpaste') if pg.is_hidden('#paste') else 0; pg.fill('#paste', two); pg.click('#dopaste'); assert val('field') == ''; pg.click('#delR'); pg.select_option('#field', '1.5'); answer(); assert 'measured and then removed' in out() and 'Indeterminate' in out()
    clr(); pg.check('#organ-heart', force=True); pg.select_option('#field', '1.5'); pg.click('#showpaste') if pg.is_hidden('#paste') else 0; pg.fill('#paste', two); pg.click('#dopaste'); pg.click('#delR'); pg.check('#organ-liver', force=True); answer(); assert 'measured and then removed' in out() and 'Indeterminate' in out()
    # M4: a muscle column is never a liver ROI
    clr(); paste('TE,A,B,Muscle\n' + '\n'.join(f'{1.2 + i:.1f},{1000 * 2.718281828 ** (-(1.2 + i) / 9):.1f},{980 * 2.718281828 ** (-(1.2 + i) / 9.2):.1f},{800 * 2.718281828 ** (-(1.2 + i) / 28):.1f}' for i in range(12)), '1.5'); assert pg.locator('#grid [data-nm=id]').count() == 2 and '"Muscle" was not used as an ROI' in pg.inner_text('#sum') and '766' in pg.inner_text('#sum')
    # M5: Back after leaving the page: controls and data agree
    pg.fill('#label', 'BACK-A'); pg.goto('about:blank'); pg.go_back(); pg.wait_for_timeout(300)
    def agree(): s = pg.evaluate("({d:IronApp.state().demo,src:document.querySelector('#src-demo').checked,box:document.querySelector('#demoBox').hidden})"); assert s['d'] == s['src'] == (not s['box']), s; assert ('[field strength]' in conf()) == (val('field') == '') and ('[organ]' in conf()) == (pg.locator('input[name=organ]:checked').count() == 0)
    agree(); demo('liver-3t-normal'); pg.goto('about:blank'); pg.go_back(); pg.wait_for_timeout(300); agree(); opened()
    # M6: simulated exports cannot return as measurements
    demo('liver-3t-normal')
    for k in ['xlsx', 'csv']:
        with pg.expect_download() as d: pg.click(f'[data-x={k}]')
        d.value.save_as(f'/tmp/simback.{k}')
    real()
    for k in ['xlsx', 'csv']: pg.set_input_files('#file', f'/tmp/simback.{k}'); pg.wait_for_timeout(250); assert 'simulated data' in pg.inner_text('#ioMsg') and cells() == '', k
    wb = openpyxl.load_workbook('/tmp/simback.xlsx'); [wb.remove(wb[n]) for n in ['Result', 'ROIs']]; wb.save('/tmp/simback2.xlsx'); pg.set_input_files('#file', '/tmp/simback2.xlsx'); pg.wait_for_timeout(250); assert 'simulated data' in pg.inner_text('#ioMsg') and cells() == ''
    # minor: slow file during a switch, details restored, 70 samples do not lose real data, oversized paste, muscle typo, keyboard exclusion, screenshots
    paste(mk(20), '1.5'); pg.fill('#label', 'KEEP'); pg.fill('#scanner', 'Philips'); pg.check('#src-demo', force=True); [pg.select_option('#example', e) for e in ['liver-3t-normal', 'heart-3t-normal'] * 35]; [pg.locator('[data-pt="0-3"]').click(force=True) for _ in range(66)]; real(); pg.click('#undo'); assert val('label') == 'KEEP' and val('scanner') == 'Philips' and cells() != ''
    pg.evaluate("()=>{const f=File.prototype.text;File.prototype.text=function(){return new Promise(r=>setTimeout(()=>r(f.call(this)),500))}}"); open('/tmp/slow.csv', 'w').write(mk(9)); pg.set_input_files('#file', '/tmp/slow.csv'); pg.check('#src-demo', force=True); pg.wait_for_timeout(800); assert cells() == '' and pg.evaluate('IronApp.state().demo'); real(); clr()
    pg.evaluate("t=>{const d=new DataTransfer();d.setData('text',t);document.querySelector('#s-0-0').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}", '\n'.join(str(900 - i) for i in range(50))); assert '10 pasted cells did not fit' in pg.inner_text('#sum'); clr()
    paste(mk(20), '1.5'); pg.fill('#mu-0', '1,200'); assert 'Not a valid number' in pg.inner_text('#muErr'); pg.fill('#mu-0', '700'); assert pg.inner_text('#muErr') == ''; pg.focus('#s-3-0'); pg.keyboard.press('x'); assert pg.evaluate('IronApp.state().rois[0].excl.length') == 1; pg.keyboard.press('x'); assert pg.evaluate('IronApp.state().rois[0].excl.length') == 0
    pg.fill('#label', ''); from PIL import Image; Image.new('RGB', (90, 50), 'teal').save('/tmp/shot.png'); pg.set_input_files('#imgs', '/tmp/shot.png'); pg.wait_for_timeout(300); assert pg.locator('#thumbs img').count() == 1; pg.evaluate("t=>{const d=new DataTransfer();d.setData('text',t);document.querySelector('#s-0-0').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}", col); assert pg.locator('#thumbs img').count() == 0
    # rounding never crosses a limit
    clr(); pg.check('#organ-heart', force=True); pg.check('#mode-map', force=True); pg.select_option('#field', '1.5'); pg.select_option('#dkind', 'T2')
    for v, w in [('9.97', 'Severe'), ('20.04', 'Normal'), ('9.997', 'Severe')]: pg.fill('#mgrid [data-m=value][data-k="0"]', v); answer(); assert w in pg.inner_text('#out .grade') and v in pg.inner_text('#out .big'), (v, pg.inner_text('#out .big')); pg.click('[data-x=clinical]'); assert v in pg.inner_text('#report'); pg.click('#repBack')
    mclr(); pg.check('#organ-liver', force=True); pg.check('#mode-signal', force=True)
    # round 4: with one or two map values, another patient's numbers clear code, date and screenshots; a normal entry does not
    for organ, unit, first, second in [('heart', 'T2', ['30'], ['8']), ('liver', 'R2', ['400', '420'], ['45', '48'])]:
        pg.check(f'#organ-{organ}', force=True); pg.check('#mode-map', force=True); pg.select_option('#field', '1.5'); pg.select_option('#dkind', unit); pg.fill('#label', 'PT-A'); pg.fill('#edate', '2026-12-24')
        for k, v in enumerate(first):
            if k: pg.click('#mAdd')
            c = f'#mgrid [data-m=value][data-k="{k}"]'; pg.click(c); pg.keyboard.type(v); pg.press(c, 'Tab')
        assert val('label') == 'PT-A', 'typing a value must not clear the code'; pg.set_input_files('#imgs', '/tmp/shot.png'); pg.wait_for_timeout(300); answer(); assert 'PT-A' in why() and '1 screenshot' in why()
        for k, v in enumerate(second): c = f'#mgrid [data-m=value][data-k="{k}"]'; pg.fill(c, v); pg.press(c, 'Tab')
        assert val('label') == '' and val('edate') == '' and pg.locator('#thumbs img').count() == 0, organ; mclr()
    pg.check('#mode-signal', force=True); paste(mk(20), '1.5'); pg.fill('#label', 'PT-A'); pg.check('#mode-map', force=True); assert val('label') == ''; pg.check('#mode-signal', force=True)
    # reports and exports on the two-slice example, with and without the 1.5 T equivalent
    clr(); ex = pg.evaluate("(()=>{const x=IronData.EXAMPLES.find(e=>e.id==='liver-3t-slices');return 'TE,'+x.names.join(',')+'\\n'+x.te.map((t,i)=>t+','+x.rois.map(r=>r[i]).join(',')).join('\\n')})()"); paste(ex, '3'); pg.fill('#label', 'DEMO-01'); answer()
    pg.fill('#label', 'DEMO-01'); pg.fill('#edate', '2026-12-24'); pg.check('#setup'); assert '2026-12-24' in why(); pg.fill('#seq', 'Multi-echo GRE'); pg.click('[data-x=clinical]'); r = pg.inner_text('#report'); assert 'Simulated' not in r and 'Equivalent 1.5 T values' not in r and 'Mild' in r and 'in two slices' in r and '(3 T)' in r and '24 December 2026' in r and '<1.8' in r, r; shot('clinical')
    if shots: pg.pdf(path=f'{shots}/clinical.pdf', format='A4', print_background=True)
    pg.click('#repBack'); pg.check('#eqv'); pg.click('[data-x=clinical]'); assert 'mathematically converted estimate, not measured' in pg.inner_text('#report'); pg.click('#repBack'); from PIL import Image; Image.new('RGB', (900, 500), 'teal').save('/tmp/shot.png'); pg.set_input_files('#imgs', ['/tmp/shot.png', '/tmp/shot.png']); pg.wait_for_timeout(400); assert pg.locator('#thumbs img').count() == 2 ; (answer(), pg.click('[data-x=technical]')); assert pg.locator('#report .shots img').count() == 2 and pg.locator('#report .wm').count() == 0; r = pg.inner_text('#report'); assert all(w in r for w in ['Technique', 'Detailed quantitative analysis', 'Each slice', 'Fitting methods compared', 'Calibrations compared', 'References', 'Image quality checks']); shot('technical')
    # the notice is on every printed page of both reports
    from pypdf import PdfReader
    for f in ['tech', 'short']:
        if f == 'short': pg.click('#repBack'); pg.click('[data-x=clinical]')
        pg.pdf(path=f'/tmp/foot_{f}.pdf', format='A4', print_background=False, margin=dict(top='12mm', bottom='12mm', left='14mm', right='14mm')); P = [' '.join(x.extract_text().split()) for x in PdfReader(f'/tmp/foot_{f}.pdf').pages]; assert all('Results require independent professional verification.' in x for x in P), (f, [x[-200:] for x in P]); assert f == 'tech' or len(P) == 1, len(P); print(f, len(P), 'page(s), notice on each')
    pg.click('#repBack'); pg.click('[data-x=technical]')
    if shots: pg.pdf(path=f'{shots}/technical.pdf', format='A4', print_background=True)
    with pg.expect_download() as d: pg.click('#repSave')
    assert d.value.suggested_filename == 'MRI-liver-iron-2026-12-24-technical-report.html'; pg.click('#repBack')
    for k, ext in [('xlsx', '.xlsx'), ('csv', '.csv')]:
        with pg.expect_download() as d: pg.click(f'[data-x={k}]')
        assert d.value.suggested_filename.endswith(ext); f = f'/tmp/export{ext}'; d.value.save_as(f)
    pg.set_input_files('#file', '/tmp/export.xlsx'); pg.wait_for_timeout(300); print('xlsx reimport:', pg.inner_text('#ioMsg'))
    # map workflow
    pg.check('#mode-map', force=True); pg.select_option('#field', '3'); pg.select_option('#dkind', 'R2'); pg.fill('#mgrid [data-m=value][data-k="0"]', '400'); assert pend(); pg.select_option('#mapKind', 'corrected'); assert pg.input_value('#cal') == 'hernando30'; answer(); assert '5.4' in out() and 'Mild' in out(), out()[:300]; pg.click('#mAdd'); pg.fill('#mgrid [data-m=value][data-k="1"]', '430'); assert pend(); answer(); shot('map'); pg.select_option('#mapKind', 'unknown'); assert pg.input_value('#cal') == 'garbowski'; (answer(), pg.click('[data-x=technical]')); pg.click('#repBack')
    pg.check('#organ-heart', force=True); pg.select_option('#dkind', 'T2'); pg.fill('#mgrid [data-m=value][data-k="0"]', '8'); pg.fill('#mgrid [data-m=value][data-k="1"]', '8.2'); answer(); assert 'Iron overload' in out(); pg.click('[data-x=clinical]'); pg.click('#repBack'); pg.check('#organ-liver', force=True); pg.check('#mode-signal', force=True)
    for v in ['roi', 'acquisition', 'ranges', 'methods', 'validation', 'faq', 'about']: pg.goto(base + '#' + v); pg.wait_for_timeout(80); assert pg.is_visible('#v-' + v); shot(v)
    pg.set_viewport_size({'width': 375, 'height': 800}); pg.goto(base + '#calculator'); pg.reload()
    for v in ['calculator', 'roi', 'acquisition', 'ranges', 'methods', 'validation', 'about']:
        pg.goto(base + '#' + v); pg.wait_for_timeout(80); w = pg.evaluate('document.documentElement.scrollWidth'); assert w <= 376, (v, w)
        if v == 'calculator': shot('mobile')
    assert not errs, errs; assert not reqs, reqs; print('UI checks passed; no console errors, no outside requests')
