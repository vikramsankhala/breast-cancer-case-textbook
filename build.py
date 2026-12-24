"""Build textbook.md and the web book. Listings and outputs are copied from the tested package."""
import re, subprocess, sys
from pathlib import Path
R=Path(__file__).parent; S=R/'src'; sys.path.insert(0,str(S))
from figures import F
def code(m):
    path,rest=m[1].split(':',1)
    text=(R/'lab'/path.removeprefix('../lab/')).read_text().rstrip('\n')
    if path.endswith('.md'): return '\n'.join('> '+l for l in re.sub(r'(?m)^# (.*)',r'**\1**\n',text).split('\n'))
    a,b=PICK.match(rest).groups() if rest!=':' else ('','')
    i=text.index(a); i=text.rfind('\n',0,i)+1
    if a.lstrip().startswith(('def ','class ','@')) and text[:i].rstrip().split('\n')[-1].startswith('@'): i=text.rstrip().rfind('\n',0,text[:i].rstrip().rfind('@')) +1
    j=text.index(b,i+len(a)) if b else len(text)
    j=text.rfind('\n',0,j)+1 if b else j
    out=text[i:j]
    if b.lstrip().startswith('def '): out=re.sub(r'(\n@[^\n]*)+\s*$','',out)
    out=re.sub(r'\n(# [^\n]*|---)\s*$','',out.rstrip())
    lang={'.py':'python','.sql':'sql','.yaml':'yaml','.yml':'yaml'}.get(Path(path).suffix,'dockerfile')
    return f'```{lang}\n{out.strip(chr(10))}\n```\n\n[{path}]{{.src}}'
PICK=re.compile(r'(.*?):(?=$|def |class |@|    (?:async )?def |ADD_|UPSERT|if |kind|spark|if __)(.*)$',re.S)
def expand(t,html):
    t=re.sub(r'\{\{code:(.*?)\}\}',code,t)
    t=re.sub(r'\{\{out:(\w+)\}\}',lambda m:'```text\n'+(R/'outputs'/f'{m[1]}.txt').read_text().rstrip()+'\n```',t)
    cap=lambda k:re.search(r'<figcaption>(.*?)</figcaption>',F[k])[1]
    return re.sub(r'\{\{fig:(\w+)\}\}',lambda m:'```{=html}\n'+F[m[1]]+'\n```' if html else f'*Figure: {cap(m[1])}*',t)
parts=[(S/n).read_text() for n in ('0-front.md','1-case.md')]+['# Part Two. The Monday List\n\n'+(S/'2-engineering-a.md').read_text(),(S/'3-engineering-b.md').read_text(),(S/'4-engineering-c.md').read_text(),(S/'5-back.md').read_text()]
raw='\n\n'.join(parts)
for k in ('glossary','timeline','checklist'): raw=raw.replace('{{%s}}'%k,(S/f'{k}.md').read_text())
md=expand(raw,False); assert '{{' not in re.sub(r'\$\{\{.*?\}\}','',md),re.findall(r'(?<!\$)\{\{.{40}',md)
head='# Ranking Breast Cancer Progression Risk\n\n**A case-based textbook. Second edition, December 2026.**\n\n**Author:** Vikram Singh Sankhala\n\n'
(R/'textbook.md').write_text(head+re.sub(r'\]\{\.src\}',']',md))
subprocess.run(['pandoc','-f','markdown-yaml_metadata_block+raw_attribute+autolink_bare_uris','-t','html5','--template',S/'template.html','--toc','--toc-depth=2','--no-highlight' if False else '--highlight-style=kate','-o',R/'web/index.html'],input=expand(raw,True),text=True,check=True)
h=(R/'web/index.html').read_text()
h=re.sub(r'<table[^>]*>',lambda m:'<div class="scroll" tabindex="0" role="group" aria-label="Table"><table>',h).replace('</table>','</table></div>')
h=re.sub(r'<div class="answers">','<details class="answers"><summary>Compare your answers</summary><div>',h)
h=re.sub(r'(<details class="answers">.*?</div>)',r'\1</details>',h,flags=re.S)
h=re.sub(r'<div class="check">','<div class="check"><h4>Check yourself</h4>',h)
h=re.sub(r'<colgroup>.*?</colgroup>','',h,flags=re.S)
(R/'web/index.html').write_text(h)
print(len(md.split()),'words',len(h)//1024,'KB')
