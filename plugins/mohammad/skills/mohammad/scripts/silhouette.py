"""Cut a person out of a photo with a plain light background and return their outline as an SVG path.

Usage: python3 silhouette.py <photo> <out.json> [--preview preview.png]
Output JSON: w, h (photo size), d (SVG path), n (point count), top, hpx (placement in a 1080x1920 frame).
"""
import sys, json
import cv2, numpy as np

def main():
    src, out = sys.argv[1], sys.argv[2]
    prev = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None
    im = cv2.imread(src, cv2.IMREAD_UNCHANGED)
    if im is None:
        sys.exit(f'cannot read {src}')
    if im.ndim == 3 and im.shape[2] == 4:            # transparent PNG: composite on white
        a = im[..., 3:4].astype(np.float32) / 255
        im = (im[..., :3] * a + 255 * (1 - a)).astype(np.uint8)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    h, w = g.shape
    # background = light pixels connected to the image border
    light = (g > 238).astype(np.uint8)
    _, lab = cv2.connectedComponents(light, connectivity=4)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bg = np.isin(lab, border) & (light == 1)
    fg = (~bg).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    fg = cv2.morphologyEx(cv2.morphologyEx(fg, cv2.MORPH_OPEN, k), cv2.MORPH_CLOSE, k)
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    if n < 2:
        sys.exit('no person found: the photo needs a plain white/light background')
    fg = ((lab == 1 + np.argmax(st[1:, 4])) * 255).astype(np.uint8)
    cs, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)
    cover = cv2.contourArea(c) / (w * h)
    if cover > 0.9 or cover < 0.05:
        print(f'WARNING: silhouette covers {cover:.0%} of the photo; background may not be plain enough', file=sys.stderr)
    ap = cv2.approxPolyDP(c, 1.6, True)[:, 0, :]
    ap = np.roll(ap, -int(np.argmin(ap[:, 1])), axis=0)   # start drawing at the top of the head
    d = 'M' + ' L'.join(f'{x} {y}' for x, y in ap) + 'Z'
    ks = 1080 / w
    top = round(420 - ap[:, 1].min() * ks)                 # head top lands at y≈420
    json.dump({'w': w, 'h': h, 'd': d, 'n': len(ap), 'top': top, 'hpx': round(h * ks)}, open(out, 'w'))
    if prev:
        fill = np.full_like(fg, 255); cv2.drawContours(fill, [c], -1, 0, -1)
        cv2.imwrite(prev, cv2.resize(fill, (w // 4, h // 4)))
    print(f'silhouette: {len(ap)} points, covers {cover:.0%}')

if __name__ == '__main__':
    main()
