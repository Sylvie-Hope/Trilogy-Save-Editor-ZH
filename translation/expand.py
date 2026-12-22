"""Expand reviewed complete sentence templates into exact dictionary entries."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
base = dict(line.split('\t', 1) for line in (root/'translation/zh-CN.tsv').read_text(encoding='utf-8').splitlines() if line)
base['Javik'] = '贾维克'
people = 'Ashley Kaidan Garrus Wrex Liara Tali Jenkins Miranda Jacob Jack Mordin Grunt Thane Samara Morinth Legion Zaeed Kasumi James EDI Joker Kelly Javik'.split()
out = {'Javik': '贾维克'}
templates = {
    '{} in party': '{}已入队',
    '{} is loyal': '{}已忠诚',
    '{} is dead': '{}已死亡',
    '{} is alive': '{}仍存活',
    '{} is selectable': '{}可选入小队',
    '{} is in Squad': '{}当前在小队中',
    '{} is in squad': '{}当前在小队中',
    '{} is specialized': '{}已专精',
    'Unlocked {} alternate appearance': '已解锁{}的备用外观',
    '{} mission count': '{}参与任务次数',
    '{} appearance (0 = Default, 1 = Alternate)': '{}外观（0 = 默认，1 = 备用）',
    '{} appearance (0 = Default, 1 = Alternate, 2 = DLC)': '{}外观（0 = 默认，1 = 备用，2 = DLC）',
    '{} appearance (0 = Default, 1 = Alternate, 2 = N7 Collector, 3 = From Ashes)': '{}外观（0 = 默认，1 = 备用，2 = N7 典藏版，3 = 灰烬重生）',
    '{} appearance (0 = Default, 1 = Alternate, 2 = N7 Collector, 3 = DLC Pack 1)': '{}外观（0 = 默认，1 = 备用，2 = N7 典藏版，3 = DLC 包 1）',
    '{} appearance (0 = Default, 1 = Alternate, 2 = N7 Collector, 3 = From Ashes, 4 = DLC Pack 1)': '{}外观（0 = 默认，1 = 备用，2 = N7 典藏版，3 = 灰烬重生，4 = DLC 包 1）',
    '{} appearance (0 = Default, 1 = Alternate, 2 = From Ashes)': '{}外观（0 = 默认，1 = 备用，2 = 灰烬重生）',
    '[Romanced] {}': '[恋爱] 已与{}确立关系',
    '[Rejected] {}': '[拒绝] 已拒绝{}',
    '[Flirt] Still romancing {}': '[调情] 仍在与{}交往',
    '[Friendship] {} friendship': '[友情] 与{}的友好度',
    '[Romance] {} progress': '[恋爱] 与{}的恋爱进度',
    'Romancing {}': '正在与{}恋爱',
    'Romanced {}': '曾与{}恋爱',
    '{} romance progress': '与{}的恋爱进度',
    'Romance progress with {}': '与{}的恋爱进度',
    '[Flirt] {}': '[调情] {}',
    '[Romanced] Had sex with {}': '[恋爱] 已与{}发生关系',
    '[Romanced] No sex with {}': '[恋爱] 未与{}发生关系',
    '{} progress (1-4 = friends, 5 = romance, 6 = cancelled romance)': '与{}的关系进度（1–4 = 朋友，5 = 恋爱，6 = 已取消恋爱）',
    '[Infiltration] {} hacked the vents': '[潜入] {}负责破解通风管道',
    '[Infiltration] {} hacked the vents (Best)': '[潜入] {}负责破解通风管道（最佳人选）',
    '[Infiltration] {} is 2nd squad leader': '[潜入] {}担任第二小队队长',
    '[Infiltration] {} is 2nd squad leader (Best)': '[潜入] {}担任第二小队队长（最佳人选）',
    '[Factory] {} is crew escort': '[工厂] {}负责护送船员',
    '[The Long Walk] {} is biotic escort': '[漫漫长路] {}负责异能屏障',
    '[The Long Walk] {} is biotic escort (Best)': '[漫漫长路] {}负责异能屏障（最佳人选）',
    '[The Long Walk] {} is 2nd squad leader': '[漫漫长路] {}担任第二小队队长',
    '[The Long Walk] {} is 2nd squad leader (Best)': '[漫漫长路] {}担任第二小队队长（最佳人选）',
}
all_strings = set()
for p in (root/'databases').glob('*_plot_db.ron'):
    if '_raw_' not in p.name:
        all_strings.update(re.findall(r'"([^"\n]*)"', p.read_text(encoding='utf-8')))
for name in people:
    for en, zh in templates.items():
        source = en.format(name)
        if source in all_strings and source not in base:
            out[source] = zh.format(base[name])
(root/'translation/crew.tsv').write_text(''.join(f'{en}\t{zh}\n' for en,zh in sorted(out.items())),encoding='utf-8')
print(f'Expanded {len(out)} crew translations.')
