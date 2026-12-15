# Prepare Tesseract LSTM fine-tuning data from (line image, ground-truth text) pairs.
# Writes for each pair: <out>/<id>.png (grayscale, padded), <id>.gt.txt, <id>.box (WordStr line box),
# then runs `tesseract <id>.png <id> --psm 7 lstm.train` to make <id>.lstmf, and lists them in <out>/list.txt.
# v2 (2026-10-27): caches each .lstmf by hash(image bytes, text, traineddata) in train/lstmf_cache, so repeated
# training runs on the same lines skip tesseract; uncached files are made 2 at a time (machine has 2 cores).
# Old version kept as tools/old/ft_prepare_v1.py.
# usage: python3 -I tools/ft_prepare.py PAIRS.tsv OUT_DIR TESSDATA_DIR
#   PAIRS.tsv rows: id<TAB>image_path<TAB>gt_text
import sys, os, subprocess, unicodedata, hashlib, shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps
pairs, out, td = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'train', 'lstmf_cache'); os.makedirs(CACHE, exist_ok=True)
tdkey = hashlib.sha1(open(f'{td}/ori.traineddata', 'rb').read()).hexdigest()[:12]
jobs = []
for row in open(pairs, encoding='utf-8'):
    if not row.strip(): continue
    lid, img, gt = row.rstrip('\n').split('\t')[:3]
    gt = unicodedata.normalize('NFC', ' '.join(gt.split()))
    key = hashlib.sha1(open(img, 'rb').read() + b'\0' + gt.encode() + b'\0' + tdkey.encode()).hexdigest()
    jobs.append((lid, img, gt, key))
def make(job):
    lid, img, gt, key = job
    c = f'{CACHE}/{key}.lstmf'; dst = f'{out}/{lid}.lstmf'
    open(f'{out}/{lid}.gt.txt', 'w', encoding='utf-8').write(gt + '\n')
    if os.path.exists(c): shutil.copyfile(c, dst); return lid, True, 'cached'
    im = ImageOps.expand(Image.open(img).convert('L'), border=12, fill=255)
    p = f'{out}/{lid}.png'; im.save(p); w, h = im.size
    open(f'{out}/{lid}.box', 'w', encoding='utf-8').write(f'WordStr 0 0 {w} {h} 0 #{gt}\n\t 0 0 {w} {h} 0\n')
    r = subprocess.run([os.environ.get('TESSERACT', 'tesseract'), p, f'{out}/{lid}', '--psm', '7', '--tessdata-dir', td, '-l', 'ori', 'lstm.train'],
                       capture_output=True, text=True)
    if os.path.exists(dst): shutil.copyfile(dst, c); return lid, True, 'made'
    return lid, False, r.stderr[-300:]
ok, n_c = [], 0
with ThreadPoolExecutor(2) as ex:
    for lid, good, info in ex.map(make, jobs):
        if good: ok.append(os.path.abspath(f'{out}/{lid}.lstmf')); n_c += info == 'cached'
        else: print('FAILED', lid, info or '(no error text: often the crop holds pieces of a neighbouring line; try trim_crop.py on it)')
open(f'{out}/list.txt', 'w').write('\n'.join(ok) + '\n')
print(len(ok), 'lstmf files', f'({n_c} from cache)')
