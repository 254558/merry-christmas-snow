import json, base64, pathlib

def data_uri(path):
    return 'data:image/png;base64,' + base64.b64encode(pathlib.Path(path).read_bytes()).decode()

sp = json.load(open('sprites.json'))
snowman = dict(sp['snowman']); snowman['src'] = data_uri('snowman.png')
rows = json.load(open('csi300_2026.json'))
data = [[r['pct'], r['close'], r['date']] for r in rows]

html = pathlib.Path('template_stock.html').read_text()
html = html.replace('__SNOWMAN__', json.dumps(snowman, separators=(',', ':')))
html = html.replace('__DATA__', json.dumps(data, separators=(',', ':')))
html = html.replace('__BASE_GREEN__', data_uri('stock_base_green.png'))
html = html.replace('__BASE__', data_uri('stock_base.png'))
out = pathlib.Path('stock-duck.html')
out.write_text(html)
print('wrote', out, f'{out.stat().st_size/1024:.1f} KB', 'days:', len(data))
