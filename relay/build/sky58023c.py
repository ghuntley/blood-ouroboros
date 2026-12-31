D='__INSERT_TABLE__'
def encode(s):
 a,b=s.split('BOOT\n')
 assert "'" not in s and b.endswith('O\n')
 def pack(t):
  assert t[1::2]=='\n'*(len(t)//2) and len(t)%2==0
  return t[::2]
 body=D.join(pack(x) for x in b.split(D))
 return "mode main. main <- write('"+a+"BOOT\n') & name('"+body+"',L) & emit(L). mode emit(list?). emit([H|T]) <- put(H) & nl & emit(T). emit([])."
controls=[("mode main. main <- put(6*11) & nl.",'B\n'),("mode main. main <- name('dog',S) & emit(S). mode emit(list?). emit([]). emit([A|B]) <- put(A) & put(33) & emit(B).",'d!o!g!'),("mode main. main <- write('hello') & put(32) & write('world').",'hello world'),("mode main. main <- X is 3*7 & write(X).",'21')]
bad="mode main. main <- put(X)."
# registered
wrap={'parlog23':encode}
labels={'parlog23':['Parlog','Parlog modes, sequential conjunction, arithmetic, ground name/2, output and recursive list procedures subset / CPython WASI']}
def register(reg):reg('parlog23',"python",["-B","/tools/sky58023c.py"],controls,'parlog.com/shared/parlogw.pdf')
