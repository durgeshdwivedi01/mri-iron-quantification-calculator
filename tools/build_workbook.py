"""Builds the Excel workbook. No macros: nonlinear least squares runs as worksheet formulas.
Usage: python tools/build_workbook.py out.xlsx examples.json"""
import sys, json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, Protection
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.chart import ScatterChart, Reference, Series
out, exf = sys.argv[1:3]; EX = json.load(open(exf)); META = EX['meta']; ex = {e['id']: e for e in EX['examples']}
F = 'Arial'; DEEP = '12343B'; YEL = PatternFill('solid', fgColor='FFF9D6'); GRY = PatternFill('solid', fgColor='EEF2F3'); HEAD = PatternFill('solid', fgColor=DEEP)
thin = Side(style='thin', color='C9D2D6'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin); IT = 16; ROWS = 20
wb = Workbook(); wb.remove(wb.active)
def put(ws, a, v, b=False, sz=10, col='14181B', fill=None, nf=None, wrap=False, al=None, box=False, lock=True):
    c = ws[a]; c.value = v; c.font = Font(name=F, bold=b, size=sz, color=col); c.alignment = Alignment(wrap_text=wrap, vertical='top' if wrap else 'center', horizontal=al)
    if fill: c.fill = fill
    if nf: c.number_format = nf
    if box: c.border = BOX
    c.protection = Protection(locked=lock); return c
def title(ws, t, sub, w):
    ws.sheet_view.showGridLines = False
    for i, x in enumerate(w): ws.column_dimensions[L(i + 1)].width = x
    put(ws, 'A1', t, True, 16, DEEP); put(ws, 'A2', sub, sz=10, col='56626A'); ws.row_dimensions[1].height = 26
def table(ws, r, head, rows, wrap=True, h=None):
    for j, x in enumerate(head): put(ws, f'{L(j+1)}{r}', x, True, 10, 'FFFFFF', HEAD, wrap=True, box=True)
    for i, row in enumerate(rows):
        for j, x in enumerate(row): put(ws, f'{L(j+1)}{r+1+i}', x, wrap=wrap, box=True)
        if h: ws.row_dimensions[r + 1 + i].height = h if not callable(h) else h(row)
    return r + len(rows) + 1
def finish(ws, land=True):
    ws.protection.sheet = True; ws.protection.formatColumns = False; ws.protection.formatRows = False
    ws.page_setup.orientation = 'landscape' if land else 'portrait'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
names = ['Instructions', 'Liver calculator', 'Cardiac calculator', 'Multiple ROI analysis', 'Reference ranges', 'Calibration equations', 'Quality control criteria', 'Validation datasets', 'References', 'Version history', 'Engine liver', 'Engine heart']
S = {n: wb.create_sheet(n) for n in names}

