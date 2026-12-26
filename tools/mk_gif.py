# 把帧序列合成 GIF
import sys, os, glob
from PIL import Image

d = sys.argv[1]
out = sys.argv[2]
ms = int(sys.argv[3] if len(sys.argv) > 3 else 42)
files = sorted(glob.glob(os.path.join(d, 'f*.png')))
if not files:
    raise SystemExit('no frames in ' + d)
imgs = [Image.open(f).convert('RGB') for f in files]
# 裁掉上下的空白（保留动物 + 地面）
w, h = imgs[0].size
imgs = [im.crop((0, int(h * 0.10), w, int(h * 0.90))) for im in imgs]
# 统一调色板，避免每帧抖动
pal = imgs[0].quantize(colors=64, method=Image.MEDIANCUT)
frames = [im.quantize(palette=pal, dither=Image.NONE) for im in imgs]
frames[0].save(out, save_all=True, append_images=frames[1:], duration=ms, loop=0, optimize=True, disposal=2)
print('wrote', out, len(frames), 'frames', frames[0].size, os.path.getsize(out) // 1024, 'KB')
