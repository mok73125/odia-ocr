# One-command OCR experiment: pairs -> leak check -> .lstmf -> fine-tune -> package -> score on gold.
# Replaces the manual chain (ft_prepare.py + lstmtraining + --stop_training + cer.py).
# - LEAK GUARD: refuses to train on any line whose source image crop is a gold crop.
# - POST-FIX: maps ASCII '|'/'||' to the Odia dandas '।'/'॥' in model output before scoring.
# - Early stop: stops when training BCER has not improved for PATIENCE checkpoints (lstmtraining reports every 100 it).
# usage: python3 -I tools/pipeline.py P_DIR NAME PAIRS.tsv [max_iter=1500] [gold=gold/final_agreed.tsv]
import sys, os, json, subprocess, re, shutil
P, NAME, PAIRS = sys.argv[1], sys.argv[2], sys.argv[3]
MAXIT = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
GOLD = sys.argv[5] if len(sys.argv) > 5 else f'{P}/gold/final_agreed.tsv'
TD = f'{P}/tools/tessdata'; W = f'{P}/train/{NAME}'; os.makedirs(W, exist_ok=True)
# Guard on the IMAGE (crop file), not on line labels: reader line numbers (L03) and crop numbers (p04-L04)
# differ on some pages, and a label-only guard let gold crop p11-L19 through (found 2026-10-27).
import glob
gold_crops = set()
for f in glob.glob(f'{P}/gold/*/gold.tsv'):
    for r in open(f, encoding='utf-8'):
        m = re.search(r'crop (p\d\d-L\d+)', r)
        if m: gold_crops.add(m.group(1))
if len(gold_crops) < 48: sys.exit(f'LEAK GUARD: only {len(gold_crops)} gold crops found; refusing to train')
rows, leaks = [], []
allrows = [r for r in open(PAIRS, encoding='utf-8') if r.strip()]
lid2crop = {r.split('\t')[0]: os.path.basename(r.split('\t')[1])[:-4] for r in allrows if len(r.split('\t')) > 1}
for r in allrows:
    c = r.split('\t'); lid = c[0]
    crop = lid2crop.get(lid, '')
    if not re.fullmatch(r'p\d\d-L\d+', crop): crop = lid2crop.get(re.sub(r'_aug\d+$', '', lid), '')  # augmented copy -> its source row
    if not re.fullmatch(r'p\d\d-L\d+', crop): sys.exit(f'LEAK GUARD: cannot find source crop for {lid!r}; refusing to train')
    if crop in gold_crops: leaks.append(lid); continue
    rows.append(r)
print(f'pairs {len(rows)} (dropped {len(leaks)} gold lines: {leaks})')
open(f'{W}/pairs.tsv', 'w', encoding='utf-8').writelines(rows)
subprocess.run(['python3', '-I', f'{P}/tools/ft_prepare.py', f'{W}/pairs.tsv', f'{W}/data', TD], check=True)
if not os.path.exists(f'{P}/train/ori.lstm'):
    subprocess.run(['combine_tessdata', '-e', f'{TD}/ori.traineddata', f'{P}/train/ori.lstm'], check=True)
# Measured 2026-10-27 on this 2-core machine: OMP_THREAD_LIMIT=2 finished 800 iterations in 153 s; the default had not
# logged iteration 100 after 6+ min with the machine otherwise idle. Results are identical (training is deterministic).
os.environ.setdefault('OMP_THREAD_LIMIT', '2')
# Default learning rate x2 with reset (2026-10-27, 800 it, same data): 12.4% CER vs 18.4% (x1) and 13.8% (x4).
# Without --reset_learning_rate, --continue_from ignores --learning_rate (models came out byte-identical).
log = open(f'{W}/train.log', 'w')
proc = subprocess.Popen(['stdbuf', '-oL', '-eL', 'lstmtraining',  # line-buffered: progress shows in train.log as it happens
                         '--continue_from', f'{P}/train/ori.lstm', '--traineddata', f'{TD}/ori.traineddata',
                         '--model_output', f'{W}/ak', '--train_listfile', f'{W}/data/list.txt',
                         '--max_iterations', str(MAXIT), '--target_error_rate', '0.005'] + os.environ.get('LSTM_EXTRA', '--learning_rate 0.002 --reset_learning_rate').split(),
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
best, stale, PATIENCE = 1e9, 0, 4
for line in proc.stdout:
    log.write(line)
    m = re.search(r'BCER train=([\d.]+)%', line)
    if m:
        v = float(m.group(1))
        if v < best - 0.2: best, stale = v, 0
        else: stale += 1
        if stale >= PATIENCE: proc.terminate(); log.write(f'EARLY STOP at BCER {best}\n'); break
proc.wait(); log.close()
os.makedirs(f'{P}/train/models', exist_ok=True)
model = f'{P}/train/models/{NAME}.traineddata'
subprocess.run(['lstmtraining', '--stop_training', '--continue_from', f'{W}/ak_checkpoint', '--traineddata', f'{TD}/ori.traineddata',
                '--model_output', model], check=True, capture_output=True)
print('model', model, '| best train BCER', best)
if os.path.exists(GOLD):
    subprocess.run(['python3', '-I', f'{P}/tools/cer.py', P, GOLD, '--model', f'{NAME}={model}', '--postfix'])
