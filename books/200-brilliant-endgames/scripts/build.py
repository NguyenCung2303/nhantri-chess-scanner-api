import re, html, zipfile, json, io, sys, hashlib
import chess, chess.pgn
sys.path.insert(0,'/tmp/scripts'); from pgns import P
SRC='/tmp/src/book.docx'; OUT=sys.argv[1]
raw=open(SRC,'rb').read(); sha=hashlib.sha256(raw).hexdigest()
d=zipfile.ZipFile(SRC).read('word/document.xml').decode()
body=d.split('<w:body>')[1]
items=re.findall(r'<w:tbl>.*?</w:tbl>|<w:p[ >].*?</w:p>',body,flags=re.S)
def ptxt(x): return html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<w:tab/>','\t',x))).strip()
def paras(x): return [t for t in (ptxt(p) for p in re.findall(r'<w:p[ >].*?</w:p>',x,flags=re.S)) if t]
seq=[]
for it in items:
    if it.startswith('<w:tbl>'):
        for r in re.findall(r'<w:tr[ >].*?</w:tr>',it,flags=re.S):
            seq.append(('row',[paras(c) for c in re.findall(r'<w:tc>.*?</w:tc>',r,flags=re.S)]))
    else:
        t=ptxt(it)
        if t: seq.append(('p',t))
# split into sections by "MỤC n/10"
secs=[]; cur=None
for kind,v in seq:
    if kind=='p' and v.startswith('MỤC '): cur={'marker':v,'items':[]}; secs.append(cur); continue
    if cur is not None: cur['items'].append((kind,v))
assert len(secs)==10, len(secs)
last=secs[-1]['items']; cut=[i for i,(k,v) in enumerate(last) if k=='p' and v.startswith('PHỤ LỤC')][0]
appendix=[v for k,v in last[cut:]]; secs[-1]['items']=last[:cut]
def parse_marker(m):
    g=re.search(r'MỤC (\d+)/10.*?Nguồn ảnh: (.*?) \((WIN_[^)]+)\)\s*\|\s*Số trang in trên sách: (\[?\d+\]?)(.*)',m)
    side='left' if 'Trang trái' in g.group(2) else 'right'
    pp=g.group(4); return dict(index=int(g.group(1)), photo=g.group(3), photoLabel=g.group(2).strip(), photoSide=side,
        printedPage=int(pp.strip('[]')), printedNumberVisible=not pp.startswith('['), printedPageNote=g.group(5).strip() or None)
VI_RESULT={'1-0':'Trắng thắng','1/2-1/2':'Hòa','0-1':'Đen thắng'}
MOVE_RE=re.compile(r'^(\d+)\s+(.+)$')
def content_blocks(items):
    out=[]
    for kind,v in items:
        if kind=='p': out.append({'type':'paragraph','text':v}); continue
        cells=v
        w=' '.join(cells[0]) if cells else ''; b=' '.join(cells[1]) if len(cells)>1 else ''
        m=MOVE_RE.match(w)
        if not m: raise ValueError(f'unexpected row {cells}')
        num=int(m.group(1)); wm=m.group(2).strip()
        row={'type':'moveRow','moveNumber':num,'white':None if wm.replace(' ','')=='...' else wm,'black':b or None}
        if row['black'] and '—' in row['black']:
            mv,note=[s.strip() for s in row['black'].split('—',1)]; row['black']=mv; row['note']=note
        out.append(row)
    return out
def mainline_check(blocks, game):
    """Ensure the move rows printed in the book equal the PGN main line."""
    sans=[n.san() for n in game.mainline()]
    printed=[]
    for b in blocks:
        if b['type']!='moveRow': continue
        for k in ('white','black'):
            s=b.get(k)
            if not s or s=='any': continue
            s=s.replace(' mate','#').replace('!','').replace('?','').strip()
            printed.append(s)
    norm=lambda s: s.replace('#','').replace('+','')
    assert [norm(x) for x in printed]==[norm(x) for x in sans], (printed,sans)
    return sans
def tree(node):
    """Main line as list of plies; each ply may hold variations (lists of plies)."""
    out=[]
    while node.variations:
        main=node.variations[0]
        ply={'san':main.san(),'uci':main.move.uci(),'fenAfter':main.board().fen()}
        if main.comment: ply['comment']=main.comment
        if main.nags: ply['nags']=sorted(main.nags)
        alts=[]
        for alt in node.variations[1:]:
            first={'san':alt.san(),'uci':alt.move.uci(),'fenAfter':alt.board().fen()}
            if alt.comment: first['comment']=alt.comment
            alts.append([first]+tree(alt))
        if alts: ply['variations']=alts
        out.append(ply); node=main
    return out
def final_state(game):
    b=game.end().board()
    return 'checkmate' if b.is_checkmate() else 'stalemate' if b.is_stalemate() else 'check' if b.is_check() else 'none'
