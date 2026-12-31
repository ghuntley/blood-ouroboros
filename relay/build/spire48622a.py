"""More lines in CLooP's already generated Calcutape stream."""
import json,nova33a,comet22a
from pathlib import Path
sts="La-la-la-lava, ch-ch-ch-chicken"
ste="Ooh, super spicy, it's a lava attack"
ring="Now you're ringin' the bell for "
stop="Now you're stoppin' ringin' the bell"
era='Kvetha fricaya!'
end='Se onr sverdar sitja hvass!'
beat="Ok, Saphira, for every 0 Urgals we beat, I'll give you "
reward=' flagons of beer when we get back to the Varden.'
def transform(s,output):
 if not hasattr(s,'source'):return output
 x=nova33a.Tape(output)
 x.source=s.source
 return x
def lavachicken(s):
 assert s.endswith('\n') and s.count('\n')==1
 return transform(s,sts+'\nOoh, mamacita, chicken jockey\n'+s+"Ooh, mamacita, end of chicken jockey\n"+ste+'\n')
def eragonlang(s):
 assert s.endswith('\n')
 return transform(s,era+'\n'+''.join('Thorta '+line+'\n' for line in s[:-1].split('\n'))+end+'\n')
def tplhbptbotew(s):
 return transform(s,'_A proof_\nThe element of the name x and value '+json.dumps(s)+' has been proven to be in set P.\nThe last element of set P has been fully computed.\n')
def mailbox(s):
 assert s.endswith('\n')
 return transform(s,'box 0\n(once)\n'+''.join('send '+json.dumps(line)+' to 0\n' for line in s[:-1].split('\n'))+'(from 0)\noutput\n')
def omnibus(s):
 return transform(s,'x value in '+json.dumps(s)+'\nwrite value\n')
def shockwaveflash(s):return transform(s,json.dumps(s)+'\n')
wrap={f.__name__:f for f in (shockwaveflash,omnibus,mailbox,tplhbptbotew,eragonlang,lavachicken)}
def cloop(s):
 if not hasattr(s,'source'):return comet22a.cloop(s)
 frame=comet22a.gamelang(comet22a.suscript('BODY'))
 for f in reversed(list(wrap.values())):frame=f(frame)
 prefix,suffix=frame.split('BODY')
 assert s==prefix+s.source+suffix
 # Emit only the static delimiters here. The existing loop handles dynamic bytes.
 def emit(t):return 'io.put.str({'+','.join(str(x) for x in t.encode())+'});'
 src=nova33a.cloop(s.source)
 return src.replace('foreach(int i:', emit(prefix)+'foreach(int i:',1).replace('return 0;}',emit(suffix)+'return 0;}')
labels={
 'shockwaveflash':['Shockwave flash','Scalar expressions, factorial, assignments and alternatives / CPython WASI'],
 'omnibus':['Omnibus','Store-before-use and jumps, integer and bit primitives / CPython WASI'],
 'mailbox':['MailBox','Rules, messages, filters and forwarding / CPython WASI'],
 'tplhbptbotew':['TPLHBPTBOTEW','Ordered named set operations and element retrieval / CPython WASI'],
 'eragonlang':['EragonLang','Draft counted loops and Thorta / CPython WASI'],
 'lavachicken':["Steve's Lava Chicken Language",'Text regions, variables and nested repetition / CPython WASI']}
t='The element of the name '
a=t+'x and value 17 has been proven to be in set P.\n'
b=t+'y and value 21 has been proven to be in set P.\n'
tail='The last element of set P has been fully computed.'
tests={
 'shockwaveflash':[('v#5\nv!','120'),('¿(2+3==5) ~ 9%7 ~~ 1','2'),('x#3\nx*14','42')],
 'omnibus':[('x n in 3\nlshift n 4\nmin n 6\nwrite n','42'),('jump skip\nwrite v\nlabel skip\nx v in "after"\nwrite v','after'),('x a in 23\nand a 15\nwrite a','7')],
 'mailbox':[('box 1\n(once)\nsend "a" to 2\nbox 2\n(from 1)\nforward to 3 with "b"\nbox 3\n(forwarded)\noutput','ab\n'),('box 0\n(once)\nsend "cc" to 0\nsend "de" to 0\n(contains "d")\noutput count','2\n'),('box 0\n(once)\nsend "abbc" to 0\n(from 0)\noutput without "b"','ac\n')],
 'tplhbptbotew':[('_A_\n'+a+b+"Set P's elements have been mirrored after more calculations.\n"+tail,'17'),('_B_\n'+a+b+'The proof for the element of the name x and value 17 being in set P has been proven weak.\nThe 1st element of set P has been fully computed.','21'),('_C_\n'+t+'H has been proven to be in set P.\n'+tail,'H')],
 'eragonlang':[(era+'\n'+beat+'3'+reward+'\n Thorta cat\n'+end,'cat\n'*3),(era+'\n'+beat+'0'+reward+'\n Thorta A\nThorta B\n'+end,'B\n'),(era+'\n'+beat+'2'+reward+'\n '+beat+'2'+reward+'\n  Thorta go\n'+end,'go\n'*4)],
 'lavachicken':[(sts+'\n'+ring+'2 times\nYeah\n'+stop+'\n'+ste,'Yeah!\n'*2),(sts+"\nNow you're puttin' the value q in variable n\nOoh, super spicy n\n"+ste,'q\n'),(sts+'\nOoh, mamacita "hi"\n'+ste,'hi\n')]}
bad={'shockwaveflash':'y+3','omnibus':'write missing','mailbox':'box 1\n(once)\nsend "bad" to 7','tplhbptbotew':'_T_\n'+a+a,'eragonlang':era+'\n'+beat+'2'+reward+'\n'+end,'lavachicken':sts+'\n'+ring+'2 times\n'+ste}
def register(reg):
 for k,(name,_) in labels.items():
  reg(k,'python',['-B','/tools/spire48622a/'+k+'.py'],tests[k],'esolangs.org/wiki/'+name.replace(' ','_').replace("'",'%27'))