# ---------------- calculator sheets ----------------
R0 = 31  # first echo row
def calc_sheet(name, organ, e):
    ws = S[name]; liver = organ == 'liver'; eng = 'Engine liver' if liver else 'Engine heart'
    title(ws, f"{'Liver' if liver else 'Cardiac'} iron calculator", 'Edit yellow cells only. The values shown at first are a synthetic example, not a patient.', [30, 16, 13, 13, 3, 36, 13, 11, 11, 3, 13, 13, 13, 13])
    put(ws, 'A4', 'Settings', True, 12); inp = lambda a, v: put(ws, a, v, col='0000FF', fill=YEL, box=True, lock=False, al='right')
    put(ws, 'A5', 'Label (avoid patient names)'); inp('B5', 'Synthetic example'); put(ws, 'A6', 'Scanner field (T)'); inp('B6', e['field']); put(ws, 'A7', 'Fitting method'); inp('B7', 'Truncated')
    put(ws, 'A8', '3 T to 1.5 T conversion'); inp('B8', 'Storey 2007')
    if liver: put(ws, 'A9', 'Liver calibration'); inp('B9', 'Garbowski 2014')
    for a, l in [('B6', '"1.5,2.89,3"'), ('B7', '"Truncated,All echoes,Log-linear"'), ('B8', '"Storey 2007,Alam 2016"')] + ([('B9', '"Garbowski 2014,Hernando 2023"')] if liver else []):
        dv = DataValidation(type='list', formula1=l, allow_blank=False, showErrorMessage=True, error='Choose from the list.'); ws.add_data_validation(dv); dv.add(a)
    # results
    put(ws, 'A11', 'Result', True, 12)
    b = lambda k: 4 + (k * 30)  # engine block base
    E = lambda k, c: f"'{eng}'!${c}${b(k) + 24}"
    on = [f'{c}$28="Yes"' for c in 'BCD']
    put(ws, 'A28', 'Include ROI in the mean?'); [inp(f'{c}28', 'Yes') for c in 'BCD']; dv = DataValidation(type='list', formula1='"Yes,No"'); ws.add_data_validation(dv); dv.add('B28:D28')
    put(ws, 'A29', 'Echo data', True, 12); put(ws, 'B29', 'Leave a signal blank to exclude that echo for that ROI.', col='56626A')
    for j, h in enumerate(['Echo time (ms)', 'ROI A signal', 'ROI B signal', 'ROI C signal']): put(ws, f'{L(j+1)}30', h, True, 10, 'FFFFFF', HEAD, box=True, al='right')
    for i in range(ROWS):
        for j in range(4):
            v = None
            if i < len(e['te']): v = e['te'][i] if j == 0 else (e['rois'][j-1][i] if j - 1 < len(e['rois']) else None)
            inp(f'{L(j+1)}{R0+i}', v)
    dv = DataValidation(type='decimal', operator='greaterThan', formula1='0', allow_blank=True, showErrorMessage=True, error='Enter a number greater than zero, or leave the cell blank.'); ws.add_data_validation(dv); dv.add(f'A{R0}:D{R0+ROWS-1}')
    # per ROI table (rows 13-26)
    put(ws, 'A13', 'Each ROI', True, 10, 'FFFFFF', HEAD, box=True); [put(ws, f'{c}13', f'ROI {x}', True, 10, 'FFFFFF', HEAD, box=True, al='right') for c, x in zip('BCD', 'ABC')]
    items = [('T2* measured (ms)', 'C', '0.00'), ('R2* measured (1/s)', 'B', '0.0'), ('Fit scatter of R2* (+/-, 95%)', 'H', '0%'), ('R² of fit', 'F', '0.0000'), ('RMSE / S0', 'G', '0.0%'), ('Echoes used', 'A', '0'), ('Valid echoes', 'I', '0'), ('Apparent noise floor', 'J', '0.0;-0.0;"none"'), ('Echoes above twice the floor', 'K', '0'), ('Quality', 'L', None)]
    for i, (lab, c, nf) in enumerate(items):
        put(ws, f'A{14+i}', lab, box=True)
        for k, col in enumerate('BCD'): put(ws, f'{col}{14+i}', f'=IF({E(k,"I")}=0,"",{E(k,c)})', nf=nf, box=True, al='right', col='008000')
    put(ws, 'A24', 'Echoes kept or removed: see gray rows below and the Engine sheet.', col='56626A')
    # overall
    q = lambda c: f'IF({c}$28="Yes",IF(ISNUMBER({c}$15),1,0),0)'; ON = '(' + '+'.join(q(c) for c in 'BCD') + ')'
    ENT = lambda c, k: f'IF(AND({c}$28="Yes",{E(k,"I")}>0),1,0)'; NENT = '(' + '+'.join(ENT(c, k) for k, c in enumerate('BCD')) + ')'
    put(ws, 'F11', 'Overall', True, 12); r = {}
    f3 = '$B$6>2'
    def row(i, key, lab, fm, nf=None, bold=False): put(ws, f'F{i}', lab, box=True, b=bold); put(ws, f'G{i}', fm, nf=nf, box=True, al='right', b=bold); r[key] = f'$G${i}'
    row(12, 'qc', 'Quality status', None, bold=True); row(13, 'grade', 'Grade', None, bold=True)
    row(14, 'R', 'Mean R2* measured (1/s)', f'=IF(AND({NENT}>0,{ON}={NENT}),(' + '+'.join(f'IF({c}$28="Yes",IF(ISNUMBER({c}$15),{c}$15,0),0)' for c in 'BCD') + f')/{ON},"")', '0.0')
    row(15, 'T', 'T2* measured (ms)', '=IF(ISNUMBER(G14),1000/G14,"")', '0.00')
    conv = lambda x: f'IF($B$8="Storey 2007",({x}+{11 if liver else 15})/{2 if liver else 1.88},({x}+{25.426 if liver else 13.33})/{2.051 if liver else 1.942})'
    inv = lambda x: f'IF($B$8="Storey 2007",{2 if liver else 1.88}*{x}-{11 if liver else 15},{2.051 if liver else 1.942}*{x}-{25.426 if liver else 13.33})'
    row(16, 'o', 'Estimated R2* at the other field (1/s)', f'=IF(ISNUMBER(G14),IF({f3},{conv("G14")},{inv("G14")}),"")', '0.0'); row(17, 'ot', 'Estimated T2* at the other field (ms)', '=IF(ISNUMBER(G16),IF(G16>0,1000/G16,"Not valid"),"")', '0.00')
    gar = lambda x: f'31.94*(1000/IF({f3},{conv(x)},{x}))^-1.014'; her = lambda x: f'IF($B$6=1.5,-0.16+0.02603*{x},IF($B$6=2.89,-0.03+0.014*{x},-0.03+0.01349*{x}))'; car = lambda x: f'45*(1000/IF({f3},{conv(x)},{x}))^-1.22'
    sel = (lambda x: f'IF($B$9="Garbowski 2014",{gar(x)},{her(x)})') if liver else car
    row(18, 'c', ('LIC' if liver else 'MIC') + ' (mg Fe/g dry weight)', f'=IF(ISNUMBER(G14),{sel("G14")},"")', '0.00', True)
    sd = f'SQRT((' + '+'.join(f'IF({c}$28="Yes",IF(ISNUMBER({c}$15),({c}$15-G14)^2,0),0)' for c in 'BCD') + f')/({ON}-1))'
    row(19, 'cv', 'Variation between ROIs', f'=IF(ISNUMBER(G14),IF({ON}>1,{sd}/G14,"One ROI"),"")', '0%')
    wi = 'SQRT(' + '+'.join(f'IF({c}$28="Yes",IF(ISNUMBER({c}$15),({c}$16*{c}$15)^2,0),0)' for c in 'BCD') + f')/{ON}'
    row(20, 'h', 'Fit scatter of mean R2* (+/-, 1/s)', f'=IF(ISNUMBER(G14),IF({ON}>1,MAX(TINV(0.05,{ON}-1)*G19*G14/SQRT({ON}),{wi}),{wi}),"")', '0.0')
    row(21, 'lo', ('LIC' if liver else 'MIC') + ', low end of scatter', f'=IF(ISNUMBER(G14),IF(G14-G20>0,MAX(0,{sel("(G14-G20)")}),0),"")', '0.00'); row(22, 'hi', ('LIC' if liver else 'MIC') + ', high end of scatter', f'=IF(ISNUMBER(G14),{sel("(G14+G20)")},"")', '0.00')
    if liver:
        gr = lambda x: f'IF({x}<1.8,"Normal",IF({x}<3.2,"Borderline",IF({x}<7,"Mild overload",IF({x}<=15,"Moderate overload","Severe overload"))))'
        row(23, 'g', 'LIC by Garbowski 2014', f'=IF(ISNUMBER(G14),{gar("G14")},"")', '0.00'); row(24, 'he', 'LIC by Hernando 2023', f'=IF(ISNUMBER(G14),{her("G14")},"")', '0.00')
        G, Glo, Ghi = gr('G18'), gr('G21'), gr('G22')
    else:
        cu = f'IF({f3},12,20)'; cl = f'IF({f3},5.5,10)'; gr = lambda x: f'IF({x}>{cu},"Normal",IF({x}>={cl},"Iron overload","Severe iron overload"))'; G = gr('G15'); Glo = f'IF(G14-G20>0,{gr("1000/MAX(G14-G20,0.001)")},"Normal")'; Ghi = gr('1000/(G14+G20)')
    row(25, 'pg', 'Grade before quality checks', f'=IF(ISNUMBER(G14),{G},"")')
    # QC notes with levels in hidden helper column K
    put(ws, 'F27', 'Quality notes', True, 12); notes = []
    any_ = lambda c, lv: '+'.join(f'IF({x}$28="Yes",IF({E(k,c)}={lv},1,0),0)' for k, x in enumerate('BCD')); who = lambda c, lv: '&'.join(f'IF(AND({x}$28="Yes",{E(k,c)}={lv})," {n}","")' for k, (x, n) in enumerate(zip('BCD', 'ABC')))
    def note(cond, lv, txt, w=None): notes.append((cond, lv, txt, w))
    note(f'{NENT}=0', 2, 'No ROI with data is included.'); note(f'{NENT}<>{ON}', 2, 'At least one included ROI could not be fitted.')
    for c, two, one in [('M', 'Fewer than 4 echoes support the fit. Shorten first TE and echo spacing.', 'Only 4 echoes support the fit.'), ('N', 'Signal reaches an apparent floor before 4 usable echoes. Repeat with TE under 1 ms, or at 1.5 T.', 'Echoes near the noise floor are in the fit. Iron may be underestimated.'), ('O', 'Poor fit (R² under 0.90 or residuals over 10%).', 'Fit needs review (R² under 0.98 or residuals over 5%).'), ('P', 'R2* is poorly determined (fit scatter over 50%).', 'Fit scatter of R2* is over 20%.'), ('Q', 'First echo is later than two T2* periods.', 'First echo is later than one T2* period.')]:
        note(f'({any_(c,2)})>0', 2, two, who(c, 2)); note(f'({any_(c,1)})>0', 1, one, who(c, 1))
    note(f'({any_("R",2)})>0', 2, 'Duplicate echo times, or echo times not in ms.', who('R', 2)); note(f'({any_("S",1)})>0', 1, 'Signal rises between echoes, or the first two signals are identical. Check motion, fat, clipping.', who('S', 1)); note(f'({any_("T",1)})>0', 1, 'T2* is under 2 ms at 3 T, where a published study failed in several patients. Confirm at 1.5 T.', who('T', 1)); note(f'({any_("U",1)})>0', 1, 'Truncation did not reach a stable T2*.', who('U', 1)); note(f'({any_("V",2)})>0', 2, 'Two or more of the earliest echoes are missing. Iron may be badly underestimated.', who('V', 2)); note(f'({any_("V",1)})>0', 1, 'An echo is blank, or was not a number, and was not used. Record why.', who('V', 1))
    note('IF(ISNUMBER(G19),G19>0.2,FALSE)', 1, 'ROIs differ by more than 20%. Recheck placement.'); note(f'{NENT}<' + '(' + '+'.join(f'IF({E(k,"I")}>0,1,0)' for k in range(3)) + ')', 1, 'An ROI with data was left out of the mean. Record why.')
    note(f'IF(ISNUMBER(G14),OR(G25<>{Glo},G25<>{Ghi}),FALSE)', 1, 'The uncertainty range crosses a grade boundary.')
    if liver: note(f'IF(ISNUMBER(G14),{gr("G23")}<>{gr("G24")},FALSE)', 1, 'The two published calibrations give different grades.'); note(f'IF(ISNUMBER(G14),AND({f3},G18>26),FALSE)', 2, 'Above about 26 mg/g, the practical limit at 3 T. Repeat at 1.5 T.'); note(f'IF(ISNUMBER(G14),AND(B6=1.5,G18>40),FALSE)', 1, 'Above about 40 mg/g, the practical limit at 1.5 T.')
    note(f'IF(ISNUMBER(G15),OR(G15>{60 if liver else 80},G15<0.3),FALSE)', 1, 'T2* is outside the usual tissue range. Check units and ROI.')
    if not liver: note(f3, 0, 'MIC at 3 T is an estimate: the only human calibration is at 1.5 T. The grade uses measured 3 T T2*.')
    n = len(notes); base = 100
    for i, (cond, lv, t, w) in enumerate(notes):
        rr = base + i; put(ws, f'K{rr}', f'=IF({cond},1,0)'); put(ws, f'L{rr}', lv); put(ws, f'M{rr}', f'=IF(K{rr}=1,SUM(K${base}:K{rr}),0)'); put(ws, f'N{rr}', '="' + ('Unreliable: ', 'Caution: ', 'Note: ')[2 - lv] + t.replace('"', "'") + '"' + (f'&IF(({w})="",""," ROI"&{w}&".")' if w else ''))
        ws.row_dimensions[rr].hidden = True
    put(ws, 'K99', f'=IF(SUMPRODUCT(K{base}:K{base+n-1}*(L{base}:L{base+n-1}=2))>0,2,IF(SUMPRODUCT(K{base}:K{base+n-1}*(L{base}:L{base+n-1}=1))>0,1,0))'); ws.row_dimensions[99].hidden = True
    for i in range(14): put(ws, f'F{28+i}', f'=IF({i+1}<=SUM($K${base}:$K${base+n-1}),INDEX($N${base}:$N${base+n-1},MATCH({i+1},$M${base}:$M${base+n-1},0)),"' + ('No concern raised.' if i == 0 else '') + '")'); ws.merge_cells(f'F{28+i}:N{28+i}')
    put(ws, 'G12', '=IF(K99=2,"Unreliable: repeat",IF(K99=1,"Caution: review","Passed basic checks"))', True, 11, box=True, al='center'); put(ws, 'G13', '=IF(OR(K99=2,NOT(ISNUMBER(G14))),"Not graded",G25)', True, 11, box=True, al='center')
    for x in (12, 13): ws.merge_cells(f'G{x}:I{x}')
    ws.merge_cells('G25:I25')
    for t, bg, fc in [('K99=2', 'FDEAE8', '8A1A14'), ('K99=1', 'FFF2DB', '6F4100'), ('K99=0', 'E5F4EC', '0E5A33')]: ws.conditional_formatting.add('G12:I13', FormulaRule(formula=['$K$99=' + t[-1]], fill=PatternFill('solid', bgColor=bg), font=Font(color=fc, bold=True)))
    ws.conditional_formatting.add('G14:G25', FormulaRule(formula=['$K$99=2'], font=Font(color='8A949A', italic=True)))
    for k, c in enumerate('BCD'):  # gray unused echoes: TE beyond last used TE
        ws.conditional_formatting.add(f'{c}{R0}:{c}{R0+ROWS-1}', FormulaRule(formula=[f'AND(ISNUMBER({c}{R0}),$A{R0}>{c}$25)'], fill=PatternFill('solid', bgColor='E3E8EA'), font=Font(color='8A949A')))
        put(ws, f'{c}25', f'={E(k,"W")}', nf='0.00', al='right', box=True, col='008000')
    put(ws, 'A25', 'Longest echo used (ms)', box=True); put(ws, 'F26', 'Gray results must not be reported. Not checked here: model disagreement and fat. Confirm on the website.', True, 10, '8A1A14')
    # charts
    for ci, (ttl, yc, mc, anchor, lg) in enumerate([('Signal decay and fit', 'X', 'Y', 'K4', False), ('Signal decay, log scale', 'X', 'Y', 'F43', True)]):
        ch = ScatterChart(); ch.title = ttl; ch.style = 2; ch.height = 8.6; ch.width = 14.5; ch.x_axis.title = 'Echo time (ms)'; ch.y_axis.title = 'Signal'; ch.roundedCorners = False; ch.legend.position = 'b'; ch.legend.overlay = False; ch.title.overlay = False; ch.x_axis.title.overlay = False; ch.y_axis.title.overlay = False; ch.x_axis.delete = False; ch.y_axis.delete = False; ch.x_axis.number_format = '0'; ch.y_axis.number_format = '0'; ch.x_axis.majorGridlines = None
        if lg: ch.y_axis.scaling.logBase = 10
        ch.x_axis.scaling.min = 0
        for k, colr in zip(range(3 if liver else len(e['rois'])), ['0B7285', 'C2571A', '6741B8']):
            a, z = b(k) + 1, b(k) + ROWS; en = S[eng]
            for nm, c, pts in [(f'ROI {"ABC"[k]} data', 24, True), (f'ROI {"ABC"[k]} fit', 25, False)]:
                sr = Series(Reference(en, min_col=c + 9, min_row=a, max_row=z), Reference(en, min_col=32, min_row=a, max_row=z), title=nm)
                if pts: sr.marker.symbol = 'circle'; sr.marker.size = 6; sr.marker.graphicalProperties.solidFill = colr; sr.marker.graphicalProperties.line.solidFill = colr; sr.graphicalProperties.line.noFill = True
                else: sr.marker.symbol = 'none'; sr.graphicalProperties.line.solidFill = colr; sr.graphicalProperties.line.width = 19000; sr.smooth = False
                ch.series.append(sr)
        ws.add_chart(ch, anchor)
    ws.freeze_panes = 'A4'; finish(ws); ws.print_area = 'A1:R61'

