import json, sys
src=json.load(open(sys.argv[1],encoding='utf-8')); OUT=sys.argv[2]
def body_text(blocks):
    lines=[]
    for b in blocks:
        if b['type']=='paragraph': lines.append(b['text'])
        else:
            n=b['moveNumber']; w=b['white']; bl=b['black']
            if w and bl: s=f"{n}. {w}   {bl}"
            elif w: s=f"{n}. {w}"
            else: s=f"{n}. …   {bl}"
            if b.get('note'): s+=f" — {b['note']}"
            lines.append(s)
    return '\n'.join(lines)
def fit_font(text, width_pct, height_pct, base=13, minimum=10):
    # rough capacity estimate for a 0.707 page ~ 620px wide in a spread
    for fs in range(base, minimum-1, -1):
        page_w=560; page_h=page_w/0.707
        cpl=int((page_w*width_pct/100-8)/(fs*0.52)); lh=fs*1.38
        nlines=sum(max(1,-(-len(l)//cpl)) for l in text.split('\n'))
        if nlines*lh <= page_h*height_pct/100-8: return fs
    return minimum
def T(id,content,x,y,w,h,**st):
    return {'id':id,'type':'text','content':content,'x':x,'y':y,'width':w,'height':h,'style':st}
pages=[]
fw=src['sections'][0]
txt='\n\n'.join(p['text'] for p in fw['content'])
pages.append({'id':'page-010','title':'Trang [10] — Lời tòa soạn','printedPage':10,'background':{'type':'color','value':'#fffdf7'},
  'elements':[T('p010-title','LỜI TÒA SOẠN',8,7,84,6,fontSize=24,fontWeight='700',textAlign='center',color='#1f2a44'),
              T('p010-body',txt,8,16,84,62,fontSize=fit_font(txt,84,62,14),lineHeight=1.5,textAlign='justify',color='#222222'),
              T('p010-sign','ADAM HART-DAVIS\nJASON HART-DAVIS\nTháng 9 năm 1989',50,80,42,12,fontSize=13,fontWeight='600',textAlign='right',color='#1f2a44')]})
for p in src['problems']:
    pid=f"page-{p['printedPage']:03d}"; k=pid.replace('page-','p')
    meta=(f"{p['composer']}, {p['year']}" + (f", {p['award']}" if p['award'] else '')) if p['composer'] else '(Tên tác giả/năm bị cắt trong ảnh gốc)'
    body=body_text(p['content'])
    for bw in (50,46,42,38):
        by=15.5+bw*0.707+1; bh=94-by
        fs=fit_font(body,88,bh,13,10)
        if fs>=12: break
    sol=p['solution']
    notes=f"{p['task']['vi']}\nLời giải: "+' '.join((f"{i//2+1}. " if i%2==0 else '')+s for i,s in enumerate(sol['mainline']))+f"\nKết quả: {sol['resultVi']}"
    pages.append({'id':pid,'title':f"Trang {p['printedPage']} — {p['title']['vi']}",'printedPage':p['printedPage'],
      'problemId':p['id'],'background':{'type':'color','value':'#fffdf7'},
      'elements':[
        T(k+'-title',f"{p['title']['vi'].upper()}  ({p['title']['en'].upper()})",6,3,88,5,fontSize=20,fontWeight='700',color='#1f2a44'),
        T(k+'-meta',meta,6,8,88,3.5,fontSize=14,fontWeight='600',color='#333333'),
        T(k+'-task',p['task']['vi']+'  ('+p['task']['en']+')',6,11.5,88,3.5,fontSize=14,fontWeight='600',color='#1f4e8c'),
        {'id':k+'-board','type':'chessboard','x':round((100-bw)/2,2),'y':15.5,'width':bw,'height':round(bw*0.707,2),
         'title':p['title']['vi'],'fen':p['board']['fen'],'originalFen':p['board']['fen'],'orientation':p['board']['orientation'],
         'interactionMode':'legal','interactive':True,'arrows':[],'highlights':[],'notes':notes,
         'problemId':p['id'],'pgn':sol['pgn']},
        T(k+'-body',body,6,round(by,2),88,round(bh,2),fontSize=fs,lineHeight=1.38,color='#222222'),
        T(k+'-folio',str(p['printedPage']) if p['printedNumberVisible'] else '',44,95,12,3,fontSize=11,textAlign='center',color='#777777')]})
book={'id':src['id'],'title':src['title']+' — Trang 10–19 (Bản dịch tiếng Việt)',
      'description':'Irving Chernev. Lời tòa soạn và Thế cờ tàn 1–9.','status':'draft',
      'settings':{'sourceContent':'book.content.json','pageAspect':0.707},'pages':pages}
json.dump(book,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
for pg in pages: print(pg['id'], [ (e['id'],e.get('style',{}).get('fontSize')) for e in pg['elements'] if 'body' in e['id']])
