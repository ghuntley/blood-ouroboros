import json
def text(s):
 assert s.isascii() and s.endswith('\n')
 return json.dumps(s[:-1])
wrap={
 'processing':lambda s:'println('+text(s)+');\n',
 'falcon':lambda s:'printl('+text(s)+')\n',
 'ol':lambda s:'(print '+text(s)+')\n',
 'ursalang':lambda s:'let write = process.stdout.write\nwrite('+json.dumps(s)+')\n'}
names={'processing':'Processing','falcon':'Falcon','ol':'Ol','ursalang':'Ursalang'}
labels={n:[label,label+' subset / CPython WASI'] for n,label in names.items()}
controls={
 'processing':[('size(128, 240);\nprintln(width/2 + height);','304\n'),('int a=6; int b=7; println("answer="+(a*b));','answer=42\n'),('println(hex(42,4));\nprintln(width);','002A\n100\n')],
 'falcon':[('s = "prefix"\n> s + "!"\n','prefix!\n'),('for i in [3:0]\n > i, "!"\nend\n','3!\n2!\n1!\n'),('for i in [1:4]\nprintl(i*2)\nend','2\n4\n6\n')],
 'ol':[('(define (rev s) (runes->string (reverse (string->runes s))))\n(print (rev "abλ"))','λba\n'),('(for-each (lambda (x) (print x ":" (* x x))) (quote (2 3)))','2:4\n3:9\n'),('(print (length (string->bytes "λ")) "/" (string-length "λ"))','2/1\n')],
 'ursalang':[('let write = process.stdout.write\nfor i in range(4) {\nwrite(i.toString())\n}','0123'),('let n = 6\nprint(n * 7)','42\n'),('for i in range(6) {\nif (i % 3 == 0) {\n print(i)\n}\n}','0\n3\n')]}
bad={'processing':'int a=5; println(missing);','falcon':'for i in [0:4]\n> i','ol':'(print (unknown 1))','ursalang':'write("no binding")'}
def register(reg):
 for n,label in names.items():
  reg(n,'python',['-B','/tools/comet35a/run.py',n],controls[n],'rosettacode.org/wiki/Category:'+label)

def processing(s):
 # Choose unused punctuation for string delimiters and control characters.
 # Runtime table data is alphanumeric only.
 safe=[chr(i) for i in range(33,127) if not chr(i).isalnum() and chr(i) not in s and chr(i) not in '"\\_']
 methods=''
 for c in '"\\\n\t':
  if c not in s or not safe:continue
  p=safe.pop()
  s=s.replace(c,p)
  methods+=f'.replace(char({ord(p)}),char({ord(c)}))'
 return 'print('+json.dumps(s)+methods+');\n'
del wrap['processing']
wrap['processing']=processing
controls['processing'].append((processing('Han"\\\nB'),'Han"\\\nB'))
