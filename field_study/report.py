"""Produce self-contained HTML and print a fixed four-page A4 report."""
from specialty import *
from pathlib import Path
from html import escape
import sys
R={(r['outcome'],r['test']):r for r in readcsv('specialty_results')}
D=readcsv('specialties')
B={(int(r['parent']),r['outcome']):r for r in readcsv('by_discipline')}
disc={20:'Economics',26:'Mathematics',17:'Computer science',31:'Physics'}
labels=['General economics, econometrics & finance','Economics and econometrics','Finance','Applied mathematics','Geometry and topology','Mathematical physics','Statistics and probability','Artificial intelligence','Networks and communications','Computer vision and pattern recognition','Information systems','Astronomy and astrophysics','Condensed matter','Nuclear and high energy physics','Atomic and molecular physics, optics']
def fmt(v):return f'{float(v):+.2f}'.replace('-','−')
def est(k,test):return fmt(R[k,test]['estimate'])
def table(headers,rows):
    return '<table><thead><tr>'+''.join('<th>'+h+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in r)+'</tr>' for r in rows)+'</tbody></table>'
def main_table():
    rows=[]
    for k,label in zip(metrics[:6],['Mean age · years','Other discipline · pp','Other specialty · pp','Same discipline, other specialty · pp','Median age · years','At least ten years old · pp']):
        a=R[k,'overall']
        rows.append([label,fmt(a['estimate']),fmt(a['low'])+' to '+fmt(a['high'])])
    return table(['Outcome','Change','95% paper bootstrap'],rows)
def trends():
    out=''
    for k,t in [('age','Reference age · years'),('cross','Other discipline · %')]:
        a=np.mean([panel(k)[g].mean(0) for g in groups],axis=0)
        left=np.floor(a.min())
        right=np.ceil(a.max())
        def y(v):return 133-(v-left)*99/(right-left)
        def xx(j):return 36+40*j
        out+=f'<svg viewBox="0 0 342 163" role="img" aria-label="{t}"><text x="4" y="15" font-size="14" font-weight="bold">{t}</text><rect x="217" y="28" width="38" height="110" fill="#ece9e1"/>'
        for v in [left,(left+right)/2,right]:
            out+=f'<path d="M28 {y(v)}H335" stroke="#dce4e3"/><text x="1" y="{y(v)+4}">{v:g}</text>'
        pts=' '.join(f'{xx(j)},{y(v)}' for j,v in enumerate(a))
        out+=f'<polyline points="{pts}" stroke="#076a66" stroke-width="2.4" fill="none"/>'
        for j,v in enumerate(a):
            out+=f'<circle cx="{xx(j)}" cy="{y(v)}" r="3.8" fill="#076a66"/><text x="{xx(j)}" y="155" text-anchor="middle">{years[j]}</text>'
        out+='</svg>'
    return '<div class="trends">'+out+'</div>'
def forest():
    out='<svg viewBox="0 0 696 621" role="img" aria-label="Changes and paper bootstrap intervals by specialty">'
    for pos,lab in [(2,'Specialty'),(256,'N'),(301,'Style Δ'),(373,'Age · years'),(538,'Other discipline · pp')]:
        out+=f'<text x="{pos}" y="16" font-weight="bold">{lab}</text>'
    yy=29
    for f,g in zip(parents,groups):
        out+=f'<rect y="{yy}" width="696" height="22" fill="#e7efee"/><text x="4" y="{yy+15}" font-weight="bold">{disc[f]}</text>'
        yy+=22
        for i in g:
            r=D[i]
            cy=yy+16
            color=dict(higher='#00736b',lower='#b24921',middle='#53667c')[r['group']]
            out+=f'<text x="2" y="{cy+4}">{escape(labels[i])}</text><text x="275" y="{cy+4}" text-anchor="end">{r["n"]}</text><text x="335" y="{cy+4}" text-anchor="end" style="fill:{color};font-weight:bold">{float(r["marker_pp"]):.2f}</text>'
            for k,pos,scale in [('age',413,6.7),('cross',585,1.95)]:
                v,lo,up=[float(r[k+suffix]) for suffix in ('','_lo','_hi')]
                out+=f'<path d="M{pos} {yy}v32" stroke="#a8b6bc"/><path d="M{pos+scale*lo} {cy}H{pos+scale*up}" stroke="{color}" stroke-width="1.7"/><circle cx="{pos+scale*v}" cy="{cy}" r="3.7" fill="{color}"/><text x="{pos+106}" y="{cy+4}" text-anchor="end">{fmt(v)}</text>'
            yy+=32
    return out+'</svg>'
def discipline():
    return table(['Discipline','Mean age Δ','Mean cross Δ','Age gap','Cross gap'],[[disc[f]]+[fmt(B[f,k][c]) for c in ['mean','gap'] for k in ['age','cross']] for f in parents])
def checks():
    tests={'gap':'Main comparison','without_20':'Exclude economics','without_26':'Exclude mathematics','without_17':'Exclude computer science','without_31':'Exclude physics','placebo':'False break, 2018–19 vs 2021–22','no_pandemic_baseline':'Only 2018–19 as baseline','early':'Count 2023 in the later period','late':'Only 2025 in the later period','journal':'Journal articles only','noncovid':'Exclude COVID-related titles','coverage90':'Require 90% usable links for each outcome','trend':'Subtract projected pre-launch trends','ratio':'Rank by proportional marker growth'}
    return table(['Higher minus lower growth','Age · years','Cross · pp'],[[v,est('age',k),est('cross',k)] for k,v in tests.items()])
def render():
    text=Path('template.html').read_text(encoding='utf8')
    for name in ['trends','main_table','forest','discipline','checks']:
        text=text.replace('@@'+name+'@@',globals()[name]())
    assert '@@' not in text
    Path('report.html').write_text(text,encoding='utf8')
    if '--pdf' in sys.argv:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='chrome',headless=True)
            page=browser.new_page()
            page.goto(Path('report.html').resolve().as_uri())
            page.emulate_media(media='print')
            gaps=page.locator('section').evaluate_all('(els)=>els.map(e=>e.lastElementChild.getBoundingClientRect().top-e.lastElementChild.previousElementSibling.getBoundingClientRect().bottom)')
            print('Footer clearance in pixels',gaps)
            assert min(gaps)>5
            page.pdf(path='report.pdf',print_background=True,prefer_css_page_size=True)
            browser.close()
if __name__=='__main__':render()
