import json
def arabic(s):
 assert s.endswith('\n')
 return ''.join('طبع "'+line.replace('"','""')+'"\n' for line in s[:-1].split('\n'))
def walking(s):
 assert s.endswith('\n')
 return ''.join(' '*(2*i)+'Print["'+v.replace('"','""')+'"\n'+' '*(2*i+1)+']\n' for i,v in enumerate(s[:-1].split('\n')))
def wt(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'value '+s[:-1]+'\nprint\nvalue 0\njump\n'
def jw(s):
 assert ';-' not in s and '\n' not in s
 return '>mäin(){CÖRÉ<yellow>;-mEmbAr/text/str/'+s+';-prSCR(text);-}\n'
def lpp(s):
 assert s.endswith('\n')
 return '(main (prn '+json.dumps(s[:-1],ensure_ascii=False)+'))\n'
def ocl(s):
 return "'"+s.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')+"'\n"
wrap={'arabic53':arabic,'iwalkaway':walking,'whiletrue53':wt,'jwhy':jw,'lplusplus53':lpp,'ocl53':ocl}
def ese(t,i):return f'esolangs.org/w/index.php?title={t}&oldid={i}'
def yellow(x):return '>mäin(){CÖRÉ<yellow>;-'+x+';-}'
spec={
'arabic53':('العربية','Arabic declarations, arithmetic and counted repetition',ese('%D8%A7%D9%84%D8%B9%D8%B1%D8%A8%D9%8A%D8%A9',127424),[
 ('تعريف ا ك 6\nاضبط ب على ا*7\nطبع ب','42\n'),('كرر 2 مرات\nطبع "نعم"','نعم\nنعم\n'),('اضبط س على 8\nطبع س+9','17\n')],'طبع مجهول'),
'iwalkaway':('I walk away!','staircase indentation, arithmetic and printing',ese('I_walk_away!',96880),[
 ('Define[n,6\n ]\n  Arith[*, {n,7}, p\n   ]\n    Printv[p\n     ]','42\n'),('Printn["OK"\n ]','OK'),('Arith[%, {11,4}, x\n ]\n  Printvn[x\n   ]','3')],'Print["bad"\n]'),
'whiletrue53':('While(true)','line-relative variables, jumps and global register',ese('While(true)',108077),[
 ('value 21\nvalue 2\nmath A*B\nprint\nvalue 0\njump','42\n'),('value 5\nglobalw\nglobalr\nmath A+1\nprint\nvalue 0\njump','6\n'),('value 6\nvalue 10\nmath A-B\nprint\nvalue 0\njump','4\n')],'invalid'),
'jwhy':('J-why','Yellow rules, typed globals and integer mutation',ese('J-why',72906),[
 (yellow('mEmbAr/n/int/14;-c&n(*3);-prSCR(n)'),'42'),(yellow('mEmbAr/n/int/7;-prSCR(n)'),'10'),(yellow('mEmbAr/x/str/Hi;-prSCR(x)'),'Hi')],'>mäin(){prSCR(x);-}'),
'lplusplus53':('L++','prefix integer and string expressions plus main block','rosettacode.org/wiki/A%2BB#L++',[
 ('(main (prn (+ 3 4)))','7\n'),('(main (prn (% 23 10)))','3\n'),('(main (prn (* 6 7)) (prn "ok"))','42\nok\n')],'(main (prn bad))'),
'ocl53':('OCL','Object Constraint Language string operation chains','help.eclipse.org/latest/topic/org.eclipse.ocl.doc/help/String.html',[
 ("'abc'.size()",'3'),("'abcd'.substring(2,3).toUpperCase()",'BC'),("'Moon'.concat('light').toLowerCase()",'moonlight')],"'xy'.substring(0,1)")}
labels={k:[v[0],v[1]+' subset / CPython WASI'] for k,v in spec.items()}
def register(reg):
 for k,(_,_,ref,tests,_) in spec.items():reg(k,'python',['-B','/tools/arc49753a/'+k+'.py'],tests,ref)
