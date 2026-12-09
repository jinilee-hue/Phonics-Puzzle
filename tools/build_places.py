"""Empty places for the Lesson 2-10 puzzle pictures: the Lesson 1 scenes (assets/scenes/<word>.jpg, the pastel toy world of
the playroom) with their m-object painted out, so a lesson pack's cut-out picture can sit where that object sat
(tools/build_pics.py). Matte = rembg birefnet-general on the scene; the mask grows 18 px and down over the object's contact
shadow; LaMa fills it at half size (a full-size fill of a hole this big leaves grey smudges), pasted back feathered.
mail and map are left out (their fill stays smudged).
-> assets/places/<place>.jpg (1200 x 1000, the puzzle frame)
U2NET_HOME=~/.cache/rembg uv run --with "rembg[cpu]" --with simple-lama-inpainting --with pillow --with numpy --with scipy python tools/build_places.py
"""
import pathlib
import numpy as np
import torch
from PIL import Image
from scipy import ndimage as ndi
from rembg import remove, new_session

_jit_load = torch.jit.load      # the LaMa checkpoint was saved on CUDA: load it on the CPU
torch.jit.load = lambda f, *a, **k: _jit_load(f, map_location='cpu')
from simple_lama_inpainting import SimpleLama  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCENES = ROOT / 'assets/scenes'
OUT = ROOT / 'assets/places'
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1200, 1000
PLACES = {  # place: the scene it is painted from
    'garden': 'man', 'doorway': 'mat', 'fireside': 'match', 'kitchen': 'meat', 'picnic': 'mice', 'party': 'milk',
    'window': 'mirror', 'park': 'mitt', 'jungle': 'monkey', 'sky': 'moon', 'playroom': 'mop', 'room': 'mouse',
    'bathroom': 'mouth', 'table': 'mug', 'forest': 'mushroom', 'dresser': 'mask',
}

matte = new_session('birefnet-general')
lama = SimpleLama(device=torch.device('cpu'))


def frame(im):
    """cover-crop to the puzzle's 6:5 frame (as build_pics.py does with the scenes)"""
    w0, h0 = im.size
    if w0 / h0 > W / H:
        nw = round(h0 * W / H); left = (w0 - nw) // 2; box = (left, 0, left + nw, h0)
    else:
        nh = round(w0 * H / W); top = (h0 - nh) // 2; box = (0, top, w0, top + nh)
    return im.crop(box).resize((W, H), Image.LANCZOS)


for place, scene in PLACES.items():
    im = Image.open(SCENES / f'{scene}.jpg').convert('RGB')
    m = np.asarray(remove(im, session=matte, only_mask=True)) > 76
    m = ndi.binary_dilation(m, iterations=18)
    down = m.copy()
    for k in range(1, 45, 3):                       # the contact shadow under the object
        down[k:] |= m[:-k]
    m = ndi.binary_dilation(down, iterations=6)
    small = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    mask = Image.fromarray((m * 255).astype(np.uint8))
    fill = lama(small, mask.resize(small.size, Image.NEAREST)).crop((0, 0, small.width, small.height)).resize(im.size, Image.LANCZOS)
    feather = Image.fromarray((ndi.gaussian_filter(m.astype(np.float32), 3) * 255).clip(0, 255).astype(np.uint8))
    frame(Image.composite(fill, im, feather)).save(OUT / f'{place}.jpg', quality=86, optimize=True)
    print(place, '<-', scene, f'{m.mean():.0%} filled', flush=True)
