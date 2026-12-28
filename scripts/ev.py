# score helper: predictions {sample no: (ind,[types],[sells])}
def load(f):
    out={}
    for l in open(f):
        l=l.split('#')[0].split()
        if len(l)<4: continue
        out[int(l[0])]=(l[1].split('/') if l[1]!='-' else [],set() if l[2]=='-' else set(l[2].split(',')),set() if l[3]=='-' else set(l[3].replace(',','')))
    return out
