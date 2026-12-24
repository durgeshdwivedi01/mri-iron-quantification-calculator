"""Runs the same datasets through the workbook (LibreOffice) and the website engine, and compares.
Usage: python tests/excel_parity.py [extra_datasets.json]  (needs openpyxl, node, soffice)"""
import json, subprocess, sys, tempfile, pathlib, shutil, random, math
import openpyxl
root = pathlib.Path(__file__).resolve().parents[1]; rnd = random.Random(7); cases = []
def add(name, organ, field, te, rois, method='truncation', conv='storey', cal=None): cases.append(dict(name=name, organ=organ, field=field, te=te, rois=rois, method=method, conv=conv, cal=cal or ('garbowski' if organ == 'liver' else 'carpenter')))
for e in json.loads(subprocess.check_output(['node', '-e', "console.log(JSON.stringify(require('./assets/data.js').EXAMPLES.filter(x => x.rois.length <= 3)))"], cwd=root)): add('example ' + e['id'], e['organ'], e['field'], e['te'], e['rois'])
def sim(T, te, S0, sg): return [round(sum(math.hypot(S0 * math.exp(-t / T) + rnd.gauss(0, sg), rnd.gauss(0, sg)) for _ in range(30)) / 30, 2) for t in te]
for i in range(106):
    organ = 'liver' if i % 3 else 'heart'; field = rnd.choice([1.5, 3, 2.89]); n = rnd.choice([6, 8, 10, 12, 16, 20]); t1 = rnd.uniform(.7, 2); dt = rnd.uniform(.7, 2.3); te = [round(t1 + dt * k, 2) for k in range(n)]
    T = math.exp(rnd.uniform(math.log(.9 if organ == 'liver' else 3), math.log(30 if organ == 'liver' else 40))); sg = rnd.choice([3, 10, 30, 60]); m = rnd.choice(['truncation'] * 3 + ['all', 'loglinear'])
    add(f'random {i}', organ, field, te, [sim(T * rnd.uniform(.9, 1.1), te, 1000, sg) for _ in range(rnd.choice([1, 2, 3]))], m, rnd.choice(['storey', 'alam']), None if organ == 'heart' or rnd.random() < .6 else {1.5: 'hernando15', 3: 'hernando30', 2.89: 'hernando289'}[field])
if len(sys.argv) > 1: [add(**{k: c[k] for k in ('name', 'organ', 'field', 'te', 'rois')}) for c in json.load(open(sys.argv[1]))]
js = "const E=require('./assets/engine.js'),c=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(c.map(x=>{const r=E.analyze(x);return{qc:r.qc,R2:r.R2,conc:r.conc,grade:r.grade&&r.grade.name,ci:r.ciR2&&r.ciR2[1]-r.R2,n:r.rois.map(q=>q.n),codes:[...new Set(r.flags.filter(f=>f.level!='info').map(f=>f.code))]}})))"
web = json.loads(subprocess.run(['node', '-e', js], input=json.dumps(cases), capture_output=True, text=True, cwd=root, check=True).stdout)
tmp = pathlib.Path(tempfile.mkdtemp()); ONLY = {'model-dependence', 'fat-water'}  # website-only checks
for i, c in enumerate(cases):
    wb = openpyxl.load_workbook(root / 'MRI_Iron_Quantification_Calculator.xlsx'); ws = wb['Liver calculator' if c['organ'] == 'liver' else 'Cardiac calculator']
    ws['B6'] = c['field']; ws['B7'] = {'truncation': 'Truncated', 'all': 'All echoes', 'loglinear': 'Log-linear'}[c['method']]; ws['B8'] = 'Storey 2007' if c['conv'] == 'storey' else 'Alam 2016'
    if c['organ'] == 'liver': ws['B9'] = 'Garbowski 2014' if c['cal'] == 'garbowski' else 'Hernando 2023'
    for r in range(20):
        ws.cell(31 + r, 1).value = c['te'][r] if r < len(c['te']) else None
        for k in range(3): ws.cell(31 + r, 2 + k).value = c['rois'][k][r] if k < len(c['rois']) and r < len(c['te']) else None
    wb.save(tmp / f'c{i}.xlsx')
(tmp / 'o').mkdir(); subprocess.run(['soffice', '--headless', '--convert-to', 'xlsx', '--outdir', str(tmp / 'o')] + [str(tmp / f'c{i}.xlsx') for i in range(len(cases))], capture_output=True, check=True)
worst = 0; blanks = 0; bad = []; graded = 0
for i, (c, w) in enumerate(zip(cases, web)):
    ws = openpyxl.load_workbook(tmp / 'o' / f'c{i}.xlsx', data_only=True)['Liver calculator' if c['organ'] == 'liver' else 'Cardiac calculator']; R, conc, qc, g, h = (ws[a].value for a in ('G14', 'G18', 'G12', 'G13', 'G20')); n = [ws[a + '19'].value for a in 'BCD'][:len(c['rois'])]; q = {'Accep': 'acceptable', 'Cauti': 'caution', 'Unrel': 'unreliable', 'Passe': 'acceptable'}[qc[:5]]
    d = 0
    if w['R2'] and isinstance(R, (int, float)): d = max(abs(R / w['R2'] - 1), abs(conc / w['conc'] - 1), abs(h / w['ci'] - 1) if w['ci'] else 0); worst = max(worst, d)
    onlyweb = set(w['codes']) and set(w['codes']) <= ONLY
    # The workbook runs 16 iterations, the website up to 200. If only the workbook fails to converge it shows no value;
    # that is acceptable only when the website also calls the data unreliable.
    blank = bool(w['R2']) and not isinstance(R, (int, float)) and w['qc'] == q == 'unreliable'; blanks += blank
    ok = d < 1e-4 and (blank or bool(w['R2']) == isinstance(R, (int, float))) and (q == w['qc'] or (onlyweb and q == 'acceptable')) and (g if g != 'Not graded' else None) == w['grade']; graded += w['grade'] is not None
    if not ok: bad.append((c['name'], c['method'], d, R, w['R2'], q, w['qc'], g, w['grade'], n, w['n'], w['codes']))
print(json.dumps({'cases': len(cases), 'agree': len(cases) - len(bad), 'graded': graded, 'blank_in_workbook_but_unreliable_in_both': blanks, 'largest_relative_difference': worst})); [print('MISMATCH', b) for b in bad[:12]]; shutil.rmtree(tmp); sys.exit(bool(bad))
