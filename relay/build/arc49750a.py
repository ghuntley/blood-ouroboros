import json,teamjsaf
def tagged(s,t):
 x=teamjsaf.Program(t)
 if hasattr(s,'target'):x.target=s.target
 return x
import re
from urllib.parse import quote
def infty(s):
 assert '」' not in s
 return tagged(s,'10c'.join('→「'+line+'」' for line in s.split('\n'))+'!\n')
def lang(s):
 return 'An empty string? What?\nOh wow, a language that prints '+json.dumps(s,ensure_ascii=False)+'. How interesting.\nRun the thing with the program below it.\n'
say="Here's what I have to tell you.\n"
def owo(s):return tagged(s,lang(s)+say)
def csc(s):
 assert s.endswith('\n')
 return tagged(s,''.join('One at '+line+'\nPEEK\n' for line in s[:-1].split('\n')))
def zizi(s):
 assert s.endswith('\n') and not re.search(r'\{number\}',s)
 return tagged(s,''.join('"'+line+'\n' for line in s[:-1].split('\n'))+'.\n')
def panel(a,b):
 return 'Teto:\nReady for Performance!\n'+a+'\nShut Down…\nMiku:\nReady for Performance!\n'+b+'\nShut Down…\n'
def mesmer(s):
 assert s.endswith('\n') and '”' not in s
 return tagged(s,"Teto:\nReady for Performance!\n"+"".join("Send Message “"+line+"”\n" for line in s[:-1].split("\n"))+"Resist Teto\nShut Down…\nMiku:\nNothing.\n")
def zzh(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in '，』')
 return tagged(s,"".join("输出『"+line+"』，" for line in s[:-1].split("\n"))[:-1]+"。\n")
wrap=dict(infty50=infty,owo50=owo,csc50=csc,zizi50=zizi,mesmer50=mesmer,zzh50=zzh)
labels={k:[name,ex+' / CPython WASI'] for k,name,ex in [
 ('infty50','∞','Horizontal tape, stack, skips and literals'),
 ('owo50','Oh Wow anOther generic esoteric programming langUage Wow yoU are so creative','First-class constant languages, variables and arithmetic'),
 ('csc50','Cscalls','Stack pointer, hand and jumps'),
 ('zizi50','ZiziQue','Inferred numeric, label and message semantics'),
 ('mesmer50','Mesmerizer','Short paired panels with named arithmetic'),
 ('zzh50','！真正可用的中文','Initialization, binary calculations and output')]}
cast='Cast the top of the stack into a 64-bit signed integer.\n'
def calc(x,op,y):return lang(x)+cast+lang(y)+cast+op+' the top two values on the stack.\n'+say
def duet(expr):return panel('Wait\nWait\nSend Message x','Set the Stage “x” to 6!\nAdjust the Stage “x” to x '+expr+'!')
cases={
'infty50':[('iiPriiiP*O!','6'),('A1+c!','B'),('1~+0O!','20')],
'owo50':[(calc('6','Multiply','7'),'42'),(calc('8','Subtract','3'),'5'),(lang('abc')+lang('def')+'Add the top two values on the stack.\n'+say,'abcdef')],
'csc50':[('One at left\nWhat skin is that?\nOne at right\nYO INSPECT\nPEEK','left\nright\n'),('One at a\nOne at b\nGRAB AWP\nPEEK','a\n'),('One at yes\nWhy is no one A\nOne at no\nHELP A\nPEEK','yes\n')],
'zizi50':[('+number\n+number\n=number,{{number}*{number}}\n"{number}\n.','4\n'),('^out\n+number\n[out]\n"{number}\n.','0\n'),('+number\n"count {number}\n.','count 1\n')],
'mesmer50':[(duet('Praise 7'),'42\n'),(duet('Cheer 5'),'11\n'),(duet('Excite 2'),'36\n')],
'zzh50':[('输出6和7的积。','42\n'),('将甲初始化为3，输出甲和5的和。','8\n'),('將乙初始化為7，輸出乙和3的餘。','1\n')]}
bad={k:'?' for k in wrap}
bad["infty50"]="["
bad['mesmer50']=panel('invalid','Wait.')
def register(reg):
 for k,rev in zip(wrap,[195982,198016,100906,92199,205754,190507]):
  url='esolangs.org/w/index.php?title='+quote(labels[k][0].replace(' ','_'))+'&oldid='+str(rev)
  reg(k,'python',['-B','/tools/arc49750a/'+k+'.py'],cases[k]+[(wrap[k]('test\n'),'test\n')],url)
