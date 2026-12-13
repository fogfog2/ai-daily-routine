"""Deterministic RGB illustration, not image-model samples."""
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

SIZE = (250, 126)
SEG = {"0":"ab cdef".replace(" ",""), "2":"abged","4":"fgbc"}
GEOM=[(3,0,16,3),(16,3,19,15),(16,18,19,30),(3,30,16,33),(0,18,3,30),(0,3,3,15),(3,15,16,18)]
def digits(draw,s,color):
    for i, c in enumerate(s):
        x=63+i*26; y=36
        if c==":":
            for dy in (10,23):
                draw.ellipse((x+7,y+dy,x+11,y+dy+4),fill=color)
        else:
            for label,(l,t,r,b) in zip("abcdefg",GEOM):
                draw.rounded_rectangle((x+l,y+t,x+r,y+b),1,fill=color if label in SEG[c] else "#27332b")

def housing():
    w,h=SIZE
    X,Y=np.meshgrid(np.arange(w),np.arange(h))
    grain=np.random.default_rng(914).integers(-6,7,(h,w))
    glow=np.clip(26-(abs(X-62)+Y)/9,0,26)
    z=np.clip(23+glow+grain,0,255).astype(np.uint8)
    bg=Image.fromarray(np.stack((z+9,z+4,z),axis=2))
    d=ImageDraw.Draw(bg)
    d.rounded_rectangle((17,12,233,115),16,fill="#303d41",outline="#829092",width=2)
    d.rounded_rectangle((34,23,216,82),10,fill="#1b241f",outline="#526260",width=2)
    for x in (79,112,145):
        d.rounded_rectangle((x,93,x+22,104),4,fill="#59696a",outline="#778787")
        d.line((x+5,94,x+17,94),fill="#afbab7",width=1)
    d.ellipse((182,93,190,101),fill="#45a08d")
    return bg

def paint(base, s, color):
    o=base.copy(); digits(ImageDraw.Draw(o),s,color); return o

@lru_cache(maxsize=1)
def panels():
    base=housing()
    src=paint(base,"00:24","#a8e284")
    wrong=paint(base,"00:20","#a8e284")
    draft=paint(base,"00:04","#dcff90")
    # Replace only the one affected digit. Preserve the other digit strokes.
    box=(141,36,161,70) # index 3 starts at x=141
    patch=src.copy(); patch.paste(draft.crop(box),box)
    clean=paint(base,"00:04","#a8e284")
    r=np.asarray(src).astype(np.int16); q=np.asarray(patch).astype(np.int16)
    raw=np.abs(r-q).sum(axis=2)>6  # mean of 3 channel differences >2
    raw_im=Image.fromarray(np.where(raw,255,0).astype(np.uint8))
    wide=raw_im.filter(ImageFilter.MaxFilter(13))
    alpha=np.asarray(wide.filter(ImageFilter.GaussianBlur(2))).astype(np.float32)/255
    # Illustrate local cleanup, deliberately simulate an out-of-mask decoded drift.
    decoded=np.minimum(np.asarray(clean).astype(np.int16)+5,255)
    result=np.uint8(np.rint((1-alpha[...,None])*r+alpha[...,None]*decoded))
    protected=(alpha==0)
    assert raw.any() and np.count_nonzero(raw)<np.count_nonzero(alpha)
    assert np.array_equal(result[protected],r[protected])
    assert not np.array_equal(decoded[protected],r[protected])
    mask=np.empty_like(result); mask[:]=(18,27,34);mask[np.asarray(wide)>0]=(61,100,96);mask[raw]=(130,255,193)
    return src,wrong,patch,Image.fromarray(mask),Image.fromarray(result),int(protected.sum())
