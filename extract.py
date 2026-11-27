from PIL import Image
import numpy as np, json
from PIL import ImageDraw

SRC='/Users/zhangshuai/.zcode/cli/image-cache/sess_f1410911-3d38-4a7d-a9b7-d259307a7fb4/image-2f325ef1f65f0184f1bcbffe82a12705.png'
im = Image.open(SRC).convert('RGB')
a = np.asarray(im).astype(np.float64)
H, W = a.shape[:2]

# ---------- foreground masks (snowman + text) to ignore while sampling ----------
fg = np.zeros((H,W), bool)

# snowman region
sx0,sx1,sy0,sy1 = 548,632,1478,1589
sub = a[sy0:sy1, sx0:sx1]
r,g,b = sub[:,:,0],sub[:,:,1],sub[:,:,2]
mask = (g>170) | ((r>180)&(g>80)&(b<100)) | ((r>90)&(r<180)&(g>50)&(g<140)&(b<100)) | ((np.abs(r-g)<14)&(np.abs(b-g)<18)&(g>30)&(g<150))
# kill pink seam pixels
mask &= ~((r-g>22)&(b-g>4)&(g<85))
fg[sy0:sy1, sx0:sx1] |= mask
# grow 2px
def grow(m, n=2):
    out = m.copy()
    for _ in range(n):
        out[1:,:] |= out[:-1,:]; out[:-1,:] |= out[1:,:]
        out[:,1:] |= out[:,:-1]; out[:,:-1] |= out[:,1:]
    return out
fg |= grow((fg[sy0:sy1, sx0:sx1]).copy(),0) if False else False

# text region
tx0,tx1,ty0,ty1 = 395,790,1668,1703
sub2 = a[ty0:ty1, tx0:tx1]
r2,g2,b2 = sub2[:,:,0],sub2[:,:,1],sub2[:,:,2]
tmask = (r2>60)&(r2<215)&(g2<95)&(b2<95)
fg[ty0:ty1, tx0:tx1] |= grow(tmask,2)

# ---------- grid ----------
x0, xstep = 74.5, 79.46
y0, ystep = 0.6, 79.44
xb = [0.0] + [x0 + xstep*i for i in range(14)] + [float(W)]
yb = [y0 + ystep*j for j in range(22)] + [float(H)]
xb = [round(v,2) for v in xb]; yb = [round(v,2) for v in yb]

def strip_color(y_lo,y_hi,x_lo,x_hi, mask_ok):
    ys = np.arange(max(0,int(y_lo)), min(H,int(y_hi)))
    xs = np.arange(max(0,int(x_lo)), min(W,int(x_hi)))
    if len(ys)==0 or len(xs)==0: return None
    patch = a[np.ix_(ys,xs)]; pm = ~fg[np.ix_(ys,xs)]
    vals = patch[pm]
    if len(vals) < 40: return None
    return [int(np.median(vals[:,c])) for c in range(3)]

cells=[]
for j in range(len(yb)-1):
    for i in range(len(xb)-1):
        X0,X1,Y0,Y1 = xb[i],xb[i+1],yb[j],yb[j+1]
        ins=7
        top = strip_color(Y0+ins, Y0+ins+13, X0+ins, X1-ins, fg)
        bot = strip_color(Y1-ins-13, Y1-ins, X0+ins, X1-ins, fg)
        # fallbacks
        if top is None: top = strip_color(Y0+2, Y0+18, X0+2, X1-2, fg)
        if bot is None: bot = strip_color(Y1-18, Y1-2, X0+2, X1-2, fg)
        if top is None:
            # horizontal expansion
            top = strip_color(Y0+ins, Y0+ins+13, X0-60, X1+60, fg)
        if bot is None:
            bot = strip_color(Y1-ins-13, Y1-ins, X0-60, X1+60, fg)
        cells.append({'i':i,'j':j,'x':X0,'y':Y0,'w':round(X1-X0,2),'h':round(Y1-Y0,2),'top':top,'bot':bot})

# fill any remaining None using neighbours
for idx,c in enumerate(cells):
    for key in ('top','bot'):
        if c[key] is None:
            cand=[cells[k][key] for k in (idx-1,idx+1,idx-len(xb)+1,idx+len(xb)-1) if 0<=k<len(cells) and cells[k][key]]
            c[key]=cand[0] if cand else [255,255,255]

for c in cells:
    avg=[(c['top'][k]+c['bot'][k])/2 for k in range(3)]
    c['white'] = all(v>=205 for v in avg)
    c['lum'] = round(sum(avg)/3)
    if c['top'] is None or c['bot'] is None: print('MISSING', c['i'], c['j'])

json.dump({'W':W,'H':H,'xb':xb,'yb':yb,'cells':cells}, open('grid.json','w'), separators=(',',':'))

# ---------- preview ----------
prev=Image.new('RGB',(W,H),(20,0,4))
d=ImageDraw.Draw(prev)
for c in cells:
    x0_,y0_=int(c['x']),int(c['y']); x1_,y1_=int(c['x']+c['w'])+1,int(c['y']+c['h'])+1
    for y in range(y0_,min(y1_,H)):
        t=(y-y0_)/max(1,y1_-y0_-1)
        col=tuple(int(c['top'][k]+(c['bot'][k]-c['top'][k])*t) for k in range(3))
        d.line([(x0_,y),(x1_,y)],fill=col)
# sprites
sm=Image.open('snowman.png').convert('RGBA'); smeta=json.load(open('sprites.json'))['snowman']
prev.paste(sm,(smeta['x'],smeta['y']),sm)
for L in json.load(open('sprites.json'))['letters']:
    li=Image.open(L['file']).convert('RGBA'); prev.paste(li,(L['x'],L['y']),li)
prev.save('preview_full.png')
print('done', len(cells))