# ---------------- engine: blocks of 30 rows ----------------
def engine(name, calc, organ):
    ws = S[name]; ws.sheet_view.showGridLines = False; put(ws, 'A1', f'Calculation engine for the {organ} sheet. Nothing here needs editing.', True, 12, DEEP); put(ws, 'A2', 'Row n of each block holds the least-squares fit to the first n echoes. Columns J on are successive R2* estimates in 1/ms (Gauss-Newton, S0 eliminated).', col='56626A')
    for k in range(3):
        b = 4 + 30 * k; a, z = b + 1, b + ROWS; col = 'BCD'[k]
        IC = [L(10 + i) for i in range(IT + 1)]; RF = IC[-1]; nx = 10 + IT + 1  # Z.. columns
        cS, cRS, cR2, cT, cDr = [L(nx + i) for i in range(5)]  # S0,RSS,R2,T2,drop
        TX = 'AF'; YD = 'AG'; YF = 'AH'; FK = 'AI'; ER = 'AJ'; TL = 'AK'; FM = 'AL'
        assert L(nx + 4) < 'AF' or len(L(nx + 4)) == 2
        for c, t in zip(['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I'] + IC + [cS, cRS, cR2, cT, cDr, TX, YD, YF, FK, ER, TL, FM], ['n', 'TE', 'signal', 'valid', 'rank', 'TE sorted', 'S sorted', 'ln S', 'k<=N'] + ['R start'] + [f'R {i+1}' for i in range(IT)] + ['S0', 'RSS', 'R²', 'T2*', 'T2* drop', 'chart TE', 'chart S', 'chart fit', 'floor k', 'early rate', 'tail rate', 'tail mean']): put(ws, f'{c}{b}', t, True, 9, 'FFFFFF', HEAD)
        o = b + 24; N = f'$I${o}'; nn = f'$A${o}'
        for j in range(1, ROWS + 1):
            r = b + j; q = f"'{calc}'!"
            fm = {'A': j, 'B': f'=IF(ISNUMBER({q}A{R0+j-1}),{q}A{R0+j-1},0)', 'C': f'=IF(ISNUMBER({q}{col}{R0+j-1}),{q}{col}{R0+j-1},0)', 'D': f'=IF(AND(B{r}>0,C{r}>0),1,0)', 'E': f'=IF(D{r}=1,SUMPRODUCT(D${a}:D${z}*(B${a}:B${z}<B{r}))+1,0)',
                  'F': f'=IF(A{r}<={N},IFERROR(INDEX(B${a}:B${z},MATCH(A{r},E${a}:E${z},0)),F{r-1}),0)' if j > 1 else f'=IF({N}>0,INDEX(B${a}:B${z},MATCH(1,E${a}:E${z},0)),0)', 'G': f'=IF(A{r}<={N},IFERROR(INDEX(C${a}:C${z},MATCH(A{r},E${a}:E${z},0)),G{r-1}),0)' if j > 1 else f'=IF({N}>0,INDEX(C${a}:C${z},MATCH(1,E${a}:E${z},0)),0)', 'H': f'=IF(G{r}>0,LN(G{r}),0)', 'I': f'=IF(A{r}<={N},1,0)'}
            if j >= 3:
                t, s = f'$F${a}:$F{r}', f'$G${a}:$G{r}'; fm[IC[0]] = f'=IF($I{r}=1,IFERROR(MIN(5,MAX(0.0005,-SLOPE($H${a}:$H{r},{t}))),0),0)'
                for i in range(IT):
                    p = f'{IC[i]}{r}'; e1 = f'EXP(-{p}*{t})'; e2 = f'EXP(-2*{p}*{t})'; A = f'SUMPRODUCT({e2})'; B = f'SUMPRODUCT({t}*{e2})'; C = f'SUMPRODUCT({t}*{t}*{e2})'; D = f'SUMPRODUCT({s}*{e1})'; Ee = f'SUMPRODUCT({s}*{t}*{e1})'
                    fm[IC[i+1]] = f'=IF({p}=0,0,IFERROR(MIN(5,2*{p},MAX(0.0001,0.5*{p},{p}-({Ee}*{A}-{D}*{B})*{A}/({D}*({C}*{A}-{B}^2)))),0))'
                p = f'${RF}{r}'; ok = f'AND({p}>0.00011,{p}<4.99,ABS({p}-${IC[-2]}{r})<0.000001*{p})'
                fm[cS] = f'=IF({ok},SUMPRODUCT({s}*EXP(-{p}*{t}))/SUMPRODUCT(EXP(-2*{p}*{t})),0)'; fm[cRS] = f'=IF({cS}{r}>0,SUMPRODUCT(({s}-{cS}{r}*EXP(-{p}*{t}))^2),0)'; fm[cR2] = f'=IF({cS}{r}>0,IF(DEVSQ({s})>0,1-{cRS}{r}/DEVSQ({s}),-1),-1)'; fm[cT] = f'=IF({cS}{r}>0,1/{p},0)'
                fm[cDr] = f'=IF(AND({cT}{r}>0,{cT}{r-1}>0),({cT}{r}-{cT}{r-1})/{cT}{r},9)' if j > 3 else 9
            fm[TX] = f'=IF({N}=0,0,IF(I{r}=1,F{r},INDEX(F${a}:F${z},{N})))'; fm[YD] = f'=IF({N}=0,0.1,IF(I{r}=1,G{r},INDEX(G${a}:G${z},{N})))'; fm[YF] = f'=IF(ISNUMBER($B${o}),$E${o}*EXP(-$B${o}/1000*{TX}{r}),{YD}{r})'
            if j <= ROWS - 4:
                g = f'A{r}<={N}-4'; rg = lambda c: f'INDEX(${c}${a}:${c}${z},$A{r}+1):INDEX(${c}${a}:${c}${z},{N})'
                fm[ER] = f'=IF({g},IFERROR(-SLOPE($H${a}:$H{r+1},$F${a}:$F{r+1}),0),0)'; fm[TL] = f'=IF({g},IFERROR(-SLOPE({rg("H")},{rg("F")}),9),9)'; fm[FM] = f'=IF({g},AVERAGE({rg("G")}),0)'
                fm[FK] = f'=IF({g},IF(OR({FM}{r}>0.6*$G${a},AND($Y${o}=1,{FM}{r}>0.25*$G${a})),0,IF(AND({ER}{r}>0,{TL}{r}<{ER}{r}/3),1,0)),0)'
            for c, v in fm.items(): put(ws, f'{c}{r}', v, sz=9, nf='0.0000' if c not in 'ADEI' else None)
        X = lambda c, i: f'INDEX(${c}${a}:${c}${z},{i})'; H = b + 23; M = f"'{calc}'!$B$7"
        lab = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', ['n used', 'R2* 1/s', 'T2* ms', 'R 1/ms', 'S0', 'R²', 'nRMSE', 'rel. CI', 'N valid', 'floor', 'usable', 'quality', 'q echoes', 'q floor', 'q fit', 'q CI', 'q TE1', 'q TE', 'q shape', 'q 3 T', 'q trunc', 'q rows', 'TE max used', 'n truncated', 'plain decay', 'trunc met']))
        for c, t in lab.items(): put(ws, f'{c}{H}', t, True, 9, 'FFFFFF', HEAD)
        heart = organ == 'heart'; full = lambda c: X(c, N); g = lambda c: f'${c}${o}'; nT = g('X'); LL = f'{M}="Log-linear"'; rng = lambda c, m: f'${c}${a}:INDEX(${c}${a}:${c}${z},{m})'
        fitn = nn; acc = f'OR({full(cR2)}>0.995,' + (f'{full(cT)}>20,' if heart else '') + f'AND({g("Y")}=1,{g("J")}=0))'
        # largest n with R2>0.995 ; then largest n<=n1, n>=4 with drop<0.025
        n1 = f'SUMPRODUCT(MAX(({cR2.join(["$","$"])}{a+2}:${cR2}${z}>0.995)*$A${a+2}:$A${z}))'
        put(ws, f'AB{o}', f'=IF({N}<3,0,{n1})', sz=9); put(ws, f'AB{H}', 'n1', True, 9, 'FFFFFF', HEAD); put(ws, f'AC{H}', 'n stable', True, 9, 'FFFFFF', HEAD); put(ws, f'AC{o}', f'=SUMPRODUCT(MAX((${cDr}${a+3}:${cDr}${z}<0.025)*($A${a+3}:$A${z}<=$AB${o})*$A${a+3}:$A${z}))', sz=9)
        v = {'I': f'=SUM(D{a}:D{z})', 'Y': f'=IF({N}<3,0,IF({full(cS)}>0,IF(SQRT({full(cRS)}/{N})/{full(cS)}<0.03,1,0),0))',
             'J': f'=IF({N}<5,0,IFERROR(INDEX({FM}{a}:{FM}{z-4},MATCH(1,{FK}{a}:{FK}{z-4},0)),0))', 'K': f'=IF({g("J")}=0,"none",SUMPRODUCT(($A${a}:$A${z}<=MATCH(1,{FK}{a}:{FK}{z-4},0))*($G${a}:$G${z}>2*{g("J")})))',
             'X': f'=IF({N}<3,{N},IF({acc},{N},IF($AB${o}=0,3,IF($AC${o}=0,3,$AC${o}-1))))', 'Z': f'=IF({N}<3,0,IF({acc},1,IF($AB${o}=0,0,IF($AC${o}=0,0,1))))',
             'A': f'=IF({M}="All echoes",{N},{nT})', 'D': f'=IF({N}<3,0,IF({LL},IFERROR(-SLOPE({rng("H",nn)},{rng("F",nn)}),0),IF({X(cS,nn)}>0,{X(RF,nn)},0)))', 'B': f'=IF({g("D")}>0,1000*{g("D")},"")', 'C': f'=IF({g("D")}>0,1/{g("D")},"")',
             'E': f'=IF({g("D")}>0,IF({LL},EXP(INTERCEPT({rng("H",nn)},{rng("F",nn)})),{X(cS,nn)}),0)', 'F': f'=IF({g("D")}>0,IF({LL},RSQ({rng("H",nn)},{rng("F",nn)}),{X(cR2,nn)}),"")',
             'G': f'=IF({g("D")}>0,SQRT(SUMPRODUCT(({rng("G",nn)}-{g("E")}*EXP(-{g("D")}*{rng("F",nn)}))^2)/{nn})/{g("E")},"")',
             'H': f'=IF({g("D")}>0,TINV(0.05,{nn}-2)*IF({LL},STEYX({rng("H",nn)},{rng("F",nn)})/SQRT(DEVSQ({rng("F",nn)})),SQRT({g("G")}^2*{nn}/({nn}-2)/(SUMPRODUCT({rng("F",nn)}^2*EXP(-2*{g("D")}*{rng("F",nn)}))-SUMPRODUCT({rng("F",nn)}*EXP(-2*{g("D")}*{rng("F",nn)}))^2/SUMPRODUCT(EXP(-2*{g("D")}*{rng("F",nn)})))))/{g("D")},"")'}
        relax = f'AND({g("C")}>20,{g("G")}<0.05)' if heart else 'FALSE'; has = f'{g("D")}>0'
        v |= {'M': f'=IF({N}=0,0,IF({nn}<4,2,IF({nn}<5,1,0)))', 'N': f'=IF(OR({g("J")}=0,{N}=0),0,IF({g("K")}<4,2,IF(SUMPRODUCT(($A${a}:$A${z}<={nn})*((($G${a}:$G${z}<=2*{g("J")})+($A${a}:$A${z}>IFERROR(MATCH(1,{FK}{a}:{FK}{z-4},0),99)))>0))>0,1,0)))',
              'O': f'=IF({N}=0,0,IF({has},IF(OR({g("G")}>0.1,AND({g("F")}<0.9,NOT({relax}))),2,IF(OR({g("G")}>0.05,AND({g("F")}<0.98,NOT({relax}))),1,0)),2))', 'P': f'=IF({has},IF({g("H")}>0.5,2,IF({g("H")}>0.2,1,0)),0)', 'Q': f'=IF({has},IF($F${a}*{g("D")}>2,2,IF($F${a}*{g("D")}>1,1,0)),0)',
              'R': f'=IF({N}=0,0,IF(OR(SUMPRODUCT((E{a}:E{z}>0)*1)<>MAX(E{a}:E{z}),SUMPRODUCT((D{a}:D{z}=1)*(COUNTIF(E{a}:E{z},E{a}:E{z})>1))>0,{X("F",N)}<0.2,{X("F",N)}>200),2,0))', 'S': f'=IF({nn}<2,0,IF(OR(SUMPRODUCT(($A${a+1}:$A${z}<={nn})*(($G${a+1}:$G${z}-$G${a}:$G${z-1})>0.05*$G${a}))>0,$G${a}=$G${a+1}),1,0))',
              'T': f'=IF({has},IF(AND(\'{calc}\'!$B$6>2,{g("C")}<2),1,0),0)', 'U': f'=IF(AND({N}>=3,{M}<>"All echoes",{g("Z")}=0,{nn}>=4),1,0)', 'V': f'=IF({N}=0,0,IF(SUMPRODUCT((B{a}:B{z}>0)*(D{a}:D{z}=0)*(B{a}:B{z}<$F${a}))>1,2,IF(SUMPRODUCT(((LEN(\'{calc}\'!{col}{R0}:{col}{R0+ROWS-1})>0)+(B{a}:B{z}>0)>0)*(D{a}:D{z}=0))>0,1,0)))', 'W': f'=IF({N}=0,0,{X("F",nn)})', 'L': f'=IF({N}=0,"",IF(MAX(M{o}:V{o})=2,"Unreliable",IF(MAX(M{o}:V{o})=1,"Caution","Passed")))'}
        for c, x in v.items(): put(ws, f'{c}{o}', x, sz=9)
    for i in range(1, 40): ws.column_dimensions[L(i)].width = 10
    ws.sheet_properties.tabColor = '9AA7AD'; finish(ws)
