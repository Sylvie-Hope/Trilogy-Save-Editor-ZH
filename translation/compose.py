"""Compose only complete, reviewed label phrases; emit exact matches for real labels."""
from pathlib import Path
import re
root = Path(__file__).resolve().parents[1]
dictionary = {}
for file in sorted((root/'translation').glob('*.tsv')):
    if file.name == 'composed.tsv': continue
    dictionary.update(dict(x.split('\t',1) for x in file.read_text(encoding='utf-8-sig').splitlines() if x and not x.startswith('#')))
suffixes = {
    ' discovered': '（已发现）', ' unlocked': '（已解锁）',
    ' applied': '（已应用）', ' purchased': '（已购买）',
    ' upgrades': '升级次数', ' upgrade': '升级',
    ' (New Game Plus)': '（新游戏+）',
    ' (set 2 to unlock)': '（设为 2 解锁）',
    ' State (0 = alive, 3 = dead)': '状态（0 = 存活，3 = 死亡）',
    ' state (0 = alive, 3 = dead)': '状态（0 = 存活，3 = 死亡）',
    ' (Unlocked)': '（已解锁）', ' (Purchased)': '（已购买）',
}
def translate(s):
    if s in dictionary: return dictionary[s]
    if s.startswith('SFX') or s.startswith('sfx'): return None
    bracket = re.fullmatch(r'\[([^\]]+)\] (.+)',s)
    if bracket:
        a,b = map(translate, bracket.groups())
        if a is not None and b is not None: return f'[{a}] {b}'
    for suffix, translated in suffixes.items():
        if s.endswith(suffix):
            prefix = translate(s[:-len(suffix)])
            if prefix is not None: return prefix + translated
    part = re.fullmatch(r'(.+) \((Head|Arms|Legs|Shoulders|Torso|(?:Human|Turian|Quarian|Krogan) (?:Light|Medium|Heavy) Armor)\)',s)
    if part:
        a,b=map(translate,part.groups())
        if a is not None and b is not None: return f'{a}（{b}）'
    for weapon in ['Assault Rifle', 'Sniper Rifle', 'Shotgun', 'Pistol', 'SMG']:
        if s.startswith(weapon + ' '):
            a,b=translate(weapon),translate(s[len(weapon)+1:].strip())
            if a is not None and b is not None: return a + b
    return None
out={}
for p in list((root/'databases').glob('*_plot_db.ron')) + [root/'databases/me1_item_db.ron']:
    if '_raw_' in p.name: continue
    for s in re.findall(r'"([^"\n]*)"',p.read_text(encoding='utf-8')):
        if s not in dictionary:
            translated=translate(s)
            if translated is not None: out[s]=translated
(root/'translation/composed.tsv').write_text(''.join(f'{en}\t{zh}\n' for en,zh in sorted(out.items())),encoding='utf-8')
print(f'Composed {len(out)} reviewed exact label translations.')
