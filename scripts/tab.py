import re,html,sys
def tables(p):
    h=open(p,errors='ignore').read(); out=[]
    for t in re.findall(r'(?is)<table.*?</table>',h):
        out.append([[' '.join(html.unescape(re.sub(r'<[^>]+>',' ',c)).split()) for c in re.findall(r'(?is)<t[dh]\b[^>]*>(.*?)</t[dh]>',r)] for r in re.findall(r'(?is)<tr\b.*?</tr>',t)])
    return out
if __name__=='__main__':
    for p in sys.argv[1:]:
        for t in tables(p):
            print('==',p,len(t))
            for r in t: print(' | '.join(r)[:230])
