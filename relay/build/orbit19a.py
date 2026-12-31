import json
def intstr(s):
 assert s.endswith('\n')
 return 'clr()\nconcat('+json.dumps(s[:-1],ensure_ascii=False).replace(chr(39),r"\u0027")+')\noutpstr()\n'
wrap={'intstr':intstr}
labels={'intstr':['IntStr','Cordership register semantics / Python WASI']}
def register(reg):
 reg('intstr','python',['-B','/tools/orbit19a/main.py'],[
 ('add(3)\nwhile int_reg:\n    concstrint()\n    sub(1)\noutpstr()','abcdef321\n'),
 ('delete(4)\nadd(6)\nmul(7)\nconcstrint()\noutpstr()','ab42\n'),
 ('if int_reg:\n    outpstr()\nelse:\n    bitor(6)\n    bitxor(4)\n    outpint()','2\n'),
 (intstr('a"b\\c\n'),'a"b\\c\n')
 ],'esolangs.org/w/index.php?title=IntStr&oldid=208559')
