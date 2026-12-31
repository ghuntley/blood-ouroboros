import re
def module(code):
 return 'type IO = (i32) => i32; import { memory: Memory, put: IO, putchar: IO } from "env"; export function run(): i32 { '+code+' return 0; }\n'
def walt(s):
 s=s.encode('utf8').decode('latin1')
 return module(''.join('put("'+x+'");' if len(x)>1 else 'putchar('+str(ord(x))+');' for x in re.findall(r'[^"\\\n\r\x80-\xff]+|["\\\n\r\x80-\xff]',s)))
wrap={'walt':walt}
labels={'walt':['walt','Walt i32 and static memory subset / CPython WASI']}
def register(reg):
 reg('walt','python',['-B','/tools/orbit31b.py'],[(module('let n: i32 = 6; n = n * 7; putchar(n + 23);'),'A'),(module('const msg: i32 = "Hi"; put(msg); putchar(i32.load8_u(msg) + 47);'),'Hi1'),(module('putchar(4294967295 + 67);'),'B')],'github.com/ballercat/walt/tree/2a51deab95106d4560b8b829c4e44a09413d8db1')
