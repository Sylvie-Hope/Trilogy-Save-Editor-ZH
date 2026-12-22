"""One-time, audited presentation-layer integration against upstream 6451f23."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / 'src/gui').rglob('*.rs'):
    if p.name == 'i18n.rs':
        continue
    text = p.read_text(encoding='utf-8')
    # Only literal text children, never resource IDs, input values or enum names.
    text = re.sub(r'\{\s*("(?:[^"\\]|\\.)*")\s*\}',
                  r'{ crate::gui::i18n::tr(\1) }', text)
    for expression in ['&ctx.props().label', '&props.label']:
        text = text.replace('{ ' + expression + ' }',
                            '{ crate::gui::i18n::tr(' + expression + ') }')
    if p.name in ['table.rs', 'tab_bar.rs']:
        text = text.replace('{ title }', '{ crate::gui::i18n::tr(&title) }')
    if p.name == 'raw_ui_struct.rs':
        text = text.replace('{ label }', '{ crate::gui::i18n::tr(label) }')
    if p.name in ['select.rs', 'item_select.rs']:
        text = text.replace('{ option }', '{ crate::gui::i18n::tr(option) }')
        text = text.replace('{ ctx.props().options[self.current_idx] }',
                            '{ crate::gui::i18n::tr(ctx.props().options[self.current_idx]) }')
        text = text.replace('{ current_item_name }', '{ crate::gui::i18n::tr(current_item_name) }')
    if p.name == 'bonus_powers.rs':
        text = text.replace('{power_label}', '{ crate::gui::i18n::tr(power_label) }')
    if p.name == 'bonus_talents.rs':
        text = text.replace('{ label }', '{ crate::gui::i18n::tr(label) }')
    text = text.replace('placeholder="<empty>"', 'placeholder="<空>"')
    if p.name == 'app.rs':
        text = text.replace('{ notification }', '{ crate::gui::i18n::tr(notification) }')
        text = text.replace('<AutoUpdate onerror={link.callback(Msg::Error)} />',
                            '<span class="px-2 text-white/50">{"简体中文 · 社区汉化版"}</span>')
        text = text.replace('AutoUpdate, NavBar', 'NavBar')
    if p.name == 'mod.rs' and p.parent == ROOT / 'src/gui':
        text = 'pub mod i18n;\n' + text
        text = text.replace("let text = text.as_ref().split('`')", "let text = i18n::tr(text.as_ref()).split('`')")
    if p.name == 'general.rs' and p.parent.name == 'mass_effect_1_le':
        text = text.replace('format!("Reset {}\'s talents", name)',
                            'format!("重置{}的天赋", crate::gui::i18n::tr(name))')
    p.write_text(text, encoding='utf-8')

for relative in ['src/main.rs', 'app/src/main.rs']:
    p = ROOT / relative
    text = p.read_text(encoding='utf-8').replace(
        'Trilogy Save Editor - v{} by Karlitos',
        '质量效应三部曲存档编辑器 - v{} 简体中文 | Karlitos')
    p.write_text(text, encoding='utf-8')
p = ROOT / 'index.html'
text = p.read_text(encoding='utf-8').replace('lang="en"', 'lang="zh-CN"')
text = text.replace('Trilogy Save Editor - by Karlitos', '质量效应三部曲存档编辑器 · 简体中文')
p.write_text(text, encoding='utf-8')
p = ROOT / 'tailwind.config.js'
text = p.read_text(encoding='utf-8').replace(
    'default: [defaultTheme.fontFamily.mono]',
    'default: ["Segoe UI", "Microsoft YaHei UI", "Microsoft YaHei", "sans-serif"]')
p.write_text(text, encoding='utf-8')
p = ROOT / 'app/src/rpc/dialog.rs'
text = p.read_text(encoding='utf-8').replace('"All Files"', '"所有文件"')
text = text.replace('"Mass Effect Trilogy Save"', '"质量效应三部曲存档"')
text = text.replace('"Head Morph"', '"面部形态"')
p.write_text(text, encoding='utf-8')
print('Integrated translations into presentation components.')
