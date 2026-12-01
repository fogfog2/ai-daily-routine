"""Recreate the worked examples and the two ResNet-18 experiments for episodes 34–43."""
import argparse
import json
import math
from pathlib import Path

import torch
from PIL import Image
from torchvision.models import resnet18, ResNet18_Weights
from torchvision.transforms.functional import normalize, to_tensor

HERE = Path(__file__).resolve().parent


def model_examples(checkpoint):
    weights = ResNet18_Weights.IMAGENET1K_V1
    net = resnet18(weights=None if checkpoint else weights).eval()
    if checkpoint:
        net.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=True))
    photo = Image.open(HERE.parent / "art/gradcam/input.png").convert("RGB")
    x = normalize(to_tensor(photo), weights.transforms().mean, weights.transforms().std)[None]
    with torch.inference_mode():
        conv = net.conv1(x)
        original = net.bn1(conv)
        fused = torch.nn.utils.fuse_conv_bn_eval(net.conv1, net.bn1)(x)
    torch.testing.assert_close(original, fused, rtol=1e-4, atol=1e-5)
    # Choose the greatest disagreement in these two signed conv maps for a reproducible probe.
    first, second = conv[0, 0], conv[0, 1]
    row, col = divmod(int((first-second).abs().argmax()), first.shape[1])
    limit = float(torch.stack([first, second]).abs().max())
    for index, plane in enumerate([first, second]):
        unit = (plane / limit).clamp(-1, 1)
        rgb = torch.stack([30+222*unit.clamp_min(0), 31+155*unit.abs(), 38+210*(-unit).clamp_min(0)], dim=-1)
        Image.fromarray(rgb.round().byte().numpy()).save(HERE / f"filter-{index}.png")
    return {
        "34": dict(shape=list(conv.shape), row1=row+1, col1=col+1, values=[float(first[row,col]),float(second[row,col])], colorLimit=limit),
        "35": dict(shape=list(original.shape), maxAbsDifference=float((original-fused).abs().max()),
                   separate=float(original[0,0,row,col]), fused=float(fused[0,0,row,col]))
    }


def worked_examples():
    # All remaining results are deliberately small pedagogical inputs.
    stripes = torch.zeros(2, 1, 4, 4)
    stripes[0, 0, :, 0] = 1
    stripes[1, 0, :, 1] = 1
    pooled = torch.nn.functional.avg_pool2d(stripes, 2)
    assert torch.equal(pooled[0], pooled[1])
    w = torch.tensor([[.04,.08,.12],[4.,8.,12.]], dtype=torch.float64)
    def restored(scale):
        return ((w/scale).round().clamp(-127,127)*scale).tolist()
    def calibrated(bound):
        values = torch.tensor([.1,.2,.3,.4,7.0],dtype=torch.float64)
        recon = (values / bound * 255).round().clamp(0,255)*bound/255
        return dict(restored=recon.tolist(), typicalMAE=float((recon-values)[:4].abs().mean()), tailError=float((recon-values)[-1].abs()))
    def quant(v):
        return round(v/.25)*.25
    weight = .36
    updated = weight - .2*2*(quant(weight)-.5)
    def teacher(t):
        e=[math.exp(v/t) for v in [4,2,0]]
        return [v/sum(e) for v in e]
    def triplet(n):
        anchor, pos = [1,0], [.8,.6]
        ap, an = math.dist(anchor,pos)**2, math.dist(anchor,n)**2
        return dict(ap=ap, an=an, loss=max(0,ap-an+.5))
    query, lists = 4.9, [[2,3],[5.1,8,9]]
    def search(n):
        candidates=sum(lists[:n],[])
        return dict(count=len(candidates), hit=min(candidates,key=lambda v:abs(v-query)))
    def threshold(t):
        pos,neg = [.61,.77,.84,.93],[.42,.68,.74,.88]
        tp,fp = sum(v>=t for v in pos),sum(v>=t for v in neg)
        return dict(TP=tp, FP=fp, FN=len(pos)-tp, TN=len(neg)-fp)
    return {"36":dict(input=stripes[:,0].tolist(),pooled=pooled[:,0].tolist()),
            "37":dict(tensor=restored(w.abs().max()/127),channel=restored(w.abs().amax(1,keepdim=True)/127)),
            "38":dict(maximum=calibrated(8),clipped=calibrated(1)),
            "39":dict(before=weight,forward=quant(weight),updated=updated,newForward=quant(updated)),
            "40":dict(T1=teacher(1),T4=teacher(4)),
            "41":dict(easy=triplet([0,1]),near=triplet([.6,.8])),
            "42":dict(one=search(1),two=search(2)),
            "43":dict(at70=threshold(.70),at80=threshold(.80))}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--checkpoint",type=Path)
    args=p.parse_args()
    torch.set_num_threads(1)
    results={**model_examples(args.checkpoint),**worked_examples()}
    (HERE/"examples.json").write_text(json.dumps(results,indent=2)+"\n")
