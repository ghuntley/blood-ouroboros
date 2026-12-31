import re
def macaulay(s):
    def slash(m):
        n=len(m[0])
        return '/'*(n*2 if m.end()==len(s) else max(n,n*2-2))
    return 'stdio << ///'+re.sub('/+',slash,s)+'/// << flush;\n'
wrap={'macaulay2':macaulay}
labels={'macaulay2':['Macaulay2','Local ZZ arithmetic, byte strings and stream evaluator / CPython WASI']}
tests=[
 ('n = 3; stdio << (2^(n+1) + 2*3) << endl;', '22\n'),
 ('a = ///word///; << #a << ":" << a << flush;', '4:word'),
 ('<< 2^100 << endl << 7*6 << flush;', '1267650600228229401496703205376\n42'),
 ('stdio << ///-- //// -- ///////// << flush;', '-- /// -- ///'),
 (macaulay('a///b\\n"\n///'),'a///b\\n"\n///')]
def register(reg):
    reg('macaulay2','python',['-B','/tools/atlas40b.py'],tests,'macaulay2.com/doc/Macaulay2/share/doc/Macaulay2/Macaulay2Doc/html/_printing_spto_spthe_spscreen.html')
