import json
D='__INSERT_TABLE__'
def xah(s):
 assert ';' not in s
 return '!\n@'+s+';\n#\n'
def bus(address,opcode):
 return f'ADDR [{address},8]\nCTRL [{opcode},7]\nTICK\n'
def atto(s):
 # Load program memory at the data label and test each byte before display.
 assert s.isascii() and '\x00' not in s
 parts=[]
 for line in s.splitlines(True):
  val=line.rstrip('\n')
  if val:
   assert '"' not in val
   parts.append('"'+val+'"')
  if line.endswith('\n'):parts.append('$0A')
 return ('TICK { CTRL+7(2) ! }\nDATA [MESSAGE]\n'+bus(1,1)
   +'LOOP:\nCTRL+7 0\nDATA 1(32)\n'+bus(1,3)+bus(2,3)+bus(1,7)+bus(1,0)
   +'DATA [DONE]\n'+bus(4,41)+'DATA [DRAW]\n'+bus(4,42)+'DATA 1(32)\n'+bus(5,1)+bus(0,1)
   +'DRAW:\nCTRL+7 0\n'+bus(5,0)+bus(2,1)+bus(11,3)+bus(2,0)+'DATA [LOOP]\n'+bus(0,1)
   +'DONE:\nCTRL+7 0\nCTRL+7 |\nMESSAGE:\n'+' '.join(parts)+' $00\n')
class Source(str):pass
def sharpcode(x):return x.translate({i:'(%02X);'%i for i in range(128)})
def sharp(s):
 a,b=s.split(D)
 v=Source(sharpcode(a)+D+sharpcode(b))
 v.text=s
 return v
def dspcode(x):return x.translate({i:'"(%02X);"'%i+'.´'*5 for i in range(128)})
def dsp(s):
 a,b=s.text.split(D)
 v=Source('>'+dspcode(a)+D+dspcode(b)+'@\n')
 v.text=s.text
 return v
def duel(s):
 text=s.text
 chars=set(text+'abcdef0123456789X')
 values=[dspcode(chr(i)) if chr(i) in chars else '' for i in range(128)]
 payload=json.dumps(text).replace("'",r'\u0027').replace('&',r'\u0026').replace('<',r'\u003c')
 return """<view name="Pipe"><%# ">" %><for each='"""+payload+""".split("")'><%# """+json.dumps(values,separators=(',',':'))+"""[data.charCodeAt(0)] %></for><%# "@\\n" %></view>\n"""
wrap={'duel59':duel,'dspc59':dsp,'shp59':sharp,'atto59':atto,'xah59':xah}
def table(d,k):return {'dspc59':dspcode,'shp59':sharpcode}.get(k,str)(d)
labels={k:[name,'Local '+desc+' / CPython WASI'] for k,name,desc in zip(wrap,['DUEL','2DSPC','Sharp','AttoASM','XAH'],['DUEL Views templates and scalar expression rendering','2D queue machine and pointer operations','hex stack machine, arithmetic and loops','AttoWPU bus and text display instruction subset','standard initialization, text output and termination'])}
wiki='esolangs.org/w/index.php?title='
refs=['github.com/mckamey/duel/tree/538ba889638ada89758495f2cb68bf99b7f45c4d']+[wiki+n for n in ('2DSPC&oldid=183178','Sharp&oldid=118424','AttoASM&oldid=106080','XAH&oldid=92254')]
def view(s):return '<view name="Example">'+s+'</view>\n'
def pulse(code):return 'TICK { CTRL+7(2) ! }\n'+code+'CTRL+7 |\n'
tests={
'duel59':[(view('<%= 6 * 7 %>'),'42'),(view('<for count="4"><%= index+1 %></for>'),'1234'),(view("""<for each='["x","&"]'><%= data.toUpperCase() %></for>"""),'X&amp;')],
'dspc59':[(">''6''''7''[*].@",'42'),('>"abc".´.´.@','abc'),('>v\n >"z".@','z')],
'shp59':[('(6)(7)*,','42'),('(41)(42)|;;','AB'),('(2)=[(41);(1)-=]','AA')],
'atto59':[(pulse('DATA [64]\nDATA+31 !\n'+bus(11,3)),'A'),(pulse('DATA [42]\n'+bus(2,3)+'DATA 1(32)\n'+bus(2,1)+bus(11,3)),'*'),(atto('AB'*129), 'AB'*129)],
'xah59':[('!\n@foo;\n#','foo'),('! @ab; @cd; #','abcd'),('! @1; @2; @3; #','123')]}
bad=[view('<%= missing %>'),'>[+]@',';','ADDR [99,8]\nCTRL+7 !\n','! @oops;']
def register(reg):
 for k,url in zip(wrap,refs):reg(k,'python',['-B','/tools/arc53859a/run.py',k],tests[k],url)
