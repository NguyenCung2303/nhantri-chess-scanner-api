import json,base64,sys
c=json.load(open('/mnt/project-files/200-brilliant-endgames/book.content.json',encoding='utf-8'))
keep={'sections':c['sections'],'problems':[{k:p[k] for k in ('id','number','title','titleReconstructed','composer','year','award','task','printedPage','printedNumberVisible','board','content','review')}|{'solution':{'moves':[{'san':m['san'],'uci':m['uci'],'fenAfter':m['fenAfter']} for m in p['solution']['moves']]}} for p in c['problems']]}
D='/mnt/user-data/uploads/NhanTri-Codex-Scanner/public/images/chesspieces/'
pcs={k:'data:image/png;base64,'+base64.b64encode(open(D+k+'.png','rb').read()).decode() for k in [s+t for s in 'wb' for t in 'KQRBNP']}
t=open('/tmp/scripts/flip_template.html',encoding='utf-8').read()
t=t.replace('__DATA__',json.dumps(keep,ensure_ascii=False).replace('</','<\\/')).replace('__PIECES__',json.dumps(pcs))
open(sys.argv[1],'w',encoding='utf-8').write(t); print(len(t))