engine('Engine liver', 'Liver calculator', 'liver'); engine('Engine heart', 'Cardiac calculator', 'heart')
calc_sheet('Liver calculator', 'liver', ex['liver-15t-mild']); calc_sheet('Cardiac calculator', 'heart', ex['heart-3t-overload'])

# ---------------- text sheets ----------------
ws = S['Instructions']; title(ws, 'MRI iron quantification workbook', f"Version {META['version']}. Research and education only. Not a medical device.", [5, 105])
steps = ['Open "Liver calculator" or "Cardiac calculator".', 'Fill in the yellow cells: field strength, echo times in ms, and one column of signals per ROI. Leave unused cells blank. Everything else is locked without a password.', 'Read "Quality status" before the number. If it says Unreliable, no grade is given and the gray number must not be reported.', '"Passed basic checks" is weaker than "Acceptable" on the website, which also tests whether fitting models agree and looks for fat. Confirm any result you intend to use on the website.', 'Check the chart. Gray echoes were not used in the fit.', 'To exclude an echo, clear its signal. To leave out a whole ROI, set it to No, and write down why.']
put(ws, 'A4', 'Workflow', True, 12)
for i, s in enumerate(steps): put(ws, f'A{5+i}', i + 1, al='center'); put(ws, f'B{5+i}', s, wrap=True); ws.row_dimensions[5+i].height = 30
put(ws, 'A12', 'Cell colors', True, 12); put(ws, 'A13', None, fill=YEL, box=True); put(ws, 'B13', 'Yellow with blue text: cells you may edit. Example: 0.93 in echo time, 684.9 in ROI A.'); put(ws, 'B14', 'White with black or green text: calculated. Green values come from an Engine sheet.')
put(ws, 'A16', 'How this compares with the website', True, 12)
for i, s in enumerate(['Same least-squares fit, truncation rule, calibrations, conversions and grades. Results agree to at least four significant figures (see the validation report in the repository).', 'The fit is nonlinear least squares, done with 16 Gauss-Newton steps in ordinary formulas. No macros are used. If a fit does not converge, no value is shown.', 'Website only: offset and noise-corrected models, the model-disagreement check, and the fat-water check. These need a search that is not dependable in worksheet formulas, so they were left out rather than replaced by something different. Use the website when a noise floor is flagged.', 'Works in Excel 2010 or later and LibreOffice.']): put(ws, f'A{17+i}', '•', al='center'); put(ws, f'B{17+i}', s, wrap=True); ws.row_dimensions[17+i].height = 42 if len(s) > 200 else 30
finish(ws, False)
ws = S['Multiple ROI analysis']; title(ws, 'Multiple ROI analysis', 'Filled automatically from the calculator sheets.', [38, 16, 16, 16, 16, 16])
r = 4
for nm, sh in [('Liver', 'Liver calculator'), ('Heart', 'Cardiac calculator')]:
    put(ws, f'A{r}', nm, True, 12); q = f"'{sh}'!"
    for j, h in enumerate(['', 'ROI A', 'ROI B', 'ROI C', 'Mean', 'SD']): put(ws, f'{L(j+1)}{r+1}', h, True, 10, 'FFFFFF', HEAD, box=True, al='right')
    for i, (lab, rr, nf) in enumerate([('Included', 28, None), ('R2* (1/s)', 15, '0.0'), ('T2* (ms)', 14, '0.00'), ('Fit scatter (+/-, 95%)', 16, '0%'), ('Echoes used', 19, '0'), ('Quality', 23, None)]):
        put(ws, f'A{r+2+i}', lab, box=True)
        for c in 'BCD': put(ws, f'{c}{r+2+i}', f'=IF({q}{c}23="","",{q}{c}{rr})', nf=nf, box=True, al='right', col='008000')
        for c in 'EF': put(ws, f'{c}{r+2+i}', None, box=True)
    put(ws, f'E{r+3}', f'={q}G14', nf='0.0', box=True, al='right', col='008000'); put(ws, f'F{r+3}', f'=IF(ISNUMBER({q}G19),{q}G19*{q}G14,"")', nf='0.0', box=True, al='right'); put(ws, f'E{r+4}', f'={q}G15', nf='0.00', box=True, al='right', col='008000')
    put(ws, f'A{r+8}', 'Variation between ROIs (over 20% prompts review)', wrap=True); put(ws, f'B{r+8}', f'={q}G19', nf='0%', al='right'); ws.row_dimensions[r+8].height = 28; r += 11
