"""The Lesson 2-10 scenes (user 2026-12-09: "단어마다 새로 만들어"): every word gets its own pastel toy-world scene, like the
Lesson 1 ones (assets/scenes/m*.jpg) — the lesson pack's picture, exactly as the pack draws it, standing in a place made for
that word.

The place = a background painted for the word by Figma AI image generation (model gpt-image-2.5-flare, 1200 x 1000
asked — it gives 1280 x 1024, cover-cropped here; prompt = prompt(w): STYLE + the word's SETTING + KEEP + NOBODY, printed by
--prompt). The generated files stay local in design/work/scene_bg/<w>.png (design/ is out of the repo).
Model pilot 2026-12-09 (duck, pencil, dig, soup with gemini-3.1-flash-image and gpt-image-2.5-flare, next to Lesson 1):
gemini gave thick plasticine texture on every wall and lawn, which the smooth pack pictures don't have; gpt-image-2.5-flare
gave the smooth soft render, window light and blurred depth of the Lesson 1 scenes.
The object is never generated — it is the pack's cut-out picture, set in here with a soft shadow: roughly centred, about
55-70 % of the frame high (SPOT says where each word's ground is and how big it stands; FLAT = lying on a surface or on a
wall, HANG = hung on a peg in its background, ground None = floating).
A picture cut off by its own edge (sip: a girl seen from the waist up, toe/hit/cut/dip: a hand or leg reaching in; cook:
FORCE_CUT, her apron ends in a straight line) keeps that edge on the frame's edge.
A pack picture that carries its own background (found, not named — own_background(): opaque corners, or more than
OWN_BG of its opaque part background to a salient-object matte, rembg birefnet-general cached in design/work/mattes) is
never pasted whole: the background is cut away (see: its plain white sky; nap: the window behind the cat) and the rest
stands in the scene like the others; a full background that isn't plain makes the picture the whole puzzle picture.

-> assets/scenes/<w>.jpg (1200 x 1000, the puzzle frame) — tools/build_pics.py then makes assets/pics/<w>.webp from it.
U2NET_HOME=~/.cache/rembg uv run --with "rembg[cpu]" --with pillow --with numpy --with scipy python tools/build_scenes.py [word ...]
  --bg DIR --out DIR   other background / output folders (the model pilot)
  --info   cut sides + own backgrounds only        --prompt   the background prompt of each word
(rembg runs only for a picture whose matte isn't cached yet)
"""
import argparse, hashlib, pathlib, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT = pathlib.Path.home() / 'Documents/Jini/2026/Phonics/phonics-kit'
sys.path.insert(0, str(KIT / 'tools'))
import lessons  # noqa: E402

W, H = 1200, 1000
MATTES = ROOT / 'design/work/mattes'
OWN_BG = 0.4    # this much of a transparent-cornered picture being background to the matte = it carries its own (2026-12-08:
                # nap 66 %; the next ones are pictures whose prop matters — dig's soil 29 %, sit's chair 20 % — and stay)

# the prompt each background was made with: STYLE + the word's SETTING + KEEP + NOBODY (prompt(w))
STYLE = ('Cute soft 3D clay-style render of a pastel toy-world scene for a preschool picture book: rounded chunky shapes, '
         'smooth matte plasticine surfaces, warm soft studio light, gentle soft shadows, a palette of cream, lilac, mint, '
         'peach and sky blue, gentle depth of field with the background softly blurred. Setting: ')
KEEP = (' Leave the centre foreground completely empty: an open {floor} where one object will be placed later; '
        'nothing stands in the middle of the picture.')
