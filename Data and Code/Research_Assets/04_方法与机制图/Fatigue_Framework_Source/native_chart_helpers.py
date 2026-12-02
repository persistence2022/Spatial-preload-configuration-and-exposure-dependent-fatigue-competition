def workbook(series):
    wb = Workbook()
    ws = wb.active
    ws.title = 'Data'
    precise = {}
    for i, (name, x, y) in enumerate(series):
        col = i * 2 + 1
        ws.cell(1, col, name + ' x')
        ws.cell(1, col + 1, name + ' y')
        for j, (xx, yy) in enumerate(zip(x, y), 2):
            for c, v in [(col, xx), (col + 1, yy)]:
                cl = ws.cell(j, c, float(v))
                precise[cl.coordinate] = repr(float(v))
    ws.cell(8, 1, 'Data from the final manuscript. See accompanying CSV files and slide notes.')
    for row in ws:
        for cell in row:
            from openpyxl.styles import Font
            cell.font = Font(name='Times New Roman', size=11)
    buf = io.BytesIO()
    wb.save(buf)
    out = io.BytesIO()
    with ZipFile(io.BytesIO(buf.getvalue())) as z, ZipFile(out, 'w', ZIP_DEFLATED) as w:
        for info in z.infolist():
            data = z.read(info.filename)
            if info.filename == 'xl/worksheets/sheet1.xml':
                root = E.fromstring(data)
                for cl in root.findall('.//{*}c'):
                    if cl.get('r') in precise:
                        cl.find('{*}v').text = precise[cl.get('r')]
                data = dump(root)
            w.writestr(info, data)
    return out.getvalue()

def chart(base, series):
    r = copy.deepcopy(base)
    sc = r.find('.//c:scatterChart', NS)
    for n in list(sc):
        if E.QName(n).localname == 'ser':
            sc.remove(n)
    sc.find('c:scatterStyle', NS).set('val', 'lineMarker')
    insert = 2
    for i, (name, x, y) in enumerate(series):
        ser = elem('c:ser')
        ser.append(elem('c:idx', val=i))
        ser.append(elem('c:order', val=i))
        tx = elem('c:tx')
        vv = elem('c:v')
        vv.text = name
        tx.append(vv)
        ser.append(tx)
        marker = elem('c:marker')
        marker.append(elem('c:symbol', val='none'))
        ser.append(marker)
        for axis, vals, col in [('xVal', x, i * 2 + 1), ('yVal', y, i * 2 + 2)]:
            from openpyxl.utils import get_column_letter
            va = elem('c:' + axis)
            ref = elem('c:numRef')
            formula = elem('c:f')
            letter = get_column_letter(col)
            formula.text = f'Data!${letter}$2:${letter}${len(vals) + 1}'
            ref.append(formula)
            cache = elem('c:numCache')
            fc = elem('c:formatCode')
            fc.text = 'General'
            cache.append(fc)
            cache.append(elem('c:ptCount', val=len(vals)))
            for k, v in enumerate(vals):
                pt = elem('c:pt', idx=k)
                val = elem('c:v')
                val.text = repr(float(v))
                pt.append(val)
                cache.append(pt)
            ref.append(cache)
            va.append(ref)
            ser.append(va)
        ser.append(elem('c:smooth', val=0))
        sc.insert(insert, ser)
        insert += 1
    for el in r.findall('.//c:legendEntry', NS):
        el.getparent().remove(el)
    return dump(r)
