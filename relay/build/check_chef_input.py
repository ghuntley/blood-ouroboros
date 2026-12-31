from slotcodec import decode
from blocks import *
from test import *
names,data=construct(True)
table=data.decode().split('r#"')[1].split('"#')[0]
pieces=table.split('X')
def group(i):
 return decode(i,pieces[2*i])+java_table(table,order(True)[i][1].split()[0]).encode()+decode(i,pieces[2*i+1])
source=group(19)
for n in order(True)[19][1].split():source=run(n,source)
Path(sys.argv[1]).write_bytes(source)
