import json,re
def blue29(s):
 return '开机。\n设备已配对至'+json.dumps(s,ensure_ascii=False)+'。\n关机。\n'
def tianzi29(s):
 return '[['+re.sub(r'[\[\]]',lambda m:'[[%d:u]]'%ord(m[0]),s)+'>relay]][[<relay]]'
def migp29(s):
 assert '"' not in s
 return '1,2:2,2|"'+s+'"'
def around29(s):
 return 'hi\nim saying "'+s.replace('"','""')+'"\nbye\n'
def jgrid29(s):
 return 'print("'+s.replace('"','""')+'")\nend()\n'
def brackit29(s):
 assert s and s.isascii()
 return ''.join({"'":'d3*','"':'f2*4+','\n':'a'}.get(t,"'"+t+"'") for t in re.findall("""[^'"\n]+|['"\n]""",s))+'r~ol.\n'
wrap={f.__name__:f for f in (blue29,brackit29,jgrid29,around29,migp29,tianzi29)}
info={
'blue29':('蓝牙设备已准备连接',185941,'typed variables, volume and pairing',[
 (blue29('啊。'),'啊。'),('开机。\n蓝牙设备(x(int))已准备连接。\n蓝牙设备(x)已进入41状态。\n(x) - 加大音量。\n成功连接至蓝牙设备(x)。\n关机。','42'),('开机。\n蓝牙设备(y(char))已准备连接。\n蓝牙设备(y)已进入0x42状态。\n(y) - 减小音量。\n成功连接至蓝牙设备(y)。\n关机。','A')],'开机。'),
'brackit29':('Brackit',191787,'main stack, variables and loops',[('76*n','42'),('5x x2+_ xn','7'),("3!'a'o.",'aaa'),(brackit29('a"\nb\''),'a"\nb\'')],'~o'),
'jgrid29':('Javagrid',149573,'toroidal parameter passing and number conditions',[
 ('right(6)|i:number\n |print(i*7)\n |end()','42'),('left(3)||x:number\n ||print(x)\n ||end()','3'),('down(5)\n---\nn:number\nn>2 print("hi")\nend()','hi')],'print("x")'),
'around29':('AroundEnglish',159297,'variables, concatenation and while',[
 ('hi\ni think red is 2\nbring it up\nim saying red and "!"\nbye','3!'),('hi\ni think green is 3\nwhile green is not 0\nim saying green\nbring it down.\nbye','321'),(around29('A"B'),'A"B')],'hi\nsay missing\nbye'),
'migp29':('MIG+',162990,'shared variable and indexed control transfers',[
 ('1,2:2,2|1:3,4|"no"|"yes"','yes'),('2,1,"a":2\n"x"|"b"','ab'),('1,1,"z":2|1,1,"a":3|','za')],'1:2'),
'tianzi29':('填字',204354,'nested KV, integer math and codepoint macros',[
 ('[[6>n]][[#*[[<n]] 7]]','42'),('[[[[65:u]]*3]]','AAA'),('[[#-9 3]][[#+1 2]]','63'),(tianzi29('A[[B]]'),'A[[B]]')],'[[<absent]]')}
labels={k:[n,d+' subset / CPython WASI'] for k,(n,r,d,t,e) in info.items()}
def register(reg):
 for k,(n,r,d,t,e) in info.items():reg(k,'python',['-B','/tools/arc49729a/'+k+'.py'],t,'esolangs.org/w/index.php?oldid='+str(r))
