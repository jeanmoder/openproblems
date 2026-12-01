import sys, re
import xml.etree.ElementTree as ET
src, dst = sys.argv[1], sys.argv[2]
tree = ET.parse(src)
root = tree.getroot()
out = []
def text_of(el):
    return re.sub(r'\s+', ' ', ''.join(el.itertext())).strip()
def walk(el, depth=0):
    tag = el.tag.split('}')[-1]
    if tag in ('ref-list',):
        out.append('\n## REFERENCES\n')
        for i, ref in enumerate(el.iter('ref')):
            out.append('[%s] %s' % (ref.get('id'), text_of(ref)))
        return
    if tag == 'table-wrap':
        lab = el.find('label'); cap = el.find('caption')
        out.append('\n### TABLE %s: %s' % (text_of(lab) if lab is not None else '', text_of(cap) if cap is not None else ''))
        for tr in el.iter('tr'):
            cells = []
            for c in tr:
                t = text_of(c)
                cs = c.get('colspan'); rs = c.get('rowspan')
                if cs and cs != '1': t += ' {cs=%s}' % cs
                if rs and rs != '1': t += ' {rs=%s}' % rs
                cells.append(t)
            out.append(' | '.join(cells))
        foot = el.find('table-wrap-foot')
        if foot is not None: out.append('FOOT: ' + text_of(foot))
        return
    if tag == 'fig':
        out.append('\n### FIG: ' + text_of(el))
        return
    if tag == 'title':
        out.append('\n' + '#' * min(depth, 5) + ' ' + text_of(el))
        return
    if tag == 'p':
        out.append(text_of(el))
        return
    if tag == 'supplementary-material':
        out.append('SUPP: ' + text_of(el) + ' ' + str({k: v for k, v in el.attrib.items()}) + ' ' + ' '.join(str(m.attrib) for m in el.iter('media')))
        return
    for ch in el:
        walk(ch, depth + 1)
walk(root)
open(dst, 'w').write('\n'.join(out))
print(len(out), 'blocks')
