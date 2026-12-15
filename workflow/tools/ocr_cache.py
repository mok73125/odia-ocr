# Cached Tesseract line OCR: key = (model file size+mtime, image path+mtime). Rebuilds then re-OCR only what changed.
import os, json, subprocess, hashlib
def ocr_line(img, model, cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    st, si = os.stat(model), os.stat(img)
    key = hashlib.sha1(f'{os.path.abspath(model)}|{st.st_size}|{st.st_mtime}|{os.path.abspath(img)}|{si.st_mtime}'.encode()).hexdigest()
    f = os.path.join(cache_dir, key + '.txt')
    if os.path.exists(f): return open(f, encoding='utf-8').read()
    td = os.path.dirname(model); lang = os.path.basename(model).replace('.traineddata', '')
    t = subprocess.run([os.environ.get('TESSERACT', 'tesseract'), img, '-', '--psm', '7', '--tessdata-dir', td, '-l', lang], capture_output=True, text=True).stdout
    open(f, 'w', encoding='utf-8').write(t); return t
