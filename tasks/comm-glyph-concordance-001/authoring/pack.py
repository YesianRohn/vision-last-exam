"""Build lossless contact sheets and the layout key from the selected original OBWX files."""
import hashlib
import json
import random
from pathlib import Path
from PIL import Image

FAMILIES = ['戈戊戌戎我戒伐武', '未朿東禾年生休焚', '大天女母好安子孫', '日月明臣自見耳聞',
            '犬豕象馬鹿虎鳥隹', '雨雷田甲申王玉土', '京高享家宅室官寶', '弓射車鼎鬲皿酉尊']
HEADS = ''.join(FAMILIES)
SEED = 0xB019A609C582721398CE4470ADB0516F

def specimens(root, char):
    periods = []
    for i in '1234':
        pool = sorted(f for f in (root / char).glob('005*') if len(f.stem) == 14
                      and f.stem[7] == i and f.suffix.lower() in ('.jpg', '.png')
                      and (char != '日' or f.stem.endswith('0537')))
        periods.append(pool[:1 if i == '4' else 4])
    assert list(map(len, periods)) == [4,4,4,1], char
    assert len({(p.stem[3:7], p.stem[-4:]) for row in periods for p in row}) == 1
    return periods

def build(root, out, private):
    rng = random.Random(SEED)
    out.mkdir(parents=True, exist_ok=True)
    private.mkdir(parents=True, exist_ok=True)
    packing = random.Random(0x9651F073715383FDF3451BD87500E4AB)
    order = {b: packing.sample(range(8),8) for b in "ABC"}
    images = {k: specimens(root, k) for k in HEADS}
    grid = rng.sample(list(HEADS), 64)
    cells = [(r,c) for r in range(8) for c in range(8)]
    blocks = [[(r+i,c+j) for i in range(2) for j in range(4)]
              for r in range(0,8,2) for c in (0,4)]
    rng.shuffle(blocks)
    vertices = [(r,c) for r in range(9) for c in range(9)]
    packing.shuffle(vertices)
    pages = {}
    answer = {}
    ledger = {}
    hashes = set()
    def put(page, f, x, y, w, h):
        with Image.open(f) as src:
            assert src.mode == 'RGB'
            assert src.width <= w and src.height <= h, f
            ox = x + (w-src.width)//2
            oy = y + (h-src.height)//2
            digest = hashlib.sha256(src.tobytes()).hexdigest()
            assert digest not in hashes
            hashes.add(digest)
            page.paste(src, (ox,oy))
            assert page.crop((ox,oy,ox+src.width,oy+src.height)).tobytes() == src.tobytes()
            return [str(f.relative_to(root).as_posix()), ox, oy, src.width, src.height,
                    hashlib.sha256(f.read_bytes()).hexdigest()]
    for bank in 'ABCD':
        n = 9 if bank == 'D' else 8
        for i in range(n):
            answer[f'{bank}{i+1}'] = [None] * n
        for i in range(n):
            strip = order[bank][i] if bank != 'D' else i
            if bank == 'A':
                members = [(strip,c) for c in range(8)]
            elif bank == 'B':
                members = [(r,strip) for r in range(8)]
            elif bank == 'C':
                members = blocks[strip]
            else:
                members = vertices[9*i:9*i+9]
            if bank != 'D':
                packing.shuffle(members)
            name = f'{bank}{i+1}'
            page = Image.new('RGB', (1920,1920), (211,215,218))
            for j,(r,c) in enumerate(members):
                uid = f'{name}{j+1}'
                answer[f'{bank}{r+1}'][c] = uid
                items = []
                if bank != 'D':
                    ox,oy = j%2*960, j//2*480
                    page.paste('white', (ox+4,oy+4,ox+956,oy+476))
                    files = images[grid[r*8+c]]['ABC'.index(bank)][:3]
                    for q,p in enumerate(files):
                        items.append(put(page,p,ox+q*320,oy,320,480))
                else:
                    ox,oy = j%3*640,j//3*640
                    turns = packing.randrange(4)
                    answer[f'D{r+1}'][c] = f'{uid}@{90*turns}'
                    # Coordinates in the ledger refer to this upright 640-square fragment.
                    square = Image.new('RGB', (640,640),(211,215,218))
                    for q in range(4):
                        x,y = q%2*320, q//2*320
                        square.paste('white', (x+(1 if q%2 else 5),y+(1 if q//2 else 5),
                                             x+320-(5 if q%2 else 1),y+320-(5 if q//2 else 1)))
                        a,b = r-1+q//2, c-1+q%2
                        if 0 <= a < 8 and 0 <= b < 8:
                            f = images[grid[a*8+b]][3-q][-1]
                            items.append(put(square,f,x,y,320,320))
                        else:
                            items.append(None)
                    for _ in range(turns):
                        square = square.transpose(Image.Transpose.ROTATE_90)
                    page.paste(square,(ox,oy))
                ledger[uid] = items
            page.save(out/(name+'.png'),compress_level=6)
            pages[name] = hashlib.sha256((out/(name+'.png')).read_bytes()).hexdigest()
    assert len(hashes)==832 and len(ledger)==273 and len(pages)==33
    for filename, contents in (('specimens',ledger),('pages',pages),('key',answer)):
        rows = ',\n'.join('  '+json.dumps(k)+': '+json.dumps(v, ensure_ascii=False)
                          for k,v in contents.items())
        (private/(filename+'.json')).write_text('{\n'+rows+'\n}\n',encoding='utf8',newline='\n')

if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('obwx',type=Path,help='OBWX directory containing the character folders')
    parser.add_argument('out',type=Path,help='new directory for reconstructed input pages')
    parser.add_argument('records',type=Path,help='separate directory for manifests and answer')
    args=parser.parse_args()
    build(args.obwx,args.out,args.records)
