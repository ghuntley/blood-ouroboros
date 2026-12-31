import nova33a, json
def gecho(s):
 assert s.endswith('\n') and s[:-1].isascii() and s[:-1].isprintable()
 return ' '.join("'"+x if x else '' for x in s[:-1].split(' ')).replace(' ',' <> ').strip()+' print\n'
def gamelang(s):
 assert '<' not in s and '>' not in s
 out=nova33a.Tape('F4<'+s+'>ALTF4<>\n')
 if hasattr(s,'source'):out.source=s.source
 return out
def suscript(s):
 assert not set(s)&set('"\n\r')
 out=nova33a.Tape('eject "'+s+'"')
 if isinstance(s,nova33a.Tape):out.source=s
 return out
def cloop(s):
 if not hasattr(s,'source'):return nova33a.cloop(str(s))
 left,right=gamelang(suscript('MARK')).split('MARK')
 assert s==left+s.source+right
 src=nova33a.cloop(s.source)
 return src.replace('foreach(int i:', 'io.put.str('+json.dumps(left)+');foreach(int i:',1).replace('return 0;}', 'io.put.str('+json.dumps(right)+');return 0;}')
wrap={'gecho':gecho,'gamelang':gamelang,'suscript':suscript}
labels={'gecho':['Gecho','Separate character and data stacks / QuickJS'],'gamelang':['Gamelang','WASD cells and command sequences / QuickJS'],'suscript':['Suscript','Bit tape and labels / QuickJS']}
tests={
'gecho':[('7 dup * 3 - .','46\n'),('4 !2 7 &2 + .','11\n'),("'Hi <> 'all print",'Hi all\n')],
'gamelang':[('S<WWW>W<D>S<W>F4<F2<>>W<A>F4<F2<>>','13'),('F6<F5<S<W>F4<F2<>>>S<WWW>>D<SS>F4<F3<>>','4-2')],
'suscript':[('imposter sus\nwhen the impostor is sus 😳\neject "a"\namong drip\namogus goes to the next sus town\nwhen the imposter is sus 😳:\neject "b"\namong drip','a'),('say good\neject "bad"\nbecome the good\neject "ok"','ok')]}
bad={'gecho':'swap','gamelang':'S<W','suscript':'say missing'}
def register(reg):
 for n,(name,_) in labels.items():reg(n,'qjs',['--std','--script','/tools/comet22a-'+n+'.js'],tests[n],'esolangs.org/wiki/'+name)
