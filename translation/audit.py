"""Report real curated database label coverage, excluding internal SFX resource keys."""
import json, re
from pathlib import Path
root = Path(__file__).resolve().parents[1]
translations={}
for p in (root/'translation').glob('*.tsv'):
    translations.update(dict(x.split('\t',1) for x in p.read_text(encoding='utf-8-sig').splitlines() if x and not x.startswith('#')))
report={}
for p in (root/'databases').glob('*_plot_db.ron'):
    if '_raw_' in p.name: continue
    items=list(dict.fromkeys(re.findall(r'"([^"\n]*)"',p.read_text(encoding='utf-8'))))
    items=[s for s in items if not s.lower().startswith('sfx')]
    missing=[s for s in items if s not in translations]
    (root/'translation'/f'{p.stem}-missing.json').write_text(json.dumps(missing,ensure_ascii=False,indent=2),encoding='utf-8')
    report[p.name]={'total_labels':len(items),'translated_labels':len(items)-len(missing),'untranslated_labels':len(missing)}
print(json.dumps(report,indent=2))
(root/'translation/coverage.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
