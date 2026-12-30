"""Replay submitted JSONs and controls using the real verifier. Run from anywhere."""
from pathlib import Path
import importlib.util
import json
import tempfile

HERE = Path(__file__).resolve().parent
TASK = HERE.parent
TESTS = TASK / 'tests'
SPEC = importlib.util.spec_from_file_location('verifier', TESTS / 'evaluate.py')
verifier = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verifier)
key = json.loads((TESTS / 'reference.json').read_text('utf8'))


def metadata(by_size):
    # Honor A row, B column and C block constraints. No image decoding.
    answer = {}
    for bank in 'ABCD':
        n = 9 if bank == 'D' else 8
        pages = [f'{bank}{p+1}' for p in range(n)]
        if by_size:
            pages.sort(key=lambda p: (TASK / 'environment/assets' / (p+'.png')).stat().st_size)
        for i in range(n):
            row = []
            for j in range(n):
                packet, slot = i, j
                if bank == 'B':
                    packet, slot = j, i
                if bank == 'C':
                    packet, slot = 2*(i//2)+j//4, 4*(i%2)+j%4
                row.append(pages[packet]+str(slot+1)+('@0' if bank == 'D' else ''))
            answer[f'{bank}{i+1}'] = row
    return answer


def show(path):
    pred = json.loads(path.read_text('utf8'))
    counts = [sum(x == y for k in key if k[0] == b for x,y in zip(key[k], pred[k]))
              for b in 'ABCD']
    print(path.stem, counts, sum(counts), 'reward', verifier.grade(path, key))


if __name__ == '__main__':
    print('method [A B C D] correct/273 reward')
    for path in sorted((HERE / 'trials').glob('*.json')):
        show(path)
    flipped = {k: list(row) for k, row in key.items()}
    uid, angle = flipped['D1'][0].split('@')
    flipped['D1'][0] = f'{uid}@{(int(angle)+90)%360}'
    with tempfile.TemporaryDirectory() as tmp:
        for name, result in [('filename', metadata(False)), ('bytes', metadata(True)),
                             ('one-wrong-turn', flipped), ('reference', key)]:
            path = Path(tmp) / (name+'.json')
            path.write_text(json.dumps(result), encoding='utf8')
            show(path)
            assert verifier.grade(path, key) == int(name == 'reference')
