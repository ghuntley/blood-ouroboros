write=' WRITE CHAR POP 2 0 '
def main(x):return 'FUNC MAIN '+x+' RET\n'
def enc(s):
 assert s.isascii()
 parts=[]
 for j,t in enumerate(s.split('"')):
  if j:parts.append('CONST INT 17 COPY 1 0 + INT'+write)
  if t:parts.append('CONST CHAR "'+t+'"'+write)
 return main(''.join(parts))
wrap={'vcode19':enc}
labels={'vcode19':['VCODE','NESL 3.1 vector stack IL and WRITE CHAR / CPython WASI']}
reject={'vcode19':main('CONST INT ( 65 66 ) CONST INT 1 + INT')}
def dyn(d,k):return d
def register(reg):
 reg('vcode19','python',['-B','/tools/sky58019d/main.py'],[
 (main('CONST INT ( 13 22 ) CONST INT ( 5 3 ) * INT'+write),'AB'),
 (main('CONST CHAR "fg" CONST INT ( 2 2 ) - INT'+write),'de'),
 (main('CONST CHAR "Hi" COPY 1 0'+write+write),'HiHi')],
 'www.cs.cmu.edu/afs/cs.cmu.edu/project/scandal/public/code/nesl/nesl.tar.gz')
