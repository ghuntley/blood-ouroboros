def q(s):return '"'+s.translate({i:'\\%03d'%i for i in [*range(32),34,39,92]})+'"'
def run(body):return 'RunCML.doit (fn () => let '+body+' end, NONE);'
def ch(k):return 'val '+k+' = CML.channel () '
def send(k,x):return 'val _ = CML.spawn (fn () => CML.send ('+k+', '+x+')) '
def encode(p):
 t=p.raw.raw
 return run(ch('c')+send('c',q(t[:-1]))+'in TextIO.print ('+q('`@<\n  +.\n  +'+t[-1]+'\n  +=')+' ^ String.translate (fn x => '+q('\n  +_\n  +!\n  +')+' ^ str x ^ '+q('\n  +=')+') (String.implode (List.rev (String.explode (CML.recv c)))) ^ '+q('\n  @V\n~ ^')+')')
controls=[(run(ch('a')+send('a','6 * 7')+'in TextIO.print (Int.toString (CML.recv a))'),'42'),(run(ch('x')+ch('y')+send('y','"tail"')+send('x','"head"')+'in TextIO.print (CML.recv x ^ CML.recv y)'),'headtail'),(run(ch('s')+send('s','"abc"')+'in TextIO.print (String.implode (List.rev (String.explode (CML.recv s))))'),'cba')]
bad=run(ch('d')+'in TextIO.print (CML.recv d)')
# registered
wrap={'cml23':encode}
labels={'cml23':['CML','CML synchronous channels, send-only spawned threads, rendezvous, ML arithmetic, string functions and output subset / CPython WASI']}
def register(reg):reg('cml23',"python",["-B","/tools/sun56023b.py"],controls,'www.cs.cornell.edu/courses/cs312/2006sp/lectures/lec19-20.html')
