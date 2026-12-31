from json import dumps
def robot(s):
 assert '”' not in s
 return ':0 “'+s+'”\n:(\n'
def sushi(s):
 assert '\n' not in s
 return 'Ec'+s
def linden(s):
 assert '\n' not in s
 return 'IN: ^'+s+'\nSTART\n^ ->  ?> END\nEND\nHALT\n'
def tilt(s):
 import re
 s=re.sub('[<~>]',lambda m:{'<':'<~lt~>','~':'<~tilde~>','>':'<~gt~>'}[m[0]],s)
 return '<~set~x~'+s+'~><~get~x~>'
def rec(s):
 left=next(c for c in ['@@LEFT@@','@@BEG@@','%%start%%'] if c not in s)
 right=next(c for c in ['@@RIGHT@@','@@END@@','%%finish%%'] if c not in s)
 return 't = '+dumps(left+s+right)+'\nt : '+dumps(left)+' '+dumps(right)+' = result\nresult'
def itd(s):return 'let x '+dumps(s)+'\nreturn x'
def cs(body):return 'package sample; function main() { '+body+' }'
def csmile(s):return cs('out.printf("%s",'+dumps(s)+');')
def ak(body):return 'use aiken/primitive/string\npub fn main() -> String { '+body+' }'
def aiken(s):return 'pub fn main() -> String { @'+dumps(s)+' }'
wrap={'roboface':robot,'lindenmayer':linden,'sushi51':sushi,'tilton':tilt,'csmile':csmile,'aiken':aiken,'recorder':rec,'interdemento':itd}
wiki='esolangs.org/w/index.php?title='
defs={
 'roboface':('Robotic smiley face','Smiley counter and repetition blocks',wiki+'Robotic_smiley_face&oldid=123334'),
 'lindenmayer':('Lindenmayer','State transitions and rewriting',wiki+'Lindenmayer&oldid=166806'),
 'sushi51':('Sushi (sushi)','Multiple-stack numeric and string operations',wiki+'Sushi_(sushi)&oldid=203459'),
 'tilton':('tilton','Nested macro evaluator','www.crockford.com/tilton.html'),
 'csmile':('c-smile','Statement interpreter with local variables and formatting','c-smile.sourceforge.net/c-smile-ref.htm'),
 'aiken':('Aiken','Functional expressions and String functions','github.com/aiken-lang/stdlib/blob/v2.2.0/lib/aiken/primitive/string.ak'),
 'recorder':('Recorder','Box and tape extraction',wiki+'Recorder&oldid=192913'),
 'interdemento':('Interdemento','Let bindings, conditionals and returns',wiki+'Interdemento&oldid=139734')}
labels={k:[name,desc+' subset / CPython WASI'] for k,(name,desc,ref) in defs.items()}
tests={
 'roboface':[('):\n:]] 3\n:D\n:0 :)\n:[[\n:(','123'),(':) 7\nD:\n:0 :)\n:(','6'),(':) “light”\n:0 :)\n:(','light')],
 'lindenmayer':[(r'IN: 5 + 6 * 2|START|<int> * <int> -> ${\1 * \2} ?> START|<int> + <int> -> ${\1 + \2} ?> START|HALT'.replace('|','\n'),'17'),('IN: aaba\nSTART\naa -> c ?> START\nHALT','cba'),('IN: 0110\nSTART\n0 ->  ?> START\nHALT','11')],
 'sushi51':[('Ib0 7\nIb0 6\nMl0\nPr0','42'),('Ib0 65\nMv0 1\nCh1','A'),('Ib3 "abc"\nUp3\nRs3\nPn3','CBA\n')],
 'tilton':[('<~set~n~8~><~add~<~get~n~>~9~>','17'),('<~mult~2~3~7~>','42'),('<~length~test~>','4')],
 'csmile':[(cs('var x=3; x=x*2; print(x);'),'6'),(cs('print(2+5*8);'),'42'),(cs('var x="name"; out.printf("%s=%d",x,7);'),'name=7')],
 'aiken':[(ak('string.concat(@"ab",@"cd")'),'abcd'),(ak('let x = 7 string.from_int(x * 6)'),'42'),(ak('string.concat(@"v",string.from_int(8-5))'),'v3')],
 'recorder':[('s = "<a(b[c}"\ns : < ( = x\nx','a'),('s = "xx!answer."\ns : ! . = v\nv','answer'),('x = "the box"\ny = x\ny','the box')],
 'interdemento':[('let a "x"\nreturn same a "x"','true'),('let x same "a" "b"\nreturn if x "yes" "no"','0x33'),('let y "true"\nreturn if y "yes" "no"','yes')]}
bad=dict(roboface=':]] 1',lindenmayer='START',sushi51='Pr1',tilton='<~get~missing~>',csmile=cs('print(u);'),aiken=ak('q'),recorder='x : # . = v',interdemento='return bad')
def register(reg):
 for k,(_,_,ref) in defs.items():
  x='Ab<~>!"\\'
  reg(k,'python',['-B','/tools/arc49751a/main.py',k],tests[k]+[(wrap[k](x),x)],ref)
