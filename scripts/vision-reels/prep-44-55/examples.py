"""Rebuild the storyboard numbers from synthetic inputs (Python standard library only)."""
import json
import math
from itertools import permutations
from pathlib import Path


def yolo_cell(class_prob, dx):
    stride, grid = 8, (4, 3)
    cx, cy = (grid[0] + dx) * stride, (grid[1] - 0.5) * stride
    w, h = math.exp(math.log(2)) * stride, math.exp(math.log(3)) * stride
    corners = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    return dict(corners=corners, score=0.8 * class_prob)


def assignment():
    costs = [[1, 2], [2, 8], [6, 7]]
    # Positions in a permutation refer to ground truths. Its entries name the matched queries.
    def total(queries):
        return sum(costs[q][gt] for gt, q in enumerate(queries))
    choices = list(permutations(range(3), 2))
    best = min(choices, key=total)
    # Choose the cheapest remaining edge at each step, as a comparison.
    used = {}
    for _, q, gt in sorted((v, q, gt) for q, row in enumerate(costs) for gt, v in enumerate(row)):
        if gt not in used and q not in used.values():
            used[gt] = q
    greedy = [used[0], used[1]]
    return dict(costs=costs, greedy=greedy, greedyCost=total(greedy), best=best, bestCost=total(best))


def area(box):
    x1, y1, x2, y2 = box
    return max(0, x2 - x1) * max(0, y2 - y1)


def iou(a, b):
    overlap = area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])])
    return overlap / (area(a) + area(b) - overlap)


def box_scores(pred):
    target = (0, 0, 10, 10)
    x1, y1, x2, y2 = pred
    j = iou(target, pred)
    rho2 = ((x1 + x2) / 2 - 5) ** 2 + ((y1 + y2) / 2 - 5) ** 2
    # All three candidate boxes are completely enclosed by the target.
    diou = j - rho2 / (10**2 + 10**2)
    v = 4 / math.pi**2 * (math.pi / 4 - math.atan((x2 - x1) / (y2 - y1))) ** 2
    return dict(box=pred, iou=j, giou=j, diou=diou, ciou=diou - v**2 / (1 - j + v))


def panoptic():
    # IDs 1 and 2 are touching cups; 0 is table (stuff).
    ids = [[0, 0, 0, 0, 0], [0, 1, 1, 2, 0], [0, 1, 2, 2, 0], [0, 0, 0, 0, 0]]
    return dict(panopticIds=ids, semantic=[['컵' if i else '탁자' for i in row] for row in ids])


def optical_flow():
    candidates = [(2, 0), (2, 1)]
    def solutions(observations):
        return [(u, v) for u, v in candidates if all(gx*u + gy*v + gt == 0 for gx, gy, gt in observations)]
    edge = [(1, 0, -2)]
    return dict(edge=solutions(edge), corner=solutions(edge + [(0, 1, -1)]))


def ray(parts):
    sigma, length = math.log(2), 1
    alpha = -math.expm1(-sigma * length / parts)
    transmittance, red_weights = 1, []
    for _ in range(parts):
        red_weights.append(transmittance * alpha)
        transmittance *= 1 - alpha
    return dict(alpha=alpha, redWeights=red_weights, finalRGB=[sum(red_weights), 0, transmittance])


def lora():
    x, a, b, scale = [3, 1], [1, -1], [2, 1], 0.5
    w0 = [[1, 0], [0, 1]]
    def dot(row, vector):
        return sum(s * t for s, t in zip(row, vector))
    separate = [dot(row, x) + scale * bk * dot(a, x) for row, bk in zip(w0, b)]
    merged = [[v + scale * bk * ak for v, ak in zip(row, a)] for row, bk in zip(w0, b)]
    return dict(separate=separate, mergedMatrix=merged, mergedOutput=[dot(row, x) for row in merged])


def dino(locals_count):
    teacher = ['G1', 'G2']
    student = teacher + [f'L{i + 1}' for i in range(locals_count)]
    return [(t, s) for t in teacher for s in student if t != s]


def sae(code, penalty=0.1):
    a, b, c = code
    reconstruction = [a + c / math.sqrt(2), b + c / math.sqrt(2)]
    l1 = sum(abs(v) for v in code)
    error = sum((v - 1)**2 for v in reconstruction)
    return dict(code=code, reconstruction=reconstruction, squaredError=error, l1=l1, penalty=penalty, loss=error + penalty*l1)


def examples():
    track = (10, 10, 30, 30)
    near, far = (11, 10, 31, 30), (45, 10, 65, 30)
    def projection(width, depth):
        return dict(width=width, depth=depth, pixels=800*width/depth)
    def gradient(skip):
        # Positive inputs keep the output ReLU active for both functions.
        derivative = 0.2 + int(skip)
        x, h = 1, 1e-5
        def block(value):
            return max(0, derivative * value)
        approx = (block(x + h) - block(x - h)) / (2*h)
        return dict(oneBlock=derivative, twoBlocks=derivative**2, finiteDifference=approx)
    return {
        44: dict(base=yolo_cell(0.75, 0.25), lowerClass=yolo_cell(0.50, 0.25), move=yolo_cell(0.75, 0.75)),
        45: assignment(),
        46: dict(track=track, near=near, nearScore=0.32, nearIoU=iou(track, near),
                 far=far, farScore=0.28, farIoU=iou(track, far)),
        47: panoptic(),
        48: dict(center=box_scores((2, 2, 8, 8)), corner=box_scores((0, 0, 6, 6)),
                 wide=box_scores((0.5, 3, 9.5, 7))),
        49: dict(near=projection(0.3, 3), far=projection(0.6, 6)),
        50: optical_flow(), 51: dict(one=ray(1), two=ray(2), incorrectBackground=(1-ray(1)["alpha"])**2),
        52: dict(branch=gradient(False), residual=gradient(True)), 53: lora(),
        54: dict(globalOnly=dino(0), withLocals=dino(2), teacherUpdate=0.9*0.60 + 0.1*0.80),
        55: dict(axes=sae((1, 1, 0)), diagonal=sae((0, 0, math.sqrt(2))),
                 short=sae((0, 0, 1)), largePenaltyShort=sae((0, 0, 1), 1),
                 largePenaltyExact=sae((0, 0, math.sqrt(2)), 1)),
    }


if __name__ == '__main__':
    Path(__file__).with_name('examples.json').write_text(
        json.dumps(examples(), indent=2, ensure_ascii=False) + '\n', encoding='utf-8'
    )
