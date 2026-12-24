"""Hand-drawn SVG figures. Colours come from the page's CSS variables."""
E='text-anchor="end"';M='text-anchor="middle"'
def t(x,y,s,a='',size=15,b=0,fill=''):
    return f'<text x="{x}" y="{y}" {a} style="font-size:{size}px{";font-weight:700" if b else ""}{";fill:var(--"+fill+")" if fill else ""}">{s}</text>'
def box(x,y,w,h,title,sub='',c='ha'):
    f,on={'ha':('ha','on'),'mg':('mg','on'),'eo':('eo','ink')}[c]
    s=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="var(--{f})"/>'
    lines=sub.split('|') if sub else []
    y0=y+h/2+5-9*len(lines)
    s+=t(x+w/2,y0,title,M,16,1,on)
    for i,l in enumerate(lines): s+=t(x+w/2,y0+19*(i+1),l,M,13.5,0,on)
    return s
def arr(x1,y1,x2,y2,dash=''):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="var(--mg)" stroke-width="2.5" fill="none" marker-end="url(#ah)" {dash}/>'
def curve(d): return f'<path d="{d}" stroke="var(--mg)" stroke-width="2.5" fill="none" marker-end="url(#ah)"/>'
DEF='<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--mg)"/></marker></defs>'
def svg(w,h,body,label,cap): 
    return f'<figure><div class="scroll" tabindex="0" role="group" aria-label="Figure, scrolls sideways on small screens"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}" style="min-width:{min(w,680)}px">{DEF}{body}</svg></div><figcaption>{cap}</figcaption></figure>'
def dia(x,y): return f'<path d="M{x} {y-9}l9 9-9 9-9-9z" fill="var(--mg)"/>'
def cir(x,y): return f'<circle cx="{x}" cy="{y}" r="7" fill="var(--bg)" stroke="var(--ha)" stroke-width="3"/>'
F={}
# wall
b='<rect x="90" y="0" width="210" height="176" rx="8" fill="var(--eo2)"/>'
for i,(n,e,ev,l) in enumerate([('Asha',470,1,'progressed, day 320'),('Meera',430,0,'moved away, day 290'),('Leela',345,1,'progressed, day 150')]):
    y=36+i*50; b+=t(0,y+5,n,'',16,1)+f'<path d="M96 {y}H{e}" stroke="var(--ha)" stroke-width="5"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="var(--ha)"/>' for x in {'Asha':[102,160,222,282],'Meera':[102],'Leela':[102,222]}[n])+(dia(e,y) if ev else cir(e,y))+t(e+18,y+5,l)
b+='<path d="M300 0V176" stroke="var(--mg)" stroke-width="6"/>'+t(195,200,'You may use days 0 to 99',M,15,1)+t(312,200,'You predict what follows','',15,1)+t(310,20,'Day 99','',15,1,'mg')
F['wall']=svg(720,212,b,'Three patients on a timeline with a wall at day 99','You stand at the wall. Everything to its left may be used, for each woman. Dots are visits. A diamond is progression. An open circle means that watching stopped.')
# pairs
P=[('A',60,1),('B',120,1),('C',200,1),('D',90,0)]
b=''
for i,(n,d,e) in enumerate(P):
    y=24+i*38;x=30+d*1.35;b+=t(0,y+5,n,'',17,1)+f'<path d="M30 {y}H{x}" stroke="var(--ha)" stroke-width="5"/>'+(dia(x,y) if e else cir(x,y))+t(x+16,y+5,f'day {d}'+('' if e else ', then unknown'))
