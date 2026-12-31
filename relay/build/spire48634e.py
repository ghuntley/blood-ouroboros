def prog(x):return 'GET "libhdr"\nLET start() = VALOF $( '+x+'; RESULTIS 0 $)\n'
def encode(s):return prog('writes("'+s.replace('*','**').replace('"','*"').replace('\n','*n').replace('\r','*r').replace('\t','*t')+'")')
wrap={'bcpl':encode}
labels={'bcpl':['BCPL','BCPL start routine, locals and output subset with extended string size / CPython WASI']}
controls=[(prog('LET x = 6; x := x + 1; writen(x * 6)'),'42'),(prog('LET letter = 65; wrch(letter); newline()'),'A\n'),(encode('a*\n"'),'a*\n"')]
negative=prog('wrch(z)')
def register(reg):reg('bcpl','python',['-B','/tools/spire48634e/run.py'],controls,'www.cl.cam.ac.uk/~mr10/BCPL.html')
