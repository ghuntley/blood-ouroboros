def sako52(s):
 return ''.join('TEKST:\n'+x.removesuffix('\n')+'\n'+('LINIA\n' if x.endswith('\n') else '') for x in s.splitlines(keepends=True))+'STOP NASTEPNY\nKONIEC\n'
wrap={'sako52':sako52}
labels={'sako52':['SAKO','Polish text, jumps and single-word drum transfers / CPython WASI']}
end='STOP NASTEPNY\nKONIEC\n'
controls=[('TEKST:\nHELLO\nLINIA\n'+end,'HELLO\n'),('SKOCZ DO 2\nTEKST:\nA\n2 TEKST:\nB\n'+end,'B'),('A=6\nB=7\nPISZ NA BEBEN OD 100: A, B\nCZYTAJ Z BEBNA OD 100: X, Y\nZ=X*Y\nDRUKUJ 2.0: Z\n'+end,'42'),('A=5\nB=A+3\nDRUKUJ 1.0: B\n'+end,'8')]
negative='SKOCZ DO 9\n'+end
def register(reg):reg('sako52','python',['-B','/tools/arc53852b/run.py'],controls,'pl.wikipedia.org/wiki/SAKO')
