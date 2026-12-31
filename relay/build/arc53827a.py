import json
import spr52027a as prev
D=prev.D
def line(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return s[:-1]
def fred(s):
 x=line(s);assert not any(c in x for c in ' \t')
 return prev.code(s,"main: '"+x+" debug.log\n")
def ratt(s):return prev.code(s,'Eat cheese '+line(s)+'\n')
def shrub(s):return prev.code(s,'p]'+json.dumps(s)+')\n')
def argon(s):return prev.code(s,'import "io"\nio.print('+json.dumps(line(s))+')\n')
def xd(s):
 v=s.target
 for _ in wrap:v=v.target
 before,after=s.target.split(line(v))
 fake=prev.code(v,'')
 return prev.xd(fake).replace('out := "p"','out := "p" + '+prev.xliteral(before),1).replace('out += Chr(35) + Chr(10)','out += Chr(35) + '+prev.xliteral(after))
def table(d,k):return prev.vsbytes(d)
wrap=dict(argon27=argon,shrub27=shrub,ratt27=ratt,fred27=fred)
labels={k:[n,d+' / CPython WASI'] for k,n,d in [
 ('argon27','Argon','Bindings, arithmetic, pipes and io.print'),
 ('shrub27','1͏͢','Decision shrubs, jumps and nested prefix expressions'),
 ('ratt27','Ratt','Rat commands, string reversal and bottle countdown'),
 ('fred27','There Once was an Esolang Named Fred','Pair stack, quoted words, call and debug operations')]}
refs={'argon27':'github.com/ArgonLang/Argon/tree/da19a4465afb0e93dfdb3e60cc68dcbf0ffb413d','shrub27':'esolangs.org/w/index.php?oldid=96869','ratt27':'esolangs.org/w/index.php?oldid=153386','fred27':'github.com/Baidicoot/fred-lang/tree/c74130418884372d412dfd19d1cf12ce06754cb7'}
def ar(s):return 'import "io"\n'+s+'\n'
tests={
'argon27':[(ar('var x = 5\nx = x*2+3\nio.print(x)'),'13\n'),(ar('let v = 3\n"%d things" % v |> io.print'),'3 things\n'),(ar('io.print("a"+"b")'),'ab\n')],
'shrub27':[('x≦⊠]6,7)\np]⊞]x,1))','43'),('x≦3\n𝌡 A_>]x,0)→\np]x)\nx≦⊟]x,1)\n⏧←A\n⊭→\np]0)','3210'),('p]⊞]"day","light"))','daylight')],
'ratt27':[('MarioSmb2Mouser apple','elppa\n'),('Eat cheese x\nMarioSmb2Mouser ab','x\nba\n'),('Eat cheese 12 34','12 34\n')],
'fred27':[("main: 'a 'b pair uncons debug.dump",'b a \n'),("word: dup debug.dump\nmain: 'Hi 'word call",'Hi Hi \n'),("main: 'A 'B 'C pair pair reorder uncons debug.log",'B\n')]}
bad=dict(argon27=ar('let x = 0\nx = 1'),shrub27='p]⌹]2,0))',ratt27='CrispyRat',fred27="main: 'q uncons")
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/arc53827a/main.py',k],tests[k],refs[k])
def swig(s):
 pre='import "io"\nio.print('
 assert s.startswith(pre) and s.endswith(')\n')
 return prev.code(s,'%define Bind(M,F,X)\nimport #M\nM.F ## int(X)\n%enddef\nBind(io,pr,'+s[len(pre):])
wrap={'swig27':swig,**wrap}
labels['swig27']=['SWIG','Multiline %define preprocessing, concatenation and stringification / CPython WASI']
refs['swig27']='github.com/swig/swig/blob/v4.3.0/Doc/Manual/Preprocessor.html'
def macro(params,body,args):return '%define Run('+params+')\n'+body+'\n%enddef\nRun('+args+')\n'
tests['swig27']=[(macro('a,b','b ## a','tone,s'),'stone\n'),(macro('x','#x\nx','dog'),'\"dog\"\ndog\n'),(macro('x',chr(96)+'x'+chr(96),'"quoted"'),'"quoted"\n'),('%define Pair(a,b)\nb,a\n%enddef\n'+macro('x,y','Pair(y,x)','red,blue'),'red,blue\n')]
bad['swig27']=macro('x,y','x ## y','a')
def eclipse(s):
 prefix,tail=s.split('\n',1)
 return prev.code(s,'concat '+json.dumps(prefix)+' "\\n" '+json.dumps(tail)+'\n')
wrap={'rcptt27':eclipse,**wrap}
labels['rcptt27']=['Eclipse Command Language','RCPTT pipelines, nested commands, arithmetic, concat and format / CPython WASI']
refs['rcptt27']='github.com/eclipse-rcptt/org.eclipse.rcptt/tree/cf84ee7ec042796d6240a53071ba76e5673bc318/ecl'
tests['rcptt27']=[('concat "ab" [concat "c" "d"]','abcd'),('format "%s=%d" count [emit a b c | length]','count=3'),('format "%d" [mult [plus 1 2] 4]','12'),('concat "a"+"b" "c"','abc')]
bad['rcptt27']='concat [broken 4]'