NOBODY = ' No text, no letters, no numbers, no people, no animals.'
# word: (its setting, the open place left for it). The object itself is never named, so the model doesn't draw it.
SETTING = {
    # L2 short a
    'ant': ('a sunny meadow seen close to the ground - flat soft brown earth and short fresh grass in the centre foreground, '
            'a few big round clover leaves and tiny pastel flowers at the far left and far right edges, a small round pebble '
            'at the right, a softly blurred green meadow and blue sky behind. No insects.', 'patch of soft earth'),
    'apple': ('a sunny orchard picnic - an empty pink-and-white checked picnic blanket on the grass fills the lower half, an '
              'empty little wicker basket at the far left edge, round green trees and a bright blue sky with puffy clouds '
              'behind.', 'picnic blanket'),
    'ax': ('a woodland clearing - flat open mossy ground in the centre foreground, a neat little stack of round cut logs at '
           'the far left edge, a low tree stump at the far right edge, rounded mint-green trees and soft sunbeams behind.',
           'patch of mossy ground'),
    'bag': ('a sunny entry hall at home - a soft round mint rug on a warm wooden floor in the centre foreground, a pair of '
            'small sneakers at the far right edge, a cream bench with a coat hook above it at the far left edge, a lavender '
            'wall and a round window behind.', 'rug'),
    'bat': ('a sunny school playground - a soft pastel rubber play floor in the centre foreground, the bottom of a rounded '
            'mint slide at the far left edge, a small white ball at the far right edge, a low fence and round trees behind, '
            'a blue sky.', 'play floor'),
    'cab': ('a cute pastel town street - a smooth empty light-grey road in the centre foreground, rounded pastel shop '
            'buildings with blank awnings and no signs behind, a round green tree and a lamp post at the far left and far '
            'right edges, a blue sky. No cars.', 'stretch of road'),
    'can': ('a park picnic table - the empty top of a mint-green wooden picnic table fills the lower half, a small paper plate '
            'with a sandwich at the far left edge, a little bunch of grapes at the far right edge, leafy trees and a sunny '
            'park behind.', 'table top'),
    'cap': ('a sunny park - the empty seat of a pastel-blue wooden park bench seen close up fills the lower half, a small '
            'soccer ball on the grass at the far right edge, flowers at the far left edge, round trees and a blue sky '
            'behind.', 'bench seat'),
    'cat': ('a cosy living room - a soft round lilac rug on a warm wooden floor in the centre foreground, a small peach '
            'armchair at the far left edge, a ball of pink yarn at the far right edge, a sunny window with cream curtains '
            'behind.', 'rug'),
    'fan': ('a summer veranda - the empty top of a low round cream table fills the lower half, a glass of lemonade at the far '
            'right edge, a small vase of pastel flowers at the far left edge, a sunny garden with flowers behind.',
            'table top'),
    'hat': ('a sunny beach - soft pale sand in the centre foreground, a small pastel sand bucket at the far left edge and a '
            'few seashells at the far right edge, a calm turquoise sea and a bright blue sky with puffy clouds behind.',
            'patch of sand'),
    'jam': ('a garden breakfast table - the empty top of a round table with a pink gingham cloth fills the lower half, a '
            'plate with a slice of bread at the far right edge, a small vase of daisies at the far left edge, a sunny flower '
            'garden behind.', 'table top'),
    'pan': ('a cosy pastel kitchen stove corner - the empty cream stove top fills the lower half, a small bottle of oil and a '
            'pepper grinder at the far left edge, a carton of eggs at the far right edge, cream wall tiles and a little '
            'shelf behind.', 'stove top'),
    'van': ('a sunny countryside road - a smooth empty road curving through soft green hills in the centre foreground, '
            'rounded trees and tiny pastel flowers at the far left and far right edges, a little farmhouse far away and a '
            'bright blue sky. No cars.', 'stretch of road'),
    # L3 s
    'saw': ('a sunny backyard workshop - the empty top of a light wooden workbench fills the lower half, a few cut wooden '
            'planks leaning at the far left edge, a little pile of wood shavings at the far right edge, a garden shed wall '
            'and trees behind.', 'workbench top'),
    'seal': ('a sunny seashore - smooth pale-grey rocks and a little sandy shore in the centre foreground, calm turquoise '
             'water with gentle waves behind, a small lighthouse far away and a bright blue sky.', 'flat rock'),
    'see': ('a wide bright blue sky with puffy white clouds and a soft pastel rainbow far away, gentle rounded green hills '
            'along the very bottom.', 'stretch of sky'),
    'sink': ('a bright pastel bathroom corner - a soft cream tiled floor in the centre foreground, a fluffy towel on a hook '
             'at the far left edge, a small potted plant and a wicker basket at the far right edge, lilac wall tiles and a '
             'round window behind. No bathtub, no sink, no toilet, no furniture against the back wall.', 'floor'),
    'sip': ('a cosy pastel breakfast nook seen at a child\'s eye level - a sunny window with cream curtains, a small shelf '
            'with pastel jars at the far left, a hanging plant at the far right, soft and blurred.',
            'space in front of the window'),
    'soap': ('a bright bathroom - the empty ledge of a cream bathtub fills the lower half, a toothbrush cup at the far left '
             'edge, a folded mint towel at the far right edge, a few floating soap bubbles, light blue tiles behind.',
             'ledge'),
    'sock': ('a sunny bedroom - a soft round peach rug on a wooden floor in the centre foreground, a closed wicker laundry '
             'basket at the far left edge, the corner of a bed with a lilac blanket at the far right edge, a window '
             'behind.', 'rug'),
    'soup': ('a cosy pastel kitchen - the empty cream counter top fills the lower half of the picture, seen from slightly '
             'above; a small wooden spoon rack and a folded peach tea towel at the far left edge, a tiny pot of green herbs '
             'at the far right edge; mint-green rounded wall tiles and a round-cornered window with blue sky behind, '
             'slightly blurred.', 'surface (the centre of the counter)'),
    'spoon': ('a dining table - the empty top of a cream table with a light-blue placemat fills the lower half, a small '
              'glass of orange juice at the far right edge, a little flower vase at the far left edge, a window with '
              'curtains behind.', 'placemat'),
    'sun': ('a wide pastel sky - soft blue sky with puffy white clouds, rounded green hills and a tiny cottage along the '
            'bottom; the sky has no sun in it.', 'stretch of sky in the upper middle'),
    # L4 t
    'table': ('a sunny dining room - an open warm wooden floor in the centre foreground, a small potted plant at the far '
              'left edge, a lavender wall with a round window and cream curtains behind. No furniture in the middle.',
              'floor'),
    'tail': ('a sunny backyard - open green lawn in the centre foreground, a small cream doghouse at the far left edge, a '
             'blue water bowl at the far right edge, flowers and a white picket fence behind.', 'lawn'),
    'ten': ('a birthday party - the empty top of a cream table fills the lower half, a small wrapped present at the far '
            'left edge, a party hat at the far right edge, pastel bunting and balloons on the lilac wall behind.',
            'table top'),
    'tent': ('a forest clearing by a calm lake - flat grass in the centre foreground, a ring of stones with a few logs at the '
             'far right edge, a small lantern at the far left edge, rounded pine trees, the lake and soft mountains behind, '
             'a blue sky. No tents, no buildings.', 'patch of grass'),
    'tie': ('a bedroom dresser - the empty top of a cream dresser fills the lower half, a neatly folded white shirt at the '
            'far left edge, a small round wooden box at the far right edge, a round mirror on a soft blue wall behind.',
            'dresser top'),
    'tiger': ('a pastel jungle - an open soft grassy clearing in the centre foreground, big rounded tropical leaves and '
              'pastel flowers at the far left and far right edges, tall soft trees and hanging vines behind.', 'clearing'),
    'toast': ('a breakfast table - the empty top of a cream table fills the lower half, a small toaster at the far left '
              'edge, a little butter dish at the far right edge, a sunny window behind.', 'table top'),
    'toe': ('a bright bathroom floor seen close up - a soft fluffy mint bath mat on cream tiles fills the lower half, a '
            'little bottle of bubble bath at the far right edge, the side of a white bathtub behind.', 'bath mat'),
    'toy': ('a cosy playroom - a soft round mint rug on the floor in the centre foreground, an empty cream toy chest at the '
            'far left edge, a window with curtains and a small shelf behind.', 'rug'),
    'tub': ('a sunny pastel bathroom - an open tiled floor in the centre foreground, a small stool with folded towels at the '
            'far left edge, a potted plant at the far right edge, mint wall tiles and a big round window behind. No '
            'bathtub, no sink, no toilet.', 'floor'),
    'turkey': ('a sunny farmyard - open soft dirt and grass in the centre foreground, a small hay bale at the far left edge, '
               'a wooden fence at the far right edge, a red barn far behind and a blue sky.', 'patch of ground'),
    'turtle': ('a garden stream - smooth flat pebbles and soft grass in the centre foreground, a little stream with lily '
               'pads behind, ferns at the far left and far right edges.', 'patch of grass'),
    # L5 p
    'paint': ('an art corner - the empty top of a low cream art table fills the lower half, a small easel with a blank '
              'canvas at the far left edge, a rolled sheet of paper at the far right edge, a sunny window behind; the '
              'canvas is blank.', 'table top'),
    'pat': ('a cosy living room - a soft round peach rug on a warm wooden floor in the centre foreground, a sofa with '
            'cushions behind, a potted plant at the far left edge.', 'rug'),
    'peach': ('a summer garden table - the empty top of a white rounded garden table fills the lower half, a glass pitcher '
              'of water at the far left edge, pink blossom trees and a sunny sky behind.', 'table top'),
    'pencil': ('the corner of a child\'s desk in a pastel bedroom - the empty top of a cream wooden desk with rounded edges '
               'fills the lower half of the picture, seen from slightly above; a small mint cup holding a few crayons at '
               'the far left edge and a closed lilac notebook at the far right edge; a soft lavender wall and a '
               'round-cornered window with blue sky and round green trees behind, slightly blurred.',
               'surface (the centre of the desk top)'),
    'pie': ('a kitchen windowsill - the empty wide cream windowsill fills the lower half, a pair of oven mitts at the far '
            'left edge, a small milk jug at the far right edge, an open window with a sunny garden behind.', 'windowsill'),
    'pop': ('a pastel party room - paper bunting along the top, a little confetti on the floor, a small wrapped gift at the '
            'far left edge, a party hat at the far right edge; the middle of the room is open. No balloons.',
            'space in the middle of the room'),
    'pot': ('a cosy kitchen - the empty cream counter top fills the lower half, a wooden cutting board with chopped carrots '
            'at the far left edge, a bunch of green onions at the far right edge, peach wall tiles and a window behind.',
            'counter top'),
    # L6 n
    'nail': ('a woodworking bench - the empty top of a light wooden plank on a workbench fills the lower half, a small '
             'wooden hammer at the far left edge, a few curly wood shavings at the far right edge, a pegboard wall with '
             'tools behind, softly blurred.', 'plank'),
    'nap': ('a cosy bedroom in the afternoon - a soft round lilac rug on the floor in the centre foreground, a small bedside '
            'lamp at the far left edge, a stack of soft cushions at the far right edge, warm sunlight from a window '
            'behind.', 'rug'),
    'nest': ('a big tree branch - a thick rounded brown branch running across the lower third of the picture with soft '
             'green leaves at both ends, the middle of the branch open and empty, a softly blurred blue sky and leafy '
             'forest behind. No birds.', 'middle of the branch'),
    'net': ('a flower meadow - soft green grass in the centre foreground, pastel wildflowers at the far left and far right '
            'edges, round trees and a blue sky with puffy clouds behind.', 'patch of grass'),
    'nose': ('a sunny flower garden - big soft pastel tulips and roses at the far left and far right edges, a softly '
             'blurred garden and blue sky behind; the centre is open air.', 'space of air in the middle'),
    'nut': ('an autumn forest floor - soft orange and brown fallen leaves and moss in the centre foreground, a few pinecones '
            'at the far left edge, autumn trees with orange and yellow leaves behind.', 'patch of fallen leaves'),
    # L7 short i
    'big': ('a sunny savanna - soft golden grass in the centre foreground, a round flat-topped acacia tree at the far left, '
            'a small waterhole at the far right, gentle hills and a blue sky behind.', 'patch of grass'),
    'fin': ('an underwater coral reef - soft turquoise sea water, pastel coral and swaying sea grass at the far left and far '
            'right edges, a sandy sea floor at the bottom, soft light rays from above and a few bubbles; the centre is '
            'open water. No fish.', 'stretch of water'),
    'fish': ('underwater in a calm garden pond - clear soft green-blue water, tall water plants and smooth pebbles at the far '
             'left and far right edges, lily pads floating at the surface along the top, soft light rays; the centre is '
             'open water. No fish.', 'stretch of water'),
    'hit': ('a sunny baseball field - green grass and a soft sandy-orange infield, a white base at the far right edge, a low '
            'rounded fence and round trees behind, a blue sky.', 'patch of field'),
    'inch': ('a classroom desk - the empty top of a light wooden school desk fills the lower half, a pastel pencil case at '
             'the far left edge, a small eraser at the far right edge, a blank green chalkboard and a window behind.',
             'desk top'),
    'ink': ('an old-fashioned writing desk - the empty top of a warm wooden desk fills the lower half, a sheet of blank '
            'paper at the far left edge, a small desk lamp at the far right edge, a soft cream wall with a bookshelf '
            'behind.', 'desk top'),
    'lip': ('a pretty pastel dressing room - a heart-shaped mirror and fairy lights on a soft pink wall, a little flower vase '
            'at the far right, soft and blurred; the centre is open.', 'space in the middle'),
    'pin': ('a sewing corner - the empty top of a cream sewing table fills the lower half, a spool of pink thread at the far '
            'left edge, a folded piece of flowery fabric at the far right edge, a sewing machine far behind, softly '
            'blurred.', 'table top'),
    'sit': ('a cosy classroom corner - an open warm wooden floor in the centre foreground, a small bookshelf at the far left '
            'edge, a potted plant at the far right edge, a sunny window behind. No chairs in the middle.', 'floor'),
    'tip': ('an art table seen close up - one blank white sheet of drawing paper lying flat in the middle of a cream table '
            'top that fills the lower half, a few crayons at the far left edge, a small paint jar at the far right edge, a '
            'sunny window behind.', 'sheet of paper'),
    # L8 c
    'cake': ('a pastel bakery counter - the empty cream counter top fills the lower half, a small vase of pink flowers at '
             'the far left edge, a stack of small plates at the far right edge, shelves with bread loaves softly blurred '
             'behind.', 'counter top'),
    'car': ('a sunny driveway - a smooth empty pale driveway in the centre foreground in front of a pastel house with a '
            'garage door, flower bushes at the far left and far right edges, a blue sky. No cars.', 'driveway'),
    'comb': ('a bathroom counter - the empty top of a cream bathroom counter fills the lower half, a little bottle of '
             'shampoo at the far left edge, a hair bow at the far right edge, a round mirror and soft lilac tiles behind.',
             'counter top'),
    'cook': ('a cosy pastel kitchen - an open tiled floor in the centre foreground, a cream stove with a little pot at the '
             'far left edge, shelves with jars at the far right edge, a window behind.', 'floor'),
    'cow': ('a sunny farm meadow - green grass in the centre foreground, a wooden fence and a hay bale at the far right edge, '
            'a red barn far behind at the left, rolling hills and a blue sky.', 'patch of grass'),
    'cup': ('a kids\' snack table - the empty top of a pastel table fills the lower half, a small water pitcher at the far '
            'left edge, a little plate of orange slices at the far right edge, a sunny wall with a window behind.',
            'table top'),
    'cut': ('a cosy kitchen table by a sunny window with a cream tablecloth, softly blurred.', 'table top'),
    # L9 f
    'fat': ('a sunny porch - a warm wooden deck floor in the centre foreground, a potted plant at the far left edge, a soft '
            'cushion at the far right edge, a garden and blue sky behind.', 'deck'),
    'feather': ('a breezy pastel meadow - soft grass along the bottom, a few dandelion seed puffs floating, a bright blue '
                'sky with puffy clouds; the centre is open air. No birds.', 'space of air in the middle'),
    'fit': ('a playroom floor - a soft pastel play mat in the centre foreground, a few plain wooden blocks at the far left '
            'edge, a toy shelf at the far right edge, a window behind.', 'play mat'),
    'foot': ('a soft green lawn seen close to the ground - short grass and little daisies in the centre foreground, a pair '
             'of small sandals at the far left edge, a garden with flowers and a blue sky behind.', 'patch of lawn'),
    'fork': ('a cosy dinner table - the empty top of a wooden table with a mint placemat fills the lower half, a small bowl '
             'of salad at the far left edge, a glass of water at the far right edge, warm lamp light behind.',
             'placemat'),
    # L10 d
    'dad': ('a sunny front garden of a pastel family house - a smooth stone path and lawn in the centre foreground, flower '
            'bushes at the far left and far right edges, the house with a round door behind.', 'path'),
    'desk': ('a child\'s study room - an open warm wooden floor in the centre foreground, a small bookshelf at the far left '
             'edge, a globe on a stand at the far right edge, a lavender wall and a window behind.', 'floor'),
    'dig': ('a sunny backyard garden - a flat open patch of soft green lawn in the centre foreground, a small peach watering '
            'can and a little row of sprouting seedlings at the far right edge, a white rounded picket fence, pastel '
            'flowers and round fluffy green trees behind, a bright blue sky with puffy white clouds.',
            'lawn (where one figure will be placed later)'),
    'dip': ('a cosy kitchen table by a sunny window, a cream wall and a small plant, softly blurred.', 'table top'),
    'dog': ('a sunny park - a soft green lawn and a curving sandy path in the centre foreground, a pastel park bench at the '
            'far left edge, a red ball at the far right edge, round trees and a blue sky behind.', 'lawn'),
    'doll': ('a girl\'s bedroom - a soft round pink rug on the floor in the centre foreground, a little pastel dollhouse at '
             'the far left edge, a small toy tea set at the far right edge, a window with curtains behind.', 'rug'),
    'door': ('a pastel hallway - a plain soft-yellow wall meeting a warm wooden floor, a coat rack at the far left edge, a '
             'small umbrella stand at the far right edge; the middle of the wall is empty. No doors.',
             'stretch of wall and floor'),
    'dry': ('a bright bathroom wall - soft mint wall tiles, a sunny window at the far right, a small laundry basket on the '
            'floor at the far left edge; the middle of the wall is empty.', 'stretch of wall'),
    'duck': ('the grassy edge of a small round pond on a sunny day - a soft mint-green grassy bank in the foreground, the calm '
             'light-blue pond with two round lily pads behind it, a few cattails and tiny pastel flowers at the far left '
             'and far right edges, round fluffy green trees and a bright blue sky with puffy white clouds in the '
             'distance. No birds.', 'flat patch of grass'),
}


