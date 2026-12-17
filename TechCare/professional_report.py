"""Printable service assessment, shared by PDF and HTML exports."""
from html import escape
from io import BytesIO
from report import _header, DISCLAIMER
from support_resources import resources_for, DRIVER_GUIDANCE


def sections(entry, limit=5):
    h = _header(entry)
    urgency = entry.get('urgency') or {}
    results = entry.get('results', [])
    critical = urgency.get('level') == 'Critical'
    yield 'Case overview', [f"Reference: TC-{entry.get('id') or h['created_at']}", f"Recorded: {h['created_at']}", f"Device: {h['device']} | Operating system: {h['os']}", f"Urgency: {urgency.get('level', 'Not assessed') if results or critical else 'Undetermined'}", str(urgency.get('reason', ''))]
    yield 'Immediate action', list(urgency.get('actions', [])) or ['Collect additional evidence or arrange a qualified assessment.']
    yield 'Executive assessment', [f"Leading hypothesis: {results[0]['problem']} ({results[0]['confidence']}% rule match)." if results else 'Insufficient evidence for a supported diagnosis.', f'{len(results)} candidate causes identified; {min(limit, len(results))} detailed below.', 'Rule matches are not probabilities or confirmed hardware faults.']
    yield 'Recorded evidence', ['Present: ' + (', '.join(h['symptoms']) or 'None recorded'), 'Confirmed absent: ' + (', '.join(h['absent']) or 'None recorded'), 'Safety flags: ' + (', '.join(h['red_flags']) or 'None reported'), 'User observations: ' + (entry.get('details') or 'None recorded')]
    for i, r in enumerate(results[:limit], 1):
        lines = [r['description'], f"Evidence match: {r['confidence']}% | Priority: {r['priority']} | Estimated check time: {r['minutes']} minutes",
                 'Why this is suspected: ' + (', '.join(r['matched']) or 'No direct evidence recorded')]
        if r.get('contradicted'):
            lines.append('Evidence against this cause: ' + ', '.join(r['contradicted']))
        if r.get('warning'):
            lines.append('Safety warning: ' + r['warning'])
        if critical:
            lines.append('Deferred until qualified service clears the safety hazard.')
        else:
            lines += ['Recommended actions:'] + [f'{n}. {step}' for n, step in enumerate(r['solutions'], 1)]
            for key, label in [('estimated_cost','Estimated cost'), ('data_loss_risk','Data-loss risk'), ('verification_step','How to confirm the repair'), ('when_to_call_technician','When to seek professional help')]:
                if r.get(key):
                    lines.append(label + ': ' + str(r[key]))
            links = resources_for(r, h['os'])
            if links:
                lines.append(DRIVER_GUIDANCE if 'Windows' in h['os'] else 'Use the supported update method for your operating system and exact device model.')
                lines.extend(links)
        yield f"Possible cause {i}: {r['problem']}", lines
    yield 'Important note', [DISCLAIMER]


def _pdf_line(line):
    if isinstance(line, tuple):
        label, url = line
        return '<link href="' + escape(url, quote=True) + '" color="#2459ad"><u>' + escape(label) + '</u></link>'
    return escape(str(line)).replace('\n','<br/>')


def _html_line(line):
    if isinstance(line, tuple):
        label, url = line
        return '<a href="' + escape(url, quote=True) + '">' + escape(label) + '</a>'
    return escape(str(line))


def build_pdf_report(entry, max_results=5):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    buf = BytesIO()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Section', fontName='Helvetica-Bold', fontSize=14, leading=18, textColor=colors.HexColor('#17466a'), spaceBefore=15, spaceAfter=7))
    styles.add(ParagraphStyle(name='Copy', fontSize=10, leading=15, spaceAfter=6, textColor=colors.HexColor('#203347'), splitLongWords=True))
    story = [Paragraph('TECHCARE / SERVICE ASSESSMENT', styles['Title']), Paragraph('Preliminary computer diagnostic report', styles['Copy'])]
    for title, lines in sections(entry,max_results):
        story.append(KeepTogether([Paragraph(escape(title),styles['Section']), Paragraph(escape(str(lines[0])).replace('\n','<br/>'),styles['Copy'])]))
        story.extend(Paragraph(_pdf_line(line),styles['Copy']) for line in lines[1:])
    def footer(c,d):
        c.setStrokeColor(colors.HexColor('#cbd5e1')); c.line(42,42,A4[0]-42,42)
        c.setFont('Helvetica',9); c.setFillColor(colors.HexColor('#43566a')); c.drawString(42,28,'TechCare | Preliminary assessment'); c.drawRightString(A4[0]-42,28,f'Page {d.page}')
    SimpleDocTemplate(buf,pagesize=A4,leftMargin=42,rightMargin=42,topMargin=42,bottomMargin=58,title='TechCare Service Assessment').build(story,onFirstPage=footer,onLaterPages=footer)
    return buf.getvalue()


def build_service_html(entry,max_results=5):
    body = ''.join('<section><h2>'+escape(title)+'</h2>'+''.join('<p>'+_html_line(line)+'</p>' for line in lines)+'</section>' for title,lines in sections(entry,max_results))
    return '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>TechCare Service Assessment</title><style>body{font:16px/1.6 system-ui;color:#203347;background:#eef3f8;max-width:900px;margin:32px auto;padding:20px}header,section{background:white;padding:24px;margin-bottom:16px;border:1px solid #d4dfe9;border-radius:12px}h1,h2{color:#17466a}h2{font-size:20px}p{white-space:pre-wrap;overflow-wrap:anywhere}@media print{body{background:white;margin:0;padding:0}section,header{border:0;padding:0}h2{break-after:avoid}p{orphans:3;widows:3}}</style></head><body><header><h1>TechCare / Service Assessment</h1><p>Preliminary computer diagnostic report</p></header>'+body+'</body></html>'
