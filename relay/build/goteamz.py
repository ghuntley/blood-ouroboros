from json import dumps
from goteaml import line
from goteamy import tel as previous_tel
def q(s):return dumps(s,ensure_ascii=False)
def jsl(s):
 assert '\\' not in s
 return q(line(s))+'\n'
def chevron(s):
 assert not any(k in line(s) for k in ['>', '^','\n'])
 return '>'+s
def tel(s):return previous_tel(s).replace('>','\\u003e').replace('^','\\u005e')
wrap={
 'jsl':jsl,
 'chevron':chevron,
 'tel':tel,
 'spirit':lambda s:'(core/print '+q(line(s))+')\n',
 'hank':lambda s:'(){'+q(s)+'}\n',
}
rows=[
 ('jsl','Jansky Stack Language','jansky/JSL',('6 7 *','42.000000\n')),
 ('chevron','Chevron','superloach/chevron',('6*7>>x\n>^x','42\n')),
 ('spirit','Spirit','raziman18/spirit',('(core/print (* 6 7))','42\n')),
 ('hank','Hank','Igazine/hank-go',('(){x=42\nx}','42')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamz'+n,[],[a,(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