def prompt(w):
    setting, floor = SETTING[w]
    return STYLE + setting + KEEP.format(floor=floor) + NOBODY


# where the word's picture stands in its scene (1200 x 1000 frame px): middle x, the ground line under it, the height it
# may fill and the width it may fill (fractions of the frame). Default: DEFAULT_SPOT. Ground None = it floats (the sun, a
# fish in the water, lips): its middle at the 5th value (default FLOAT_Y), no shadow.
DEFAULT_SPOT = (600, 880, .62, .70)
FLOAT_Y = 480
SPOT = {    # set by looking at each composite (2026-12-09): the table top / floor of that background, the object kept on it
    'pencil': (580, 770, .56, .66),
    'pan': (600, 830, .55, .62), 'soap': (600, 860, .5, .6), 'soup': (600, 850, .55, .66), 'ten': (640, 870, .56, .6),
    'nut': (600, 880, .52, .6), 'pie': (600, 840, .5, .66), 'sit': (600, 900, .7, .7), 'door': (600, 655, .62, .5),
    'pop': (600, None, .56, .6, 470),
    # lying flat on the surface (FLAT)
    'paint': (600, 930, .46, .56), 'comb': (600, 900, .46, .56), 'fork': (600, 920, .42, .5), 'spoon': (600, 920, .42, .5),
    'saw': (600, 920, .4, .62), 'pin': (600, 920, .46, .5), 'net': (600, 920, .46, .58), 'ax': (600, 910, .56, .56),
    'bat': (600, 920, .56, .6), 'inch': (600, 860, .3, .66), 'dry': (600, None, .6, .62, 470),
}
# hung on a wall peg drawn in its background: the peg (frame px, measured on design/work/scene_bg/<w>.png) goes through the
# loop at the picture's top (the tie's knot loop), the picture hangs down to `bottom`, and the peg is drawn again in front
HANG = {'tie': {'peg': (600, 136), 'r': 34, 'bottom': 730}}
FLAT = {'paint', 'comb', 'fork', 'spoon', 'saw', 'pin', 'net', 'ax', 'bat', 'inch', 'dry', 'tie'}
FORCE_CUT = {'cook': {'B'}}       # a figure that ends in a straight line above the picture's own edge (the cook's apron)
HAZE = .05      # more than this of a cut-out faintly see-through (alpha 3-60) = a haze around it, dropped (dehaze)