for i,(p,ok) in enumerate([('A before B',1),('A before C',1),('A before D',1),('B before C',1),('B and D',0),('C and D',0)]):
    x=455+(i%2)*132;y=6+(i//2)*50
    b+=f'<rect x="{x}" y="{y}" width="124" height="40" rx="8" fill="var(--{"ha" if ok else "eo2"})"/>'+t(x+62,y+25,p+(' ✓' if ok else ' ?'),M,15,ok,'on' if ok else 'ink')
F['pairs']=svg(720,160,b,'Four patients and their six pairs; four can be judged','Four patients make six pairs. Four can be judged. The two with D cannot, because D was last seen on day 90 and B and C progressed later.')
# road
X=lambda v:70+(v-.60)*3000; Y=lambda v:290-(v-.60)*1000
b=''
for v in (.60,.65,.70,.75,.80): b+=f'<path d="M70 {Y(v):.0f}H560" stroke="var(--line)"/>'+t(62,Y(v)+5,f'{v:.2f}',E,14)
for v in (.60,.65,.70,.75): b+=t(X(v),312,f'{v:.2f}',M,14)
def line(s): 
    a=.60;b_=.735
    return f'M{X(a):.0f} {Y(2*s-a):.0f}L{X(b_):.0f} {Y(2*s-b_):.0f}'
b+=f'<path d="{line(.67)}" stroke="var(--ha)" stroke-width="3" fill="none"/><path d="{line(.72)}" stroke="var(--mg)" stroke-width="4" fill="none"/>'
b+=t(X(.735)+8,Y(1.34-.735)+5,'public 0.67','',15,1,'ha')+t(X(.735)+8,Y(1.44-.735)+5,'public 0.72','',15,1,'mg')
b+=f'<circle cx="{X(.6246):.0f}" cy="{Y(.7154):.0f}" r="8" fill="var(--ha)"/>'+t(X(.6246)+14,Y(.7154)-8,'you today','',15,1)
for a,c in ((.6246,.8154),(.66,.78),(.70,.74)): b+=f'<circle cx="{X(a):.0f}" cy="{Y(c):.0f}" r="7" fill="var(--mg)"/>'+t(X(a)+12,Y(c)-7,f'{a:.2f} and {c:.2f}'.replace('0.82','0.815'),'',14)
b+=t(315,338,'Registry C-index',M,15,1)+t(70,18,'Trial C-index','',15,1)
F['road']=svg(700,350,b.replace('Y(2*s','Y(2*s'),'Line chart of registry against trial C-index for public scores of 0.67 and 0.72','Every point on a line gives the same public score. To move from the violet line to the pink one, you can go right (better on registry), up (better on trials), or both. “You today” assumes that your registry half on the public board equals your OOF.')
# landmark windows
b=''
for i,(l,a,c,k) in enumerate([('Whole window',0,99,'ha'),('First 28 days',0,28,'ha'),('Last 28 days',72,99,'ha'),('First edition: day 30',0,30,'no')]):
    y=22+i*42;x=190
    b+=t(0,y+6,l,'',15,1)+f'<rect x="{x}" y="{y-13}" width="396" height="26" rx="6" fill="var(--eo2)"/><rect x="{x+a*4}" y="{y-13}" width="{(c-a)*4}" height="26" rx="6" fill="var(--{k})"/>'
b+=t(330,154,'thrown away for no gain','',14,0,'ink')+'<path d="M586 2V172" stroke="var(--mg)" stroke-width="5"/>'+t(596,22,'day 99','',15,1,'mg')
for d in (0,28,56,84): b+=t(190+d*4,194,f'day {d}',M if d else '',14)
F['landmark']=svg(680,202,b,'Bars showing which days each feature window uses','Three windows worth comparing, all inside the allowed 99 days. A day 30 landmark would discard the rest.')
# system
b=box(0,70,120,76,'Hospitals','three APIs','eo')+box(160,70,120,76,'Pipeline','check, tidy,|score')+box(320,70,120,76,'Database','every Monday|kept')+box(480,70,120,76,'Service','checks who asks')+box(640,70,110,76,'Clinic','reads the list','eo')
for x in (120,280,440,600): b+=arr(x+3,108,x+37,108)
b+=box(160,190,120,56,'Case notes','textbook','eo')+box(320,190,120,56,'Assistant','explains, cites','mg')+arr(283,218,317,218)+curve('M440 218H540V150')
b+=t(0,24,'Every Monday at 05:00, inside containers','',15,1)+t(0,44,'Each change is tested before it reaches this row.','',14)
F['system']=svg(752,250,b,'Architecture: hospitals to pipeline to database to service to clinic, with a separate assistant reading case notes','The Monday list as a system. The assistant below reads case notes only. No arrow runs from patients to it.')
# backoff
b='';x0=20
b+=t(0,18,'Longest wait before each new try','',15,1)
for i,w in enumerate((1,2,4,8)):
    y=34+i*36;b+=t(0,y+19,f'after try {i+1}','',14)+f'<rect x="100" y="{y}" width="{w*66}" height="26" rx="5" fill="var(--eo)"/>'
    for r in (.18,.47,.83): b+=f'<circle cx="{100+w*66*r:.0f}" cy="{y+13}" r="5" fill="var(--mg)"/>'
    b+=t(108+w*66,y+19,f'{w} second'+('s' if w>1 else ''),'',14)
F['backoff']=svg(720,184,b,'Bars that double: 1, 2, 4, 8 seconds, with random points inside','Each bar doubles. Each dot is one clinic, which picks a random moment inside the bar, so the clinics do not all return together.')
# pipeline
b=''
S=[('Extract','visits arrive'),('Check','contract'),('Transform','one row each'),('Score','Cox model'),('Check','complete?'),('Load','upsert')]
for i,(a,c) in enumerate(S):
    x=i*124;b+=box(x,20,104,66,a,c,'mg' if a=='Check' else 'ha')+(arr(x+106,53,x+121,53) if i<5 else '')
b+=arr(176,88,176,122)+box(116,126,120,44,'Dead letter','','eo')+t(176,190,'bad rows, with reasons',M,14)+arr(300,88,300,122)+box(240,126,120,44,'Checkpoint','','eo')+t(300,206,'reused after a crash',M,14)+arr(548,88,548,122)+box(488,126,120,44,'Stop','','eo')+t(548,190,'if anyone is missing',M,14)
F['pipeline']=svg(728,214,b,'Six pipeline stages with dead letter, checkpoint and stop','The pink boxes can say no. One bad row steps aside. A bad file stops the run.')
# pyramid
b=''
for i,(l,w,n,k) in enumerate([('Few','160','End to end, on the real system','mg'),('Some','300','Integration: parts together','ha'),('Many','440','Unit: one function','ha')]):
    w=int(w);y=10+i*58;b+=f'<path d="M{230-w/2+24} {y}H{230+w/2-24}L{230+w/2} {y+50}H{230-w/2}Z" fill="var(--{k})"/>'+t(230,y+32,l,M,17,1,'on')+t(470,y+31,n)
b+='<rect x="10" y="190" width="440" height="40" rx="8" fill="var(--eo)"/>'+t(230,215,'Every run',M,16,1)+t(470,215,'Data quality: is today’s input fit?')
F['pyramid']=svg(720,236,b,'Test pyramid: many unit tests, some integration, few end to end, and data checks on every run','Many small fast tests, fewer large slow ones. Data checks lie underneath because they run with every Monday list, not only when the code changes.')
# k8s
b='<rect x="150" y="4" width="430" height="226" rx="14" fill="none" stroke="var(--ha)" stroke-width="2" stroke-dasharray="7 5"/>'+t(166,26,'Namespace: monday','',14,1)
b+=box(0,90,110,60,'Calendar app','','eo')+arr(112,120,176,120)+box(180,90,110,60,'Service','one address')+arr(292,108,356,70)+arr(292,132,356,170)+box(360,42,190,56,'Pod 1','ready','mg')+box(360,142,190,56,'Pod 2','ready','mg')+t(455,218,'HPA adds more when busy',M,14)
b+=box(612,42,108,56,'Settings','ConfigMap','eo')+box(612,142,108,56,'Passwords','Secret','eo')+arr(610,70,554,70)+arr(610,170,554,170)
F['k8s']=svg(724,234,b,'A service in front of two pods inside a namespace','Callers know one address. Behind it, pods may come and go.')
# cicd
b=''
for i,(a,c,k) in enumerate([('Branch','you','eo'),('Checks','machine','ha'),('Review','colleague','eo'),('Main','','ha'),('Image','machine','ha'),('Approve','named person','eo'),('Live','','mg')]):
    x=i*106;b+=box(x,16,88,64,a,c,k)+(arr(x+90,48,x+103,48) if i<6 else '')
b+=curve('M150 84V116H44V86')+t(97,136,'red: fix and try again',M,14)+curve('M680 84V116H468V86')+t(574,136,'unhealthy: go back to the last image',M,14)
F['cicd']=svg(728,146,b,'Path of a change from branch through checks, review, image and approval to live','Violet steps are done by machines, pale ones by people. Both arrows back are part of the design.')
# rag
b=t(0,16,'Once, and again when a chapter changes','',15,1)
for i,(a,c) in enumerate([('Read','PDF, Word, web'),('Cut','chunks'),('Embed','numbers'),('Index','words + vectors')]): b+=box(i*184,28,156,58,a,c)+(arr(i*184+158,57,i*184+181,57) if i<3 else '')
b+=t(0,130,'For every question','',15,1)
for i,(a,c) in enumerate([('Question',''),('Search twice','merge by rank'),('Shortlist','re-rank, vary'),('Ask','with citations'),('Check','or “I do not know”')]): b+=box(i*146,142,126,62,a,c,'mg' if i==4 else 'eo')+(arr(i*146+128,173,i*146+143,173) if i<4 else '')
b+=curve('M630 88C630 122 260 100 220 138')
F['rag']=svg(712,210,b,'RAG in two rows: building the index, then answering a question','The upper row prepares the library. The lower row runs for each question and may end in “I do not know”.')
# medallion
b=''
for i,(a,c,d,k) in enumerate([('Bronze','as it arrived',['Leela 56: 2','Leela 56: 2 again','Meera 0: 9'],'eo'),('Silver','checked, no repeats',['Leela 56: 3, corrected','Meera 0: 1, resent',''],'ha'),('Gold','ready to use',['One row per patient','','' ],'mg')]):
    x=i*250;b+=box(x,8,200,62,a,c,k)+''.join(t(x+6,98+j*22,l) for j,l in enumerate(d))+(arr(x+204,39,x+244,39) if i<2 else '')
F['medallion']=svg(704,152,b,'Bronze, silver and gold layers','Each layer is built from the one before, so a mistake in a later layer can always be rebuilt.')
