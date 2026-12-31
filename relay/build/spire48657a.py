"""Six independent source evaluators hosted by CPython WASI."""
import json

def paste(x):
    assert '\n' not in x and '\r' not in x
    return 'Copy\n'+x+'\nPasta!\n'

def qlty(x):
    assert '』' not in x and '『' not in x
    return '输出 『'+x+'』'

def strato(x):
    assert x.endswith('\n') and '\r' not in x
    return 'program57\n<<< shell\n{\n'+''.join("Shell.write('"+l.replace("'","''")+"');\n" for l in x[:-1].split('\n'))+'}\n'

wrap={'copypasta57':paste,'sidex':lambda x:json.dumps(x)+' -> std.out','qltye':qlty,
      'strato':strato,'cqplus':lambda x:'print '+json.dumps(x)+'\n','rchdc':lambda x:'pewjfg '+json.dumps(x)}
info={
'copypasta57':('CopyPasta Language',135847,'Ctrl+V clipboard transforms and branching',[
 ('Copy\nabc\nDuplicate\n2\nPasta!','abcabcabc'),
 ('Copy\nBCD\nCreepy\n1 2 -1\nPasta!','ABD'),
 ('Copy\nappend\nCoolStoryBro\n2 3\nPasta!','aend'),
 ('Copy\nhe\nCopy\nllo\nPasta!','hello')],'Copy\nx\nDuplicate\n-4\nPasta!'),
'sidex':('Sidex',68239,'Single-writer latch graph, arithmetic and concatenation',[
 ('* 6 7 -> a\na -> std.out','42'),
 ('a -> "!" -> b -> value.concat\nb -> std.out\n"Yo" -> a','Yo!'),
 ('+ 2 * 3 4 -> std.out','14')],'missing -> std.out'),
'qltye':('QLTYE',180663,'QLTYLang definition, conditional and counted loop subset',[
 ('定义 n 为 3\n重复执行 n 次：\n 输出 『K』\n没了','KKK'),
 ('定义 x 为 7\n如果 x 等于 6 执行：\n 输出 3\n否则 执行：\n 输出 x\n没了','7'),
 ('输出 『字』','字')],'输出 x'),
'strato':('Strato',40723,'Shell statements, variables and additive expressions',[
 ("sample\n<<< shell\n{\nx:number;\nx:=1+2;\nShell.write(x:string);\n}",'3\n'),
 ("sample\n<<< shell\n{\nShell.write('hi'+'!');\n}",'hi!\n'),
 (strato("don't\n"),"don't\n")],"sample\n<<< shell\n{\nShell.write(z);\n}"),
'cqplus':('Cq+',170481,'Class fields, jumps, tests and printing',[
 ('class Kit\nKit.x = 6\nend\nif Kit.x = 6 to print "ok" else print "no"','ok'),
 ('jump to 3\nprint "x"\nprint "y"','y'),
 ('class K\nK.x = 7\nend\nif K.x = 6 to print "yes" else print "no"','no')],'jump to 0'),
'rchdc':('Rchdcgmfxrnhejwk',132856,'Tape loop and string output subset',[
 ('plus plus [ rihgt plus left minus ] rihgt [ pewjfg "Y" minus ]','YY'),
 ('[ pewjfg "no" ] pewjfg "ok"','ok'),('plus [ minus ] pewjfg "A"','A')],'plus [ minus')
}
labels={k:[v[0],v[2]+' / CPython WASI'] for k,v in info.items()}
def register(reg):
    for k,(name,rev,desc,tests,negative) in info.items():
        reg(k,'python',['-B','/tools/spire48657a.py',k],tests,'esolangs.org/w/index.php?title='+name.replace(' ','_').replace('+','%2B')+'&oldid='+str(rev))