def cover(im):
    """cover-crop to the puzzle frame (6:5), keeping the middle"""
    w0, h0 = im.size
    if abs(w0 / h0 - W / H) < 1e-3:
        box = (0, 0, w0, h0)
    elif w0 / h0 > W / H:
        nw = round(h0 * W / H); left = (w0 - nw) // 2; box = (left, 0, left + nw, h0)
    else:
        nh = round(w0 * H / W); top = (h0 - nh) // 2; box = (0, top, w0, top + nh)
    return im.crop(box).resize((W, H), Image.LANCZOS)


_session = None


def subject_matte(obj):
    """the salient-object matte (0..1) of a pack picture laid on white — rembg birefnet-general, cached by content"""
    global _session
    f = MATTES / f"{hashlib.md5(obj.tobytes()).hexdigest()[:16]}.png"
    if not f.exists():
        from rembg import remove, new_session
        _session = _session or new_session('birefnet-general')
        flat = Image.new('RGBA', obj.size, (255, 255, 255, 255)); flat.alpha_composite(obj)
        MATTES.mkdir(parents=True, exist_ok=True)
        remove(flat.convert('RGB'), session=_session, only_mask=True).save(f)
    return np.asarray(Image.open(f).convert('L')).astype(np.float32) / 255


def own_background(obj):
    """a pack picture with a background of its own -> (the picture without it, why), else (obj, None).
    - opaque corners = a full background: a plain one (the border mostly one colour, like see's white sky) is cut away
      from the edges in (flood fill of that colour), anything else can't be cut;
    - else the salient-object matte: when more than OWN_BG of the opaque part is background to it, the background parts
      that sit ABOVE the subject (behind it — nap's window) are cut away; the ones under it (the bed, a chair, a plate:
      what the subject rests on) stay."""
    rgb = np.asarray(obj.convert('RGB')).astype(np.int16)
    A = np.asarray(obj.getchannel('A')).astype(np.float32) / 255
    solid = A > .5
    corners = sum(bool(solid[y, x]) for y in (0, -1) for x in (0, -1))
    if corners >= 2:
        # a plain background = one flat colour reaching in from the edges: try each corner's colour, keep the largest
        # flood that is flat (a textured one — grass — is the picture, not its background)
        best = None
        for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1)):
            col = rgb[y, x]
            lab, _ = ndi.label((np.abs(rgb - col).max(axis=2) < 26) & solid)
            edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
            fill = np.isin(lab, list(edge))
            if fill.mean() > .12 and rgb[fill].std(axis=0).max() < 14 and (best is None or fill.mean() > best[0].mean()):
                best = (fill, col)
        if best is None:
            return obj, 'its own full background (not plain: used whole)'
        bgm, col = best
        why = f'{corners} opaque corners, a plain {"white" if col.min() > 230 else "flat"} background ({bgm.mean():.0%}) cut'
    else:
        m = subject_matte(obj)
        own = solid & (m < .5)
        part = float(own.sum() / max(1, solid.sum()))
        if part <= OWN_BG:
            return obj, None
        subj_y = np.nonzero(m >= .5)[0].mean()
        lab, n = ndi.label(ndi.binary_opening(own, iterations=3))
        bgm = np.zeros_like(own)
        for i in range(1, n + 1):
            ys = np.nonzero(lab == i)[0]
            if len(ys) > own.size * .002 and ys.mean() < subj_y:
                bgm |= lab == i
        bgm = ndi.binary_dilation(bgm, iterations=4) & (A > .01) & (m < .5)    # (with the frame's soft outline)
        why = f'{part:.0%} of it background to the matte, the part above the subject cut'
    keep = 1 - ndi.gaussian_filter(bgm.astype(np.float32), 1.2)
    cut = obj.copy()
    cut.putalpha(Image.fromarray((A * keep * 255).round().clip(0, 255).astype(np.uint8)))
    return cut, why


