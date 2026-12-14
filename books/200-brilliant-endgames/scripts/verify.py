import sys, io, chess, chess.pgn
sys.path.insert(0,'/tmp/scripts'); from pgns import P
for n,(fen,mt,res) in P.items():
    b=chess.Board(fen); st=b.status()
    pgn=f'[FEN "{fen}"]\n[SetUp "1"]\n\n{mt} *'
    g=chess.pgn.read_game(io.StringIO(pgn))
    errs=g.errors
    def walk(node,path):
        out=[]
        for i,v in enumerate(node.variations):
            out+=walk(v,path+[v.san()])
        if not node.variations:
            bb=node.board(); tag='MATE' if bb.is_checkmate() else 'STALEMATE' if bb.is_stalemate() else ('check' if bb.is_check() else '')
            out.append((' '.join(path),tag))
        return out
    print(f'== {n} valid={b.is_valid()} status={st!r} errors={errs}')
    for p,t in walk(g,[]): print('   ',t.ljust(9),p)
