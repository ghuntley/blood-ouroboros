from pathlib import Path
boot=Path(__file__).with_name('lazyk-boot.dat').read_text()
def lazy(s):
 return 'k`'+''.join('``s'*8+'i'+''.join('`kk' if bit=='0' else '`ki' for bit in format(ord(c),'07b')) for c in s)+boot
def inter(s):
 seq=[]
 for c in s:
  for i in range(8):
   if i%4==0:seq.extend(['PLEASE DO NOT THANK','DO READ '+('OUT' if ord(c)&(1<<i) else 'NAUGHT')])
   else:seq.append('DO READ '+('OUT' if ord(c)&(1<<i) else 'NAUGHT'))
 return '\n'.join(seq)+'\nPLEASE DO NOT THANK\nDO GIVE UP\n'
def binary(s):return 'main='+''.join(format(ord(c),'08b') for c in s)+'.'
def register(reg):
 reg('intercal','bits',['intercal'],[(inter('AB'),'AB'),('DO READ OUT #42\nDO GIVE UP','XLII\n')],'github.com/qpliu/esolang/tree/master/intercal')
 reg('01_','bits',['01_'],[(binary('Hello'),'Hello'),('f 0x=1x.f 1x=0x.main=f 11000001.','A')],'github.com/qpliu/esolang/tree/master/01_')
 reg('lazyk','lazyk',[],[(lazy('Hi'),'Hi'),('i','')],'esolangs.org/wiki/Lazy_K')
 reg('stacked','qjs',['--std','--script','/tools/stacked.js'],[('6 7 * out','42\n'),("'hi' dup + put",'hihi')],'github.com/ConorOBrien-Foxx/stacked')
labels={'01_':['01_','qpliu Go interpreter'],'intercal':['INTERCAL','COMPILAC with PUKE binary I/O'],'lazyk':['Lazy K','irori lazyk'],'stacked':['Stacked','Stacked.js']}
wrap={'stacked':lambda s:"'"+s.replace("'","''")+"' put"}