put(ws, f'A{r}', 'Why R2* is averaged after fitting', True, 12); put(ws, f'A{r+1}', 'Each ROI is fitted alone and the R2* values are averaged. T2* is then 1000 / mean R2*. Averaging the signals first would mix different decay rates and hide a bad ROI. Averaging T2* instead gives a slightly different answer, because T2* is a reciprocal.', wrap=True); ws.merge_cells(f'A{r+1}:F{r+1}'); ws.row_dimensions[r+1].height = 46; finish(ws)

ws = S['Reference ranges']; title(ws, 'Reference ranges', 'Published bands, with derived columns marked.', [26, 22, 22, 22, 22])
r = 4; LIV = EX['ranges']
for f in ('1.5', '3'):
    put(ws, f'A{r}', f'Liver, {f} T', True, 12); r = table(ws, r + 1, ['Grade', 'LIC, mg/g dry weight (published: Reeder 2023)', 'T2*, ms (derived: Garbowski' + (' + Storey)' if f == '3' else ')'), 'R2*, 1/s (derived: Garbowski' + (' + Storey)' if f == '3' else ')'), 'R2*, 1/s (derived: Hernando)'], LIV[f]) + 1
for f, rows in [('1.5', [['Normal', '> 20', '< 50'], ['Iron overload', '10–20', '50–100'], ['Severe iron overload', '< 10', '> 100']]), ('3', [['Normal', '> 12', '< 83'], ['Iron overload', '5.5–12', '83–182'], ['Severe iron overload', '< 5.5', '> 182']])]:
    put(ws, f'A{r}', f'Heart, {f} T', True, 12); r = table(ws, r + 1, ['Grade', 'T2*, ms (published: SCMR 2025, Table 100)', 'R2*, 1/s (reciprocal)'], rows) + 1
