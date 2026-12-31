import json
def encode(s):
 assert '\r' not in s and '\n' in s
 return '~2025\n~c-10\n~unicode c-d\n'+'~d-\n'.join('-~v-'+part+'\n~v-\n' for part in s.split('\n'))+'~2O25\n'
wrap={'tildenum':encode}
labels={'tildenum':['～2O25-12345','Number and raw text assignments, Unicode conversion, addition, multiplication, division, exponentiation, comments and stdout / CPython WASI']}
controls=[('~2025\n~a-7\n~a*6\n~a-\n~2O25', '42'), ('~2025\n-~s-ab\n~s^3\n~s-\n~2O25', 'ababab'), ('~2025\n~z-88\n~unicode z-w\n~w-\n~2O25', 'X')]
negative='~2025\n~a-1'
def register(reg):reg('tildenum',"python",["-B","/tools/arc49758f/main.py"],controls,'esolangs.org/w/index.php?title=%EF%BD%9E2O25-12345&oldid=176487')
