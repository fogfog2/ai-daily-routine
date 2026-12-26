"""Reproduce the five controlled comparisons from one public USDA photograph."""
from pathlib import Path
import json
import cv2 as cv
import numpy as np

HERE = Path(__file__).resolve().parent
CENTER = (239.5, 239.5)
SIZE = (480,480)
ANCHOR = (276,213)


def transform(x, m):
    return np.asarray(x) @ m[:,:2].T + m[:,2]


def run(output):
    cv.setNumThreads(1)
    cv.setRNGSeed(71)
    cv.ocl.setUseOpenCL(False)
    photo = cv.imdecode(np.frombuffer((HERE/"strawberry.jpg").read_bytes(), np.uint8),cv.IMREAD_COLOR)
    h,w = photo.shape[:2]
    src = cv.resize(photo[(h-w)//2:(h+w)//2], SIZE, interpolation=cv.INTER_AREA)
    gray = cv.cvtColor(src,cv.COLOR_BGR2GRAY)
    arrays = dict(source=src, gray=gray)
    results = {str(n):[] for n in range(71,76)}

    def warp(m):
        return cv.warpAffine(src,m,SIZE,borderMode=cv.BORDER_REFLECT_101)

    def save(n, param, image, points, true, pred, keep=None, valid=None, **stats):
        a = results[str(n)]
        arrays[f"frame{n}_{len(a)}"] = image
        err = np.linalg.norm(pred-true,axis=1)
        if keep is None:
            keep = np.ones(len(err),bool)
        if valid is None:
            valid = np.ones(len(err),bool)
        good = keep & (err <= 3) & valid
        a.append(dict(param=param, total=len(err), kept=int(keep.sum()), correct=int(good.sum()),
                      wrong=int(keep.sum()-good.sum()), **stats,
                      points=points.tolist(), target=true.tolist(), output=pred.tolist(),
                      keptMask=keep.tolist(),valid=valid.tolist(),error=err.tolist(),hit=good.tolist()))

    x,y = ANCHOR
    template = gray[y-30:y+31,x-30:x+31]
    arrays["template"]=template
    for angle in (0,10,25,45):
        m = cv.getRotationMatrix2D(CENTER,angle,1)
        img = warp(m)
        scores = cv.matchTemplate(cv.cvtColor(img,cv.COLOR_BGR2GRAY),template,cv.TM_CCOEFF_NORMED)
        arrays[f"corr{angle}"]=scores
        _,peak,_,location = cv.minMaxLoc(scores)
        points = np.array([ANCHOR])
        save(71,angle,img,points,transform(points,m),np.array([location])+30,peak=peak)

    for sigma in (0,1,2,4):
        image = cv.GaussianBlur(src,(0,0),sigma) if sigma else src
        g = cv.cvtColor(image,cv.COLOR_BGR2GRAY)
        response = cv.cornerHarris(g,5,3,.04)
        arrays[f"harris{sigma}"] = response
        possible = np.argwhere((response == cv.dilate(response,np.ones((3,3),np.uint8))) & (response>0))
        picks = []
        for row,col in sorted(possible,key=lambda rc:-response[tuple(rc)]):
            pt = np.array([col,row])
            if 38<=row<442 and 38<=col<442 and all(np.linalg.norm(pt-a)>=18 for a in picks):
                picks.append(pt)
            if len(picks)==32:
                break
        assert len(picks)==32
        new = arrays[f"picks{sigma}"] = np.array(picks)
        original = arrays["picks0"]
        near = np.linalg.norm(original[:,None]-new,axis=2).argmin(1)
        save(72,sigma,image,original,original,new[near])

    matrix = cv.getRotationMatrix2D(CENTER,35,1)
    rot = warp(matrix)
    orb = cv.ORB_create(nfeatures=400)
    k1,d1 = orb.detectAndCompute(gray,None)
    k2,d2 = orb.detectAndCompute(cv.cvtColor(rot,cv.COLOR_BGR2GRAY),None)
    pairs = cv.BFMatcher(cv.NORM_HAMMING).knnMatch(d1,d2,k=2)
    points = np.float32([k1[a.queryIdx].pt for a,b in pairs])
    guesses = np.float32([k2[a.trainIdx].pt for a,b in pairs])
    truth = transform(points,matrix)
    distances = np.array([[a.distance,b.distance] for a,b in pairs])
    arrays.update(descriptors1=d1,descriptors2=d2,distances=distances,rotation=matrix,
                  neighbors=np.array([[a.trainIdx,b.trainIdx] for a,b in pairs]))
    for ratio in (None,.9,.75,.55):
        mask = None if ratio is None else distances[:,0]<ratio*distances[:,1]
        save(73,ratio,rot,points,truth,guesses,mask)
    for threshold in (1,3,10,40):
        m,keep = cv.estimateAffinePartial2D(points,guesses,method=cv.RANSAC,
                      ransacReprojThreshold=threshold,maxIters=2000,confidence=.99,refineIters=0)
        residual = np.linalg.norm(guesses-transform(points,m),axis=1)
        arrays[f"residual{threshold}"]=residual
        save(74,threshold,rot,points,truth,guesses,keep.ravel().astype(bool),
             model=m.tolist(),centerError=float(np.linalg.norm(transform(CENTER,m)-CENTER)))

    shifted = warp(np.float32([[1,0,32],[0,1,0]]))
    for level in range(4):
        track,status,err = cv.calcOpticalFlowPyrLK(gray,cv.cvtColor(shifted,cv.COLOR_BGR2GRAY),
                          original.astype(np.float32),None,winSize=(21,21),maxLevel=level)
        save(75,level,shifted,original,original+[32,0],track,valid=status.ravel().astype(bool))
    output.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(output/"arrays.npz",**arrays)
    (output/"results.json").write_text(json.dumps(results,ensure_ascii=False,separators=(",",":")),"utf8")
    return results


if __name__=="__main__":
    import sys
    for n,rows in run(Path(sys.argv[1]) if len(sys.argv)>1 else HERE).items():
        for r in rows:
            print(n, r["param"], r["total"],r["kept"],r["correct"],r["wrong"],
                  r.get("peak",r.get("centerError","")),r["error"][0] if n=="71" else "")

