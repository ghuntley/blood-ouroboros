import json,re
def line(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return s[:-1]
def axe(s):
 fields=['34▶Char' if t=='"' else 'i' if t=='\n' else '"'+t+'"' for t in re.split(r'(["\n])',s) if t]
 return 'Disp '+','.join(fields)+'\n'
def troll(s):return line(s)+'¨ç]a\n↓ùp👌a\n'
def carto(s):return '@caption: '+json.dumps(s)+'; #places { text-name: @caption; text-face-name: "DejaVu Sans Book"; }\n'
def smil(s):
 s=s.replace(']]>',']]]]><![CDATA[>')
 return '<smil xmlns="http://www.w3.org/ns/SMIL"><body><seq><smilText dur="1s" xml:space="preserve"><![CDATA['+s+']]></smilText></seq></body></smil>\n'
def dyarn(s):return 'o:"'+line(s)+'\n'
def emp(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1])+')\n'
wrap={'trolli59':troll,'axei59':axe,'cartoi59':carto,'smili59':smil,'dyarni59':dyarn,'empi59':emp}
labels={k:[n,'Local '+about+' / CPython WASI'] for k,n,about in zip(wrap,['Troll Online','Axe','CartoCSS','SMIL','DeviousYarn','empirical'],['offline scalar instructions and console','calculator expressions and display','filtered layer and variable label rendering','timed text scheduling','conditionals and range iteration','scalar functions and bindings'])}
refs=['github.com/LegionMammal978/Troll-Online/tree/adafe8f73efe20beb057ef9d34180e6337138b96','rosettacode.org/w/index.php?title=Character_codes&oldid=421287#Axe','cartocss.readthedocs.io/en/latest/mapnik_api.html#text-name','www.w3.org/TR/2008/REC-SMIL3-20081201/smil-text.html','rosettacode.org/w/index.php?title=FizzBuzz&oldid=423503#DeviousYarn','www.empirical-soft.com/tutorial.html']
def timeline(body):return '<smil xmlns="http://www.w3.org/ns/SMIL"><body>'+body+'</body></smil>\n'
tests={
 'trolli59':[('6¨ç]k\nk__DPR36\n↓ùp👌k\n','42\n'),('foo¨ç]a\nbar¨ç]b\n-/aaa#b#c\n↓ùp👌c\n','foobar\n'),('a¨ç]a\na¨ç]b\na¿!ª#b ↓ùp👌a◄►↓ùp👌b\n','a\na\n')],
 'axei59':[('For(I,1,3)\nDisp I*2▶Dec\nEnd\n','246'),('"HELLO"→Str1\nDisp length(Str1)▶Dec,i\n','5\n'),('Disp "A",66▶Char,67▶Char,i\n','ABC\n')],
 'cartoi59':[('@z: 5; #river[zoom>=@z*2]{text-name: "River"; text-face-name: "Arial";}\n','River'),('#a{text-name:"A";text-size:0;} #b{text-name:"B";}\n','B'),('@place: "X"; #p{text-name: @place;} #p[zoom>8]{text-name:"Y";}\n','Y')],
 'smili59':[(timeline('<seq repeatCount="2"><smilText dur="2s">a</smilText><smilText dur="1s">B</smilText></seq>'),'aBaB'),(timeline('<par><smilText begin="1s">last</smilText><smilText begin="10ms">first</smilText></par>'),'firstlast'),(timeline('<smilText xml:space="preserve" dur="2s"><span>A</span><br/>B &amp; C</smilText>'),'A\nB & C')],
 'dyarni59':[('each { x range(1 4)\n    p:x\n    o\n}\n','1\n2\n3\n4\n'),("each { x range(2 7)\n ? { divisible(x 3)\n p:'Y' }\n}\n","YY"),("each { x range(1 5)\n ? { !:divisible(x 2)\n p:x }\n}\no\n","135\n")],
 'empi59':[('func mult(x, y) = x * y\nprint(mult(6,7))\n','42\n'),('let n = len([2,4,6])\nprint("N=" + String(n))\n','N=3\n'),('var x = 2\nx = x + 9\nprint(x)\n','11\n')]}
bad=['↓ùp👌a\n','For(I,1,3)\nDisp I▶Dec\n','#a { text-name: @bad; }','<smil><body></smil>','each { x range(2 4)\np:x\n','let x = 3\nx = 2\n']
def register(reg):
 for k,ref in zip(wrap,refs):reg(k,'python',['-B','/tools/ivy50659a/run.py',k],tests[k],ref)