def cut_sides(a):
    """the sides where the picture runs off its own edge (a hand reaching in, a girl seen from the waist up)"""
    return {s for s, v in (('T', a[0].mean()), ('B', a[-1].mean()), ('L', a[:, 0].mean()), ('R', a[:, -1].mean())) if v > .03}


def shadow(frame_a, mode):
    """a soft shadow for a placed picture (frame_a = its alpha in frame px, 0..1).
    'stand': on the ground under it — a soft cast shadow as wide as its lowest part (the feet, the legs, a pencil's tip),
    squashed flat around its base, and a tight dark contact shadow under the parts that touch;
    'flat': lying on a surface seen from above (a fork on a placemat) or hung on a wall — a soft drop shadow of its
    whole shape, a little below it."""
    ys, xs = np.nonzero(frame_a > .5)
    if not len(ys) or not mode:
        return np.zeros_like(frame_a)
    top, base = ys.min(), ys.max()
    h = base - top + 1
    if mode == 'flat':
        d = max(8, int(h * .025))
        out = np.zeros_like(frame_a)
        out[d:] = frame_a[:-d]
        return np.clip(ndi.gaussian_filter(out, max(6, h * .02)) * .34 + ndi.gaussian_filter(out, max(16, h * .06)) * .14, 0, .5)
    out = np.zeros_like(frame_a)
    # cast: the width of its lowest 30 %, as a flat band around the base
    prof = (frame_a[base - int(h * .3):base + 1] > .5).any(axis=0).astype(np.float32)
    band = max(10, int(h * .09))
    y0 = max(0, base - band // 2)
    y1 = min(H, base + band // 2 + 1)
    out[y0:y1] = np.maximum(out[y0:y1], prof[None, :] * .42)
    out = ndi.gaussian_filter(out, (band * .55, max(8, h * .035)))
    # contact: the lowest 4 % of the picture (feet, legs, the bottom of a pot), flattened onto the base line
    low = frame_a[max(0, base - int(h * .04)):base + 1].max(axis=0)
    c = np.zeros_like(frame_a)
    c[max(0, base - 6):min(H, base + 3)] = ndi.grey_dilation(low, size=9)[None, :] * .45
    c = ndi.gaussian_filter(c, (5, 9))
    return np.clip(out + c, 0, .7)


def dehaze(obj):
    """a cut-out with a faint haze left around it (pat: a pale cloud behind the cat; tail, tub: a white glow) -> the haze
    dropped, so it doesn't show as a light patch on the scene. Clean cut-outs are left as they are."""
    a = np.asarray(obj.getchannel('A')).astype(np.float32)
    if ((a > 3) & (a < 60)).mean() <= HAZE:
        return obj
    out = obj.copy()
    out.putalpha(Image.fromarray((np.clip((a - 50) / 205, 0, 1) * 255).round().astype(np.uint8)))
    return out


def compose(bg, png, word, info=None):
    """the pack's picture standing in its own scene -> RGB 1200 x 1000"""
    src = Image.open(png).convert('RGBA')
    obj, why = own_background(src)
    obj = dehaze(obj)
    if info is not None:
        info['own'] = why
    a = np.asarray(obj.getchannel('A')) > 128
    if why and (a.mean() < .05 or 'used whole' in why):       # can't be cut: the picture itself is the puzzle picture
        return cover(src.convert('RGB'))
    real = cut_sides(a)
    cut = real | FORCE_CUT.get(word, set())
    if info is not None:
        info['cut'] = ''.join(sorted(cut))
    if a.mean() > .99:                                        # a whole picture of its own, nothing to see through
        return cover(obj.convert('RGB'))
    if word in HANG:
        return hang(bg, obj, HANG[word])
    spot = SPOT.get(word, DEFAULT_SPOT)
    cx, ground, hf, wf = spot[:4]
    cy = spot[4] if len(spot) > 4 else FLOAT_Y
    mh, mw = H * hf, W * wf
    x0, y0, x1, y1 = obj.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    if 'L' in real: x0 = 0
    if 'R' in real: x1 = obj.width
    if 'T' in real: y0 = 0
    if 'B' in real: y1 = obj.height
    bw, bh = x1 - x0, y1 - y0
    if len(cut) == 4:                                         # touching every side (see, its sky cut away): fill the frame
        s = max(W / bw, H / bh)
    elif 'L' in cut and 'R' in cut:
        s = W / bw
    elif 'T' in cut and 'B' in cut:
        s = H / bh
    elif 'T' in cut and ground:                               # reaching down from the top edge onto the ground
        s = min(ground / bh, mw * 1.15 / bw)
    else:
        s = min(mw / bw, (mh * 1.25 if cut else mh) / bh)
    w, h = round(bw * s), round(bh * s)
    # a cut side on the frame's side, else on the scene's ground
    x = 0 if 'L' in cut and 'R' not in cut else W - w if 'R' in cut and 'L' not in cut else round((W - w) / 2) if 'L' in cut else round(cx - w / 2)
    if len(cut) == 4: y = round((H - h) / 2)
    elif 'T' in cut and 'B' not in cut: y = 0
    elif 'B' in cut: y = H - h
    elif ground is None: y = round(cy - h / 2)
    else: y = ground - h
    if not cut:
        x = max(24, min(W - 24 - w, x)); y = max(24, y)
    o = obj.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); layer.alpha_composite(o, (x, y))
    return finish(bg, layer, 'flat' if word in FLAT else
                  'stand' if ground is not None and 'B' not in cut and cut not in ({'L'}, {'R'}) else None)


def finish(bg, layer, mode):
    """the scene with the placed picture (layer, RGBA frame) and its shadow"""
    fa = np.asarray(layer.getchannel('A')).astype(np.float32) / 255
    sh = shadow(fa, mode)
    base = np.asarray(bg.convert('RGB')).astype(np.float32)
    shade = np.array([.42, .40, .48], np.float32)             # the surface itself, darker and a little lilac (L1's shadows)
    base = base * (1 - sh[..., None] * (1 - shade))
    out = Image.fromarray(base.round().clip(0, 255).astype(np.uint8)).convert('RGBA')
    out.alpha_composite(layer)
    return out.convert('RGB')


def hang(bg, obj, spec):
    """a picture with a loop at its top (the tie) hung on the background's wall peg"""
    a = np.asarray(obj.getchannel('A')) > 128
    ys, xs = np.nonzero(a)
    top, bot = ys.min(), ys.max()
    holes = ndi.binary_fill_holes(a) & ~a
    holes[top + int((bot - top) * .3):] = False                # the loop = the largest hole in its top 30 %
    lab, n = ndi.label(holes)
    i = 1 + int(np.argmax(ndi.sum(holes, lab, range(1, n + 1))))
    hy, hx = np.nonzero(lab == i)
    px, py = spec['peg']
    s = (spec['bottom'] - (py - spec['r'] * .6)) / (bot - hy.min())
    x0, y0 = xs.min(), top
    w, h = round((xs.max() - x0 + 1) * s), round((bot - top + 1) * s)
    x = round(px - (hx.mean() - x0) * s)
    y = round(py - spec['r'] * .6 - (hy.min() - y0) * s)  # the loop's inside top rests on the peg
    o = obj.crop((x0, y0, xs.max() + 1, bot + 1)).resize((w, h), Image.LANCZOS)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); layer.alpha_composite(o, (x, y))
    out = finish(bg, layer, 'flat').convert('RGBA')
    # the peg in front of the loop: the background's warm wood pixels around the peg
    arr = np.asarray(bg.convert('RGB')).astype(np.int16)
    yy, xx = np.mgrid[:H, :W]
    peg = ((xx - px) ** 2 + (yy - py) ** 2 < spec['r'] ** 2) & (arr[..., 0] > arr[..., 2] + 25)
    m = Image.fromarray((ndi.gaussian_filter(peg.astype(np.float32), .8) * 255).clip(0, 255).astype(np.uint8))
    front = bg.convert('RGBA'); front.putalpha(m)
    out.alpha_composite(front)
    return out.convert('RGB')


