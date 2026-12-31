import json
D='__INSERT_TABLE__'
def emit(c):return ''.join(f'out {b} ' for b in f'{ord(c):08b}'[::-1])
class Program(str):pass
def bunkbed(s):
 assert s.isascii()
 x=Program(D.join(''.join('out '+b+' ' for b in v) for v in s.split(D)))
 x.target=s.target
 return x
def scheme(item):
 return '(define v (make-vector 128))(do ((i 0 (+ i 1))) ((= i 128)) (vector-set! v i (let f ((x i)(k 8)) (if (= k 0) "" (string-append (if (even? x) "out 0 " "out 1 ")(f (quotient x 2)(- k 1)))))))(for-each (lambda (c) (display (vector-ref v (char->integer c)))) (string->list '+json.dumps(item.target)+'))'
wrap={'bunkbed':bunkbed,'scheme':scheme}
rows=[('bunkbed','Bunk bed','Hakerh400 / QuickJS','esolangs.org/wiki/Bunk_bed',('a = all b cmp a b out 0 out 1 out 0 out 0 out 0 out 0 out 0 out 1 out 0','10000010'),('jmp go out 1 go: out 0 out 1 out 0 out 0 out 0 out 0 out 1 out 0','01000010'),'out 3')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsad-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
