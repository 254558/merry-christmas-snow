import json, base64, pathlib

def data_uri(path):
    return 'data:image/png;base64,' + base64.b64encode(pathlib.Path(path).read_bytes()).decode()

grid = json.load(open('grid.json'))
cells = [{k: c[k] for k in ('i','j','x','y','w','h','top','bot')} for c in grid['cells']]
sp = json.load(open('sprites.json'))
snowman = dict(sp['snowman']); snowman['src'] = data_uri('snowman.png')
letters = []
for L in sp['letters']:
    d = dict(L); d['src'] = data_uri(L['file']); letters.append(d)

html = pathlib.Path('template_blocks.html').read_text()
html = html.replace('__CELLS__', json.dumps(cells, separators=(',', ':')))
html = html.replace('__SNOWMAN__', json.dumps(snowman, separators=(',', ':')))
html = html.replace('__LETTERS__', json.dumps(letters, separators=(',', ':')))
html = html.replace('__BASE__', data_uri('wall_base.png'))
out = pathlib.Path('merry-christmas.html')
out.write_text(html)
print('wrote', out, f'{out.stat().st_size/1024:.1f} KB')