def words():
    seen = {}
    for n in lessons.ALL[1:]:
        for e in lessons.lesson(n)['targets']:
            seen.setdefault(e['w'], e['image'])
    return seen


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('words', nargs='*')
    ap.add_argument('--bg', default=str(ROOT / 'design/work/scene_bg'))
    ap.add_argument('--out', default=str(ROOT / 'assets/scenes'))
    ap.add_argument('--info', action='store_true')
    ap.add_argument('--prompt', action='store_true', help='print the background prompt of each word')
    args = ap.parse_args()
    all_w = words()
    todo = args.words or list(all_w)
    bgdir, outdir = pathlib.Path(args.bg), pathlib.Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    missing = []
    for w in todo:
        info = {}
        if args.prompt:
            print(f'## {w}\n{prompt(w)}\n'); continue
        if args.info:
            obj, why = own_background(Image.open(all_w[w]).convert('RGBA'))
            print(f'{w:8s} cut={"".join(sorted(cut_sides(np.asarray(obj.getchannel("A")) > 128))) or "-":4s} {why or ""}')
            continue
        f = bgdir / f'{w}.png'
        if not f.exists():
            missing.append(w); continue
        compose(cover(Image.open(f).convert('RGB')), all_w[w], w, info) \
            .save(outdir / f'{w}.jpg', quality=95, optimize=True)        # (the Lesson 1 scenes' quality)
        print(w, info)
    if missing:
        print('no background yet:', ' '.join(missing))
