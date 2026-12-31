import re,json
def mash(s):
 assert ';' not in s and s.endswith('\n')
 return ''.join('$'+line+';\n' for line in s[:-1].split('\n'))
def des(s):
 assert s.endswith('\n')
 return '{\n'+''.join(';('+json.dumps(line)+')print\n' for line in reversed(s[:-1].split('\n')))+'} ()main func\n'
def eng(s):
 assert s.endswith('\n')
 return ''.join('Print "'+line.replace('"','""')+'" to screen.\n' for line in s[:-1].split('\n'))
def pain(s):
 return '1+|'*34+ ''.join('A>|' if t=='"' else '"'+t+'"|C>|' for t in re.split('(")',s) if t)+'@\n'
def soal(s):
 return ''.join("""'"'o""" if t=='"' else '"'+t+'"o' for t in re.split('(")',s) if t)
def af(s):
 s=s.replace('"','""')
 return '$(v,str):(v,"'+s+'")<(v) \n'
wrap={'mash33':mash,'desrever':des,'careteng':eng,'asciifunc':af,'soallang':soal,'pain33':pain}
records={
'mash33':('Mash',95530,'variables, integer arithmetic and comparator guards',[
('_x\nm+17,25,x\n%x','42\n'),('_a\n+_7\n= a,5\n*$no;\n@$ok;'.replace('= ','='),'ok\n'),('>7,3\n*$yes;','yes\n')],'%absent'),
'pain33':('Pain',202903,'FIFO, cell tape, arithmetic and loops',[
('"A"|"B"|C>|C>|@','AB'),('1+|1+|[|vP|1-|]|@','21'),('"H"|A<|1+|A>|@','I')],'sR|@'),
'soallang':('Soallang',163768,'dynamic stack, numeric and comparison operators',[
('"6""7"*o','42'),("'9':'3'/o~","3.0"),('"2""1">o','1')],'"oops'),
'asciifunc':('AsciiFunc',200342,'typed variables, string operations and jumps',[
('$(v,num)=(v,38)+(v,4)<(v)','42'),('$(v,str):(v,"hey")!(v)&(v,"!")<(v)','HEY!'),('$(n,num)+(n,7)?(n,4)+(n,2)<(n)','7')],'<(missing)'),
'desrever':('Desrever',147554,'bottom-up lines, print and reversed comments',[
('{\n;("last")print\n;("first")print\n} ()main func','first\nlast\n'),('{\nignored // ;("ok")print\n} ()main func','ok\n'),('{\n;("A")print\nignored //\n;("B")print\n} ()main func','B\nA\n')],'main'),
'careteng':('^English',183783,'bounded natural-language arithmetic and conditional ranges',[
('Print the numbers from 2 to 5. For any number n, there is:\nIf n mod 2 = 0, print "E".\nOtherwise, print the value of n.','E\n3\nE\n5\n'),
('Print the numbers from 3 to 3. For any number n, there is:\nIf n mod 3 = 0, print "yes".\nOtherwise, print the value of n.','yes\n'),
('Print "OK" to screen, without newline.','OK')],'Print.')
}
labels={k:[v[0],v[0]+' '+v[2]+' subset / CPython WASI'] for k,v in records.items()}
def register(reg):
 for k,(name,old,_,tests,bad) in records.items():
  ref='esolangs.org/w/index.php?title='+name.replace('^','%5E')+'&oldid='+str(old)
  reg(k,'python',['-B','/tools/spire48633a/main.py',k],tests,ref)
