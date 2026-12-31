import json,html
def lang541(s):return json.dumps(s)+' .\n'
def selfie41(s):
 assert not set(s)&set('.=?~+-*/')
 return '.'+s+'.'
def dt41(s):
 q=json.dumps(s)
 for c in '&.=?~+-*/':q=q.replace(c,'\\u%04x'%ord(c))
 return q+' p'
def lines(s):
 assert s.endswith('\n')
 return s[:-1].split('\n')
def never41(s):
 return ''.join("i just wanna tell you '"+x.replace("'", """' + "'" + '""")+"'\n" for x in lines(s))
def epl41(s):
 assert '”' not in s
 return ''.join('调试输出(“'+x+'”)\n' for x in lines(s))
def calcpad41(s):
 return ''.join("'"+html.escape(x,quote=False).replace("'","''")+"'\n" for x in lines(s))
wrap={f.__name__:f for f in (lang541,selfie41,dt41,never41,epl41,calcpad41)}
meta={
 'lang541':('Lang5','Vector stack interpreter and word definitions','rosettacode.org/wiki/Category:Lang5?oldid=222902'),
 'dt41':('Dt','Concatenative sequence and integer stack evaluator','rosettacode.org/wiki/Category:Dt?oldid=347556'),
 'selfie41':('Selfie','Variable, arithmetic and recursive code evaluator','esolangs.org/w/index.php?title=Selfie&oldid=109706'),
 'never41':('NeverGonna','Phrase declarations and expression evaluator','esolangs.org/w/index.php?title=NeverGonna&oldid=143263'),
 'epl41':('EPL','Easy Programming Language scalar debug console','en.wikipedia.org/w/index.php?title=Easy_Programming_Language&oldid=1332570438'),
 'calcpad41':('Calcpad','Math worksheet and plain report interpreter','calcpad.eu/help/30/textcomments')}
labels={k:[n,desc+' / CPython WASI'] for k,(n,desc,_) in meta.items()}
controls={
 'lang541':[(": fact iota 1 + '* reduce ; 5 fact .","120"),(': flip "" split reverse "" join ; "word" flip .','drow'),('7 dup + .','14')],
 'dt41':[('"123" to-int 1 + to-string rev pl','421\n'),('7 dup + p','14'),('[ "a" "b" "c" ] len pl','3\n'),('23 5 % pl','3\n')],
 'selfie41':[(",x'4,,x'=x=+1,.=x=.",'5'),(",key'yes,(key'no'.good.)(key'yes'.bad.)",'good'),(",code'.ok.,!=code=!",'ok')],
 'never41':[("we're no strangers to v\ngotta make v 6 * 7\ni just wanna tell you v",'42\n'),("i just wanna tell you (5 + 4) ^ 2",'81\n'),("""i just wanna tell you 'ab' + "c" """,'abc\n')],
 'epl41':[('调试输出("Hello, world!")','Hello, world!\n'),('调试输出(4+2*7)','18\n'),('结果 = 8\n调试输出(结果-3)','5\n')],
 'calcpad41':[("a = 5\nb = a + 6\nb^2",'121\n'),("7 %% 5",'2\n'),("'it''s &lt;five&gt;'","it's <five>\n"),('4<=3','0\n')]}
bad={'lang541':': test 2 .','dt41':'+','selfie41':'.unfinished','never41':'gotta make x 3','epl41':'调试输出(1+)','calcpad41':'a + 2'}
def register(reg):
 for k,(_,_,ref) in meta.items():reg(k,'python',['-B','/tools/arc49741a/guest.py',k],controls[k],ref)
