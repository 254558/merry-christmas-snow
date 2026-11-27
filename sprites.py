from PIL import Image
import numpy as np, json

SRC='/Users/zhangshuai/.zcode/cli/image-cache/sess_f1410911-3d38-4a7d-a9b7-d259307a7fb4/image-2f325ef1f65f0184f1bcbffe82a12705.png'
im = Image.open(SRC).convert('RGB')
a = np.asarray(im).astype(np.float64)
H,W = a.shape[:2]

# ---------- snowman: tight crop above snow line ----------
cx0,cx1,cy0,cy1 = 550,632,1480,1589   # includes ~4px margin
crop = a[cy0:cy1, cx0:cx1]
r,g,b = crop[:,:,0],crop[:,:,1],crop[:,:,2]
cream = g>170
orange = (r>170)&(g>75)&(b<105)
brown  = (r>85)&(r<185)&(g>45)&(g<150)&(b<105)
hat    = (np.abs(r-g)<15)&(np.abs(b-g)<20)&(g>28)&(g<155)
body = cream|orange|brown|hat
# feather using green channel, suppress pink seam pixels
alpha = np.clip((g-20)/36.0, 0, 1)
alpha = np.where(body, alpha, 0)
seam = (r-g>22)&(b-g>4)&(g<85)
alpha = np.where(seam, 0, alpha)
out = np.dstack([crop, alpha*255]).astype(np.uint8)
Image.fromarray(out).save('snowman.png')
snow_meta = {'x':cx0,'y':cy0,'w':cx1-cx0,'h':cy1-cy0}
print('snowman', snow_meta)

# ---------- letters ----------
ty0, ty1 = 1670, 1702
reg2 = a[ty0:ty1, 350:850]
mask2 = (reg2[:,:,0] > 60) & (reg2[:,:,0] < 210) & (reg2[:,:,1] < 90) & (reg2[:,:,2] < 90)
cols = mask2.sum(axis=0)
runs=[]; inrun=False
for i,c in enumerate(cols):
    if c>0 and not inrun: start=i; inrun=True
    if c==0 and inrun: runs.append((start+350, i-1+350)); inrun=False
if inrun: runs.append((start+350, len(cols)-1+350))
merged=[]
for r_ in runs:
    if merged and r_[0]-merged[-1][1] <= 3: merged[-1]=(merged[-1][0], r_[1])
    else: merged.append(r_)

letters=[]
for idx,(lx0,lx1) in enumerate(merged):
    sub = mask2[:, lx0-350:lx1-350+1]
    yy = np.where(sub.any(axis=1))[0]
    ly0, ly1 = int(yy.min()+ty0), int(yy.max()+ty0)
    x0p, x1p = max(0,lx0-2), min(W,lx1+3)
    y0p, y1p = max(0,ly0-2), min(H,ly1+3)
    crop = a[y0p:y1p, x0p:x1p]
    lum = 0.299*crop[:,:,0] + 0.587*crop[:,:,1] + 0.114*crop[:,:,2]
    alpha = np.clip((234 - lum) / 172.0, 0, 1)
    red = np.zeros_like(crop); red[:,:,0]=158; red[:,:,1]=13; red[:,:,2]=33
    rgba = np.dstack([red, alpha*255]).astype(np.uint8)
    fn=f'letter_{idx}.png'
    Image.fromarray(rgba).save(fn)
    letters.append({'file':fn,'x':int(x0p),'y':int(y0p),'w':int(x1p-x0p),'h':int(y1p-y0p)})

json.dump({'snowman':snow_meta,'letters':letters}, open('sprites.json','w'), indent=1)
print('letters', len(letters), letters[0], letters[-1])
