"""A small Markdown to HTML converter for screenshots: headings, tables, lists, paragraphs, code, bold, italic, links."""
import html, re, sys

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(?<![*\w])\*([^*]+)\*(?!\w)', r'<i>\1</i>', s)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<a>\1</a>', s)
    s = s.replace('&lt;br&gt;', '<br>')
    return s

def convert(md):
    out, lines, i = [], md.split('\n'), 0
    while i < len(lines):
        l = lines[i]
        if l.startswith('```'):
            j = i + 1
            while j < len(lines) and not lines[j].startswith('```'): j += 1
            out.append('<pre>' + html.escape('\n'.join(lines[i + 1:j])) + '</pre>'); i = j + 1; continue
        m = re.match(r'^(#{1,4}) (.*)', l)
        if m:
            n = len(m.group(1)); out.append(f'<h{n}>{inline(m.group(2))}</h{n}>'); i += 1; continue
        if l.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')]); i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(re.match(r'^:?-+:?$', c) for c in r if c)]
            t = '<table><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in head) + '</tr>'
            t += ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in body) + '</table>'
            out.append(t); continue
        if re.match(r'^\s*([-*]|\d+\.) ', l):
            items = []
            while i < len(lines) and (re.match(r'^\s*([-*]|\d+\.) ', lines[i]) or (lines[i].startswith('   ') and lines[i].strip())):
                if re.match(r'^\s*([-*]|\d+\.) ', lines[i]):
                    ind = len(lines[i]) - len(lines[i].lstrip())
                    items.append([ind, re.sub(r'^\s*([-*]|\d+\.) ', '', lines[i])])
                else:
                    items[-1][1] += ' ' + lines[i].strip()
                i += 1
            out.append('<ul>' + ''.join(f'<li style="margin-left:{ind*8}px">{inline(t)}</li>' for ind, t in items) + '</ul>'); continue
        if not l.strip():
            i += 1; continue
        para = [l]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#|\||```|\s*([-*]|\d+\.) )', lines[i]):
            para.append(lines[i]); i += 1
        out.append('<p>' + inline(' '.join(para)) + '</p>')
    return '\n'.join(out)

CSS = '''body{margin:0;background:#f4f2ee;color:#1b1c1e;font:15px/1.5 "Inter Display","Archivo",system-ui,sans-serif}
.wrap{width:1080px;padding:34px 44px 40px}
h1{font-size:30px;margin:0 0 6px}h2{font-size:21px;margin:26px 0 8px;border-top:2px solid #1b1c1e;padding-top:10px}h3{font-size:17px;margin:20px 0 6px}
table{border-collapse:collapse;width:100%;margin:8px 0 14px;font-size:12.5px;line-height:1.35;background:#fff}
th{background:#1b2230;color:#fff;text-align:left;padding:6px 7px;font-weight:600}td{padding:5px 7px;border-top:1px solid #ddd;vertical-align:top}
tr:nth-child(even) td{background:#f7f7f5}code{font:12px "IBM Plex Mono",monospace;background:#e8e6e1;padding:0 3px;border-radius:3px}
pre{background:#1b2230;color:#e6e6e6;padding:10px;font:12px "IBM Plex Mono",monospace;white-space:pre-wrap}
ul{margin:4px 0 10px 18px;padding:0}li{margin:2px 0}p{margin:6px 0 10px}.tag{color:#7a5b2a;font-size:12px;letter-spacing:.08em;text-transform:uppercase;font-weight:700}'''

if __name__ == '__main__':
    src, dst, title = sys.argv[1], sys.argv[2], sys.argv[3]
    body = convert(open(src, encoding='utf-8').read())
    fonts = '/home/user/cines-engine/claude-youtube/521-days-missing/gfx/fonts'
    ff = f'@font-face{{font-family:"Inter Display";src:url("file://{fonts}/InterDisplay-Regular.otf")}}@font-face{{font-family:"Inter Display";font-weight:600 700;src:url("file://{fonts}/InterDisplay-SemiBold.otf")}}@font-face{{font-family:"IBM Plex Mono";src:url("file://{fonts}/ibmplexmono/IBMPlexMono-Medium.ttf")}}'
    open(dst, 'w', encoding='utf-8').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{ff}{CSS}</style></head><body><div class="wrap"><div class="tag">521 Days Missing · {html.escape(title)}</div>{body}</div></body></html>')