put(ws, f'A{r}', 'Derived columns are back-calculated and not independently validated. ESGAR/SAR gives no T2* or R2* cutoffs. Never use liver bands for the heart or heart bands for the liver.', wrap=True); ws.merge_cells(f'A{r}:E{r}'); ws.row_dimensions[r].height = 30; finish(ws)

ws = S['Calibration equations']; title(ws, 'Calibration equations', 'R2* (1/s) = 1000 / T2* (ms)', [24, 44, 14, 46, 40, 34])
table(ws, 4, ['Step', 'Equation', 'Field', 'How it was derived', 'Known limits', 'Source'], META['equations'], h=62); finish(ws)
ws = S['Quality control criteria']; title(ws, 'Quality control criteria', 'Provisional thresholds were chosen for this tool and tested by simulation. They need clinical validation.', [92, 12, 34])
r = table(ws, 4, ['Check', 'Value', 'Basis'], META['qc']); put(ws, f'A{r+1}', 'Three levels. Acceptable (here: Passed basic checks). Caution: review required. Unreliable: repeat acquisition or analysis; no grade is shown.'); put(ws, f'A{r+2}', 'The noise floor cannot be measured from ROI means. "Apparent floor" means the signal stops falling; vessels, fat or motion can cause the same pattern.'); finish(ws)

