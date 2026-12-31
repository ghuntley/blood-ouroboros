def betterave(s):
 assert s.isascii()
 return ',+*482'.join('$"'+p+'"' if p else '' for p in s.split('"'))
wrap={'betterave':betterave}
labels={'betterave':['Betterave','Scheme prefix evaluator']}
def register(reg):
 reg('betterave','qjs',['--std','--script','/tools/schemefortyfour/betterave.js'],[
 ('.*67','42'),
 ('A3[.aA-a1|>a0]','321'),
 ('AB1[.b,*48TbB+abAt|<b**455],*25','1 2 3 5 8 13 21 34 55 89 \n'),
 ('"abc"&0*88#07$0','abc@7'),
 ('?0.1!?1.2!','2'),
 (betterave('a"b\n'),'a"b\n')],
 'esolangs.org/w/index.php?title=Betterave&oldid=35547')
