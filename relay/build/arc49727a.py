from json import dumps
def merd(s):
 assert s.endswith('\n') and '{' not in s
 return dumps(s[:-1])+'.println\n'
def skib(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1])+')\n'
def difficult(s):
 assert '*(' not in s
 return 'thing.console.print('+dumps(s)+')?\n'
wrap={'adders27':lambda s:'$('+dumps(s)+')\n','difficult27':difficult,'ids27':lambda s:'⿰['+dumps(s)+']["%s"]\n','skib27':skib,'merd27':merd,'moonli27':lambda s:'format(t, '+dumps(s.replace('~','~~').replace('\n','~%'))+')\n','grid27':lambda s:'Sp'+dumps(s)+'\n'}
labels={k:[v,d+' / CPython WASI'] for k,v,d in [
('adders27','Adders','Accumulator, macros and loops'),('difficult27','Difficult','Arithmetic assignments and console interpolation'),('ids27','这☪他✺妈✾都✣啥☾完♗意♮啊','IDS prefix arithmetic, variables and format'),('skib27','SkibLang','Local variables, named tables and arithmetic'),('merd27','merd','Inclusive ranges, arithmetic map and join'),('moonli27','Moonli','Format directives and arithmetic arguments'),('grid27','2D imensional','Directional grid, assignment and print')]}
refs={'merd27':'www.ntecs.de/examples/lang/html/merd.en.html','moonli27':'rosettacode.org/wiki/Hello_world/Text?oldid=423581#Moonli','skib27':'github.com/AlexanderMeade/Skib-Lang/tree/abc4d4014f7f7549cb514b43ba1cd748de4ab496'}
for k,pin in [('adders27',164566),('difficult27',59659),('ids27',174777),('grid27',84846)]:
 refs[k]='esolangs.org/w/index.php?oldid='+str(pin)
tests={
 'adders27':[(r'+++-$("\x")','2'),('b = ++\n[b][b]'+r'$("\x")','4'),('+++\n@:\n '+r'$("\x")-','321')],
 'difficult27':[('a=7*6?thing.console.print("*(a)")?','42'),('thing.console.print("*(zero)")?','0'),('a="cat"?b=2?thing.console.print("*(a) *(b)")?','cat 2')],
 'ids27':[('⿵[a][⿸[2][3]]\n⿰[a]["%d"]','5'),('⿰[⿹[7][⿺[9][3]]]["%d"]','42'),('⿷[a][Integer]\n⿵[b][7]\n⿶[a][b]\n⿰[a]["%d"]\n⿰[b]["%d"]','70')],
 'skib27':[('rizz b = [name = "lee", age = 19]\nprint(b.name)','lee\n'),('a = 7\nprint(a * 6)','42\n'),('rizz x = 19\nprint(x % 5)','4\n')],
 'merd27':[('1..4.map(n -> "{n ** 2}").join(" ").println','1 4 9 16\n'),('3..5.map(x -> "{x + 1}").join(",").println','4,5,6\n'),('"blue".println\n"red".println','blue\nred\n')],
 'moonli27':[('format(t, "~d~%", 7 * 6)','42\n'),('format(t, "~~ ~~")','~ ~'),('format(t, "~d+~d", 3, 5 - 1)','3+4')],
 'grid27':[('Ss3+1toxpx','4'),('Sp"abc"v\n       >p4','abc4'),('Ss6+6toxsx+1toypy','13')]}
bad={'adders27':'[q]','difficult27':'a=4','ids27':'⿰[x]["%s"]','skib27':'print(y)','merd27':'"x".no','moonli27':'format(t, "~d")','grid27':'Spq'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/arc49727a/main.py',k],tests[k],refs[k])
