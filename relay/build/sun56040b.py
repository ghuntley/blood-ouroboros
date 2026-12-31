from collections import Counter
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
nums={1:'1'}
for n in range(2,128):
 nums[n]=min([nums[x]+nums[n-x]+'+' for x in range(1,n)]+[nums[x]+nums[n//x]+'*' for x in range(2,n) if n%x==0],key=len)
def enc(c):return nums[ord(c)]+'P'
def table(d):return d.translate({i:enc(chr(i)) for i in range(1,128)})
def shrink(s):
 for c,n in [('Q',64),(chr(92),128)]:
  s=s.replace(c*n,c+chr(1)*(n-1))
 return s
def emit(s):
 assert s.isascii() and '\0' not in s
 s=D.join(map(shrink,s.split(D)))
 x=Program(D.join(q.translate({i:(enc(chr(i)) if i>1 else 'P') for i in range(1,128)}) for q in s.split(D)));x.raw=s
 return x
def parent(s):
 a,b=s.raw.split(D)
 chars=abc+''.join(k for k,_ in Counter(a+b).most_common() if k not in abc)
 letters=abc+'ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOQRSTUVWYZ'
 codes=dict(zip(chars,list(letters)+['!'+k for k in letters]+['?'+k for k in letters]))
 marker=codes.get(chr(1),'$')
 def pack(v):
  x=v.translate(str.maketrans(codes))
  return x.replace(marker*127,'~').replace(marker*63,'#')
 ans='('+pack(a)+D+pack(b)+')'
 ans='d(~)'+ans+'('+marker*127+')'
 ans='d(#)'+ans+'('+marker*63+')'
 ans='d(1)'+ans+'(@)'
 for c in reversed(chars):
  ans='d('+codes[c].replace('1','@')+')'+ans+'('+(enc(c) if c!=chr(1) else 'P')+')'
 return ans+'\n'
wrap={'staks56040':emit}
labels={'staks56040':['Staks','Stack arithmetic and ASCII output / C WASI']}
cases=[('11+11+*P','\x04'),('1'+nums[66]+'-P','A'),(nums[72]+nums[73]+':P:P','HI'),(emit('Stack!'),'Stack!')]
bad=['P','11-11-/P','*']
def register(reg):reg('staks56040','sun56040b',[],cases,'esolangs.org/w/index.php?title=Staks&oldid=168117')
