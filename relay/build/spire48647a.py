import json
def robol(s):return 'START\nDISP '+json.dumps(s)+'\nFINISH\n'
def coco(s):return '*cocomelon intro*\n'+json.dumps(s)+'\n'
def mong(s):return 'ᠳᠠᠷᠤᠮᠠᠯᠠᠬᠤ '+json.dumps(s)+'᠃\n'
def fash(s):return 'PRINT '+json.dumps(s)+'\n'
def olus(s):
 assert s.isascii()
 return json.dumps(s)+'\n'
def main(s):return '#include <stdio>\nint main() {\n'+s+'\nexit 0;\n}\n'
def bp(s):return main('printf('+json.dumps(s.replace('%','%%'))+');')
wrap={'robol47':robol,'coco47':coco,'mong47':mong,'fash47':fash,'olus47':olus,'bp47':bp}
def verse(k,x):
 line='time to '+k+' and '+x
 return '\n'.join((line,x,x,line,'')) 
decl='a, b ᠶᠢ ᠪᠦᠬᠦ ᠲᠣᠭ᠎ᠠ ᠪᠠᠷ ᠲᠣᠮᠢᠶᠠᠯᠠᠨ᠎ᠠ᠃\n'
def put(k,x):return k+' ᠶᠢ '+x+' ᠪᠣᠯᠭᠠᠨ ᠲᠣᠬᠢᠷᠠᠭᠤᠯᠤᠨ᠎ᠠ᠃\n'
show='ᠳᠠᠷᠤᠮᠠᠯᠠᠬᠤ '
items=[
('Robol(in)',94818,'stack, jumps and variables',[('START\nVAR x IS 8\nPUSH x\nPOP y\nDISP y\nFINISH','8'),('START\nFOCUS a\nDISP 1\nFLAG a\nDISP 42\nFINISH','42')],'START\nPOP z\nFINISH'),
('Cocomelon',130289,'numeric verses and arithmetic',[('*cocomelon intro*\n'+verse('room','jump eat')+verse('door','drink')+'room and door with mommy\nand we room','42'),('*cocomelon intro*\n'+verse('tree','run dream')+'and we tree','14')],'*cocomelon intro*\nand we absent'),
('Монгол хэл',124784,'typed scalars and addition',[(decl+put('a','14')+put('b','a+a')+show+'b᠃','28'),(decl+put('b','7')+show+'b+9᠃','16')],decl+put('a','"text"')),
('Fash',125211,'RAM, branching and in-memory files',[('READ 7 RAM0\nWRITE ./local/a.int RAM0\nREAD ./local/a.int RAM1\nPRINT RAM1*6','42'),('READ 3 RAM1\nSKIP RAM1>0\nPRINT 1\nPRINT RAM1+2','5')],'PRINT RAM8'),
('Olus2000',143616,'stack, ternary and arithmetic',[('0lus2000! olus20Oo olus2000! olus2OOo olus200o olus2000','101'),('0lus2ooo! olus200o olus2000! olus2OOo olus20OO olus2000','11')],'olus2000'),
('B+*',208571,'typed main, make and varf',[(main('make int v;\nvarf("%d", v, 6*7);\nprintf("%d", v);'),'42'),(main('str x;\nx = "foo";\nprintf("%s", x);\nputchar(33);'),'foo!')],main('str s;\ns = 2;'))]
labels={k:[v[0],v[0]+' '+v[2]+' subset / CPython WASI'] for k,v in zip(wrap,items)}
def register(reg):
 for c,k,(name,rev,_,tests,_) in zip('abcdef',wrap,items):
  src='hello\n"test"\\ %'
  reg(k,'python',['-B','/tools/spire48647a/'+c+'.py'],tests+[(wrap[k](src),src)],'esolangs.org/w/index.php?oldid='+str(rev))
