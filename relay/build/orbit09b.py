import json
def unit(body,decl=''):
 return '#lang transd\nmodule MainModule : { '+decl+' _start: (lambda '+body+') }\n'
def transd(s):
 assert s.endswith('\n') and all(c in '\r\t\n' or ord(c)>=32 for c in s)
 return unit('(lout '+json.dumps(s[:-1],ensure_ascii=False)+')')
wrap={'transd':transd}
labels={'transd':['Transd','Transd MainModule subset / CPython WASI']}
tests=[(unit('(lout (product 6 7))','product: (lambda x Int() y Int() (ret (* x y))),'),'42\n'),(unit('(with n Int() (= n 10) (lout (* n 5)))'),'50\n'),(unit('(with v [1,2,3] (add v 4) (for i in v where (not (mod i 2)) do (textout i ";")))'),'2;4;'),(unit('(with v (for i in Range(5) project (* i i)) (lout (get v 4)))'),'16\n'),(transd("a\\b\n'c\"\n"),"a\\b\n'c\"\n")]
def register(reg):
 reg('transd','python',['-B','/tools/orbit09b/transd.py'],tests,'github.com/transd-lang/transd/tree/88766e356c98788a03118e8240aa30617332fcf2')
