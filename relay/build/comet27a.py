import json
def prog(s):
 return '#徴兵する 《標準ライブラリ》\n関数 整数型 主な過程()\n{\n'+s+'\n返す 0；\n}\n'
def cjprog(s):
 return prog('文字列型 message；\nmessage = '+json.dumps(s,ensure_ascii=False)+'；\n出力(message)；')
wrap={'cjprog':cjprog}
labels={'cjprog':['CJProg','Original typed scalar subset / Python WASI']}
tests=[(prog('整数型 x；\nx = 6；\n出力(x * 7)；'),'42'),(prog('整数型 n = 3；\n条件付きループ (n > 0)\n{\n出力(n)；\nn = n - 1；\n}'),'321'),(prog('出力("answer=", 10 + 4)；'),'answer=14')]
invalid=[prog('整数型 n = "bad"；'),prog('出力(2)')]
def register(reg):
 reg('cjprog','python',['-B','/tools/comet27a/cjprog.py'],tests,'esolangs.org/w/index.php?title=CJProg&oldid=145570')
