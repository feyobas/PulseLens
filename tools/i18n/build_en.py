"""Build www/en.html from www/index.html using tools/i18n/en_pairs.py.
   python3 tools/i18n/build_en.py          # write en.html
   python3 tools/i18n/build_en.py --check  # fail if en.html is stale or has untranslated text"""
import re, sys, os, importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
spec = importlib.util.spec_from_file_location('p', os.path.join(ROOT, 'tools/i18n/en_pairs.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
src = open(os.path.join(ROOT, 'www/index.html'), encoding='utf-8').read()
out, missing = src, []
for a, b in sorted(m.P, key=lambda x: -len(x[0])):
    if a not in out: missing.append(a); continue
    out = out.replace(a, b)
code = re.sub(r'<!--.*?-->', '', out, flags=re.S)
code = re.sub(r'/\*.*?\*/', '', code, flags=re.S)
for w in m.ALLOW: code = code.replace(w, '')
left = sorted({l.strip()[:160] for l in code.splitlines() if re.search('[çğıöşüÇĞİÖŞÜ]', l)})
ASCII_TR = r"\b(Devam|Evet|Hayır|Geri|Bitir|Kapat|Kopyala|Grafikler|Detaylar|okunuyor|ölçüm|atım|nabız|dakika|saniye|Yükle|Yenile|Sil|ortalama|Kayıt|Analiz et|kaydet)\b"
left += sorted({l.strip()[:160] for l in code.splitlines() if re.search(ASCII_TR, l)})
problems = [f'not found in index.html: {a[:100]}' for a in missing] + [f'untranslated: {l}' for l in left]
path = os.path.join(ROOT, 'www/en.html')
if '--check' in sys.argv:
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != out: problems.append('www/en.html is out of date: run python3 tools/i18n/build_en.py')
else:
    open(path, 'w', encoding='utf-8').write(out)
for p in problems: print(p)
print(f'{len(m.P)} pairs, {len(problems)} problems')
sys.exit(1 if problems else 0)
