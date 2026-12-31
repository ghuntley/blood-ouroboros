from collections import Counter
import string,json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Source(str):pass
def convert(s,op,before='',after=''):
    m={ord(c):op(c) for c in set(s.replace(D,''))}
    out=Source(before+D.join(x.translate(m) for x in s.split(D))+after)
    out.raw=s
    return out
def compress(s,op):
    chars=list(dict(Counter(s.replace(D,'')+A).most_common()))
    avoid=A+''.join(map(op,chars))
    pool=''.join(c for c in string.ascii_letters+'_' if c not in avoid)
    keys=list(pool[:-9])+[a+b for a in pool[-9:] for b in pool[:-9]]
    m=dict(zip(chars,keys))
    return convert(s,m.__getitem__),[(c,m[c]) for c in A]+[(m[c],op(c)) for c in sorted(chars,key=lambda c:-len(m[c]))]
unit=['.go ! ', ".o'w ! ", '.og ! ', '.gg ! ', '.og *og ! ', '.oo ! ', '.gg *og ! ', '.og +oo ! ', '.gg +oo ! ', '.gg *gg ! ', '.og *oo ! ', '.gg *gg +og ! ', '.gg *gg +gg ! ', '.gg *oo -og ! ', '.gg *gg +oo ! ', '.gg *oo ! ', '.gg +oo *og ! ', '.gg *oo +og ! ', '.gg *gg *og ! ', '.gg *gg +oo +oo ! ', '.gg *oo +oo ! ', '.og +oo *gg ! ', '.oo *oo -gg ! ', '.oo *oo -og ! ', '.gg +oo *gg ! ', '.oo *oo ! ', ".oo *oo +o'w ! ", '.gg *gg *gg ! ', '.oo *oo +gg ! ', '.gg *gg *gg +og ! ', '.gg *og *oo ! ', '.oo *oo +gg +gg ! ', '.gg *gg *gg +oo ! ', '.gg *gg +og *gg ! ', '.gg *oo +og *og ! ', '.og +oo *oo ! ', '.gg *gg *og *og ! ', '.gg +oo *oo -gg ! ', '.gg +oo *oo -og ! ', '.gg *oo -og *gg ! ', '.gg +oo *oo ! ', ".gg +oo *oo +o'w ! ", '.gg *gg *oo -gg ! ', '.gg *gg *oo -og ! ', '.oo *oo -gg *og ! ', '.gg *gg *oo ! ', '.oo *oo -og *og ! ', '.gg *gg *oo +og ! ', '.gg *gg *oo +gg ! ', ".og *oo *oo -o'w ! ", '.og *oo *oo ! ', '.gg *oo +og *gg ! ', '.og *oo *oo +og ! ', '.og *oo *oo +gg ! ', '.gg *gg *gg *og ! ', '.gg *gg +og *oo ! ', '.oo *oo +gg *og ! ', '.gg *gg *gg *og +gg ! ', '.gg *gg *gg +og *og ! ', '.gg *gg *gg *og +oo ! ', '.gg *gg +gg *oo ! ', '.og +oo *gg *gg -og ! ', '.gg *gg +gg *oo +og ! ', '.og +oo *gg *gg ! ', '.gg *gg *gg +oo *og ! ', '.gg *oo -og *oo ! ', '.oo *oo -gg *gg ! ', '.gg *gg +oo *oo -gg ! ', '.gg *gg +oo *oo -og ! ', '.oo *oo -og *gg ! ', '.gg *gg +oo *oo ! ', '.gg *oo *oo -og -og ! ', '.gg *oo *oo -gg ! ', '.gg *oo *oo -og ! ', ".gg *oo *oo -o'w ! ", '.gg *oo *oo ! ', ".gg *oo *oo +o'w ! ", '.gg *oo *oo +og ! ', '.gg *oo *oo +gg ! ', '.gg *gg *gg *gg -og ! ', '.gg *oo *oo +oo ! ', '.gg *gg *gg *gg ! ', '.gg *oo *oo +og +oo ! ', '.gg *gg *gg *gg +og ! ', '.oo *oo +gg *gg ! ', '.gg *oo +og *oo ! ', '.gg *gg *gg *gg +oo ! ', '.gg *gg *gg +og *gg ! ', '.gg *gg *og *oo -og ! ', '.oo *oo +gg *gg +oo ! ', '.gg *gg *og *oo ! ', ".gg *gg *og *oo +o'w ! ", '.gg *gg *og *oo +og ! ', '.gg *gg *og *oo +gg ! ', '.gg *gg *oo +og *og ! ', '.gg *gg *og *oo +oo ! ', '.gg *gg *gg +oo *gg ! ', '.gg *oo +oo *oo -gg ! ', '.gg *oo +oo *oo -og ! ', '.gg *gg +og *gg *gg ! ', '.gg *oo +oo *oo ! ', ".gg *oo +oo *oo +o'w ! ", '.gg *oo +og *gg *og ! ', '.gg *oo +oo *oo +gg ! ', '.og *oo *oo +og *og ! ', '.og +oo *gg *oo ! ', '.og *oo *oo +gg *og ! ', '.og +oo *gg *oo +og ! ', '.gg *gg *gg *og *og ! ', ".oo *oo -gg *oo -o'w ! ", '.oo *oo -gg *oo ! ', '.gg +oo *oo -gg *gg ! ', '.oo *oo +gg *og *og ! ', '.oo *oo -gg *oo +gg ! ', '.gg +oo *oo -og *gg ! ', '.oo *oo -og *oo ! ', ".oo *oo -og *oo +o'w ! ", '.gg *oo -og *gg *gg ! ', '.gg +oo *gg *oo -og ! ', '.oo *oo *oo -gg -gg ! ', '.gg +oo *gg *oo ! ', '.oo *oo *oo -og -og ! ', '.oo *oo *oo -gg ! ', '.oo *oo *oo -og ! ', ".oo *oo *oo -o'w ! ", '.oo *oo *oo ! ', ".oo *oo *oo +o'w ! ", '.oo *oo *oo +og ! '].__getitem__
import atlas12e
def emit(c):return unit(ord(c))
def rubic(s):return convert(s,emit,'r u ','\n')
def table(d,k):return convert(d,emit)
def atformula(s):
    body,rules=compress(s.raw,emit)
    return 'x := "'+body+'";\n'+''.join('x := @ReplaceSubstring(x;"'+a+'";"'+b+'");\n' for a,b in rules)+'"r u " + x\n'
labels={'rubic56017':['Rubic','Sticker rotations and integer evaluation / CPython WASI']}
wrap={'rubic56017':rubic}
controls=[('.ww *ww !','@'),('.ww ( +ww ) !','H'),('r .ww *ww !',chr(25)),(".ww *ww ! r .ww *ww ! .ww *ww ! r' .ww *ww ! .ww *ww !",'@'+chr(25)*2+'@@')]
bad=['.xx !','( .gg !']
def register(reg):
    def prior(k,v,args,t,r):
        if k=='atformula':reg(k,v,['-B','/tools/sun56017c/formula.py'],t+[('@ReplaceSubstring("aba";"a";"x")','xbx\n')],r)
    atlas12e.register(prior)
    reg('rubic56017','python',['-B','/tools/sun56017c/main.py'],controls,'esolangs.org/w/index.php?title=Rubic&oldid=80194')