ws = S['Validation datasets']; title(ws, 'Validation datasets', 'All data here are synthetic, with known T2*. Paste a dataset into a calculator sheet to reproduce the website result.', [34] + [13] * 34)
put(ws, 'A4', 'Live equation checks', True, 12); chk = [('MIC at T2* 20 ms, 1.5 T', '=45*20^-1.22', 1.1640, 'Carpenter 2011 states about 1.1'), ('MIC at T2* 10 ms, 1.5 T', '=45*10^-1.22', 2.7115, 'Carpenter 2011 states 2.7'), ('LIC at T2* 5 ms, 1.5 T', '=31.94*5^-1.014', 6.2457, 'Garbowski 2014 states 6.24'), ('LIC at R2* 500, 3.0 T, Hernando', '=-0.03+0.01349*500', 6.715, 'Arithmetic'), ('Liver 3 T R2* 200 to 1.5 T, Storey', '=(200+11)/2', 105.5, 'Arithmetic'), ('Heart 3 T R2* 79 to 1.5 T, Storey', '=(79+15)/1.88', 50.0, 'Matches the 20 ms cutoff')]
for j, h in enumerate(['Check', 'Calculated', 'Expected', 'Pass', 'Expected value from']): put(ws, f'{L(j+1)}5', h, True, 10, 'FFFFFF', HEAD, box=True)
for i, (a, f, e, s) in enumerate(chk): put(ws, f'A{6+i}', a, box=True); put(ws, f'B{6+i}', f, nf='0.0000', box=True); put(ws, f'C{6+i}', e, nf='0.0000', box=True); put(ws, f'D{6+i}', f'=IF(ABS(B{6+i}/C{6+i}-1)<0.0005,"Pass","FAIL")', box=True); put(ws, f'E{6+i}', s)
r = 14; put(ws, f'A{r}', 'Synthetic datasets and website results', True, 12); r += 1
for e in EX['examples']:
    put(ws, f'A{r}', e['name'], True); put(ws, f'B{r}', f"{e['field']} T, {e['organ']}. {e['note']}"); w = e['web']; put(ws, f'A{r+1}', 'Website result'); put(ws, f'B{r+1}', f"{w['qc']}; " + (f"R2* {w['R2']:.2f} 1/s, T2* {w['T2']:.3f} ms, " + ('LIC' if e['organ'] == 'liver' else 'MIC') + f" {w['conc']:.3f} mg/g, " if w['R2'] else '') + f"grade: {w['grade'] or 'not graded'}"); put(ws, f'A{r+2}', 'TE (ms)', box=True)
    for i, t in enumerate(e['te']): put(ws, f'{L(i+2)}{r+2}', t, box=True)
    for k, s in enumerate(e['rois']):
        put(ws, f'A{r+3+k}', f'ROI {"ABC"[k]} signal', box=True)
        for i, x in enumerate(s): put(ws, f'{L(i+2)}{r+3+k}', x, box=True)
    r += 5 + len(e['rois'])
put(ws, f'A{r}', 'Data run across the page here. To use them, copy, then Paste Special > Transpose + Values into the yellow cells.', col='56626A'); finish(ws)
ws = S['References']; title(ws, 'References', 'Every source used by the calculations.', [44, 90, 46, 38])
table(ws, 4, ['Authors', 'Title', 'Journal', 'DOI'], META['refs'], h=30); finish(ws)
ws = S['Version history']; title(ws, 'Version history', '', [12, 14, 110]); table(ws, 4, ['Version', 'Date', 'Changes'], META['history'], h=62); finish(ws)
wb.active = 0; wb.properties.title = 'MRI iron quantification workbook'; wb.properties.creator = 'MRI iron quantification calculator project'; wb.save(out)
