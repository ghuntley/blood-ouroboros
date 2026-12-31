from slotcodec import decode
from blocks import *
from test import *
names,data=construct(True)
table=data.decode().split('r#"')[1].split('"#')[0]
pieces=table.split('X')
def group(i):
 return decode(i,pieces[2*i])+java_table(table,order(True)[i][1].split()[0]).encode()+decode(i,pieces[2*i+1])
first=int(sys.argv[1]);last=int(sys.argv[2])
for i in range(first,last):
 source=group(i)
 print('Group',i,flush=True)
 for n in order(True)[i][1].split()+order(True)[i+1][0].split():
    t=time.monotonic()
    source=run(n,source)
    print(n,len(source),round(time.monotonic()-t,3),flush=True)
 target=group(i+1)
 if source!=target:
    k=next((j for j,(x,y) in enumerate(zip(source,target)) if x!=y),min(len(source),len(target)))
    raise ValueError((k,source[k:k+40],target[k:k+40]))
print('Exact')