book={'schemaVersion':'nt-chess-book/1','id':'200-brilliant-endgames',
 'title':'200 Brilliant Endgames','subtitle':{'vi':'Tài liệu giảng dạy & nghiên cứu cờ tàn — Bản dịch tiếng Việt'},
 'author':'Irving Chernev','editors':['Adam Hart-Davis','Jason Hart-Davis'],'editionYear':1989,
 'language':'vi','originalLanguage':'en','coverage':{'printedPages':[10,19],'items':'Lời tòa soạn + Thế cờ tàn 1–9'},
 'source':{'filename':'200_Brilliant_Endgames_Trang_10-19_VI_BanDep.docx','sha256':sha,
           'crossCheck':'200_Brilliant_Endgames_Trang_10-19_VI_BanDep.pdf (chỉ có 2 trang: Lời tòa soạn + Thế cờ tàn 1)'},
 'translatorNotes':{'title':'Phụ lục đối chiếu phạm vi & kiểm chứng thế cờ (ghi chú của người dịch, không phải nội dung sách gốc)','lines':appendix[1:]},
 'sections':[],'problems':[]}
for sec in secs:
    meta=parse_marker(sec['marker']); its=sec['items']
    if meta['index']==1:
        title=its[0][1]; paras_=[v for k,v in its[1:-1]]; sig=its[-1][1]
        book['sections'].append({'id':'editors-note','type':'foreword','title':{'vi':'Lời tòa soạn','en':"Editor's Note"},
            'printedPage':meta['printedPage'],'printedNumberVisible':meta['printedNumberVisible'],
            'source':{k:meta[k] for k in ('photo','photoLabel','photoSide')},
            'content':[{'type':'paragraph','text':t} for t in paras_],
            'signature':{'names':['Adam Hart-Davis','Jason Hart-Davis'],'date':{'vi':'Tháng 9 năm 1989','en':'September 1989'}}})
        assert 'ADAM HART-DAVIS' in sig
        continue
    head=its[0][1][0]  # header cell paragraphs
    rest=its[1:]
    h0=head[0]; m=re.match(r'^(\[?)THẾ CỜ TÀN (\d+)\]?\s+\(ENDING (\d+)\)',h0); n=int(m.group(2))
    titleReconstructed=bool(m.group(1))
    notes=[x.replace('Ghi chú đối chiếu: ','') for x in head if x.startswith('Ghi chú đối chiếu')]
    fenline=[x for x in head if x.startswith('FEN:')][0][4:].strip()
    taskline=[x for x in head if x.startswith('Trắng đi trước') or x.startswith('Đen đi trước')][0]
    others=[x for x in head[1:] if not (x.startswith('Ghi chú') or x.startswith('FEN:') or x is taskline)]
    composer=None; year=None; award=None
    if others:
        cm=re.match(r'^(.*?),\s*(\d{4})(?:,\s*(.*))?$',others[0]); composer=cm.group(1); year=int(cm.group(2)); award=cm.group(3)
    fen,mt,res=P[n]; assert fen==fenline,(n,fen,fenline)
    blocks=content_blocks(rest)
    pgn=f'[Event "200 Brilliant Endgames — Ending {n}"]\n[White "?"]\n[Black "?"]\n[Result "{res}"]\n[SetUp "1"]\n[FEN "{fen}"]\n'+(f'[Annotator "{composer}, {year}"]\n' if composer else '')+f'\n{mt} {res}'
    g=chess.pgn.read_game(io.StringIO(pgn)); assert not g.errors
    sans=mainline_check(blocks,g)
    goal='win' if 'thắng' in taskline else 'draw'
    tm=re.match(r'^(.*?)\s+\((.*)\)$',taskline)
    board=chess.Board(fen)
    review=[]
    if titleReconstructed: review.append({'level':'info','field':'title','note':notes[0] if notes else 'Tiêu đề được dựng lại.'})
    if composer and ('Afansiev' in composer or 'Duizov' in composer):
        review.append({'level':'warning','field':'composer','note':'Có thể sai chính tả do đọc ảnh: tên thường gặp là "A. Afanasiev, E. Dvizov" (Афанасьев, Двизов). Cần đối chiếu ảnh gốc.'})
    if composer is None: review.append({'level':'warning','field':'composer','note':'Tên tác giả/năm bị cắt khỏi ảnh gốc, chưa có dữ liệu.'})
    book['problems'].append({
        'id':f'ending-{n:03d}','number':n,'title':{'vi':f'Thế cờ tàn {n}','en':f'Ending {n}'},
        'titleReconstructed':titleReconstructed,
        'composer':composer,'year':year,'award':award,
        'task':{'sideToMove':'white' if board.turn else 'black','goal':goal,'vi':tm.group(1),'en':tm.group(2)},
        'printedPage':meta['printedPage'],'printedNumberVisible':meta['printedNumberVisible'],
        'source':{k:meta[k] for k in ('photo','photoLabel','photoSide')},
        'board':{'fen':fen,'orientation':'white',
                 'pieces':{'white':sorted(chess.square_name(s)+board.piece_at(s).symbol().upper() for s in chess.SquareSet(board.occupied_co[chess.WHITE])),
                           'black':sorted(chess.square_name(s)+board.piece_at(s).symbol().upper() for s in chess.SquareSet(board.occupied_co[chess.BLACK]))}},
        'content':blocks,
        'solution':{'result':res,'resultVi':VI_RESULT[res],'finalState':final_state(g),'mainline':sans,'moves':tree(g),'pgn':pgn},
        'review':{'board':'VERIFIED_BY_RULES','text':'OK' if all(r['level']=='info' for r in review) else 'NEEDS_REVIEW','items':review}})
json.dump(book,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('ok',len(book['problems']),'problems')
for p in book['problems']: print(p['id'],p['printedPage'],p['composer'],p['year'],p['task']['goal'],p['solution']['finalState'],p['review']['board'],p['review']['text'])
