import json
def main(body):return 'Program start.\n'+body+'\nKill program.\n'
def encode(s):return main('print('+json.dumps(s,ensure_ascii=False)+')')
wrap={'azureheartc':encode}
labels={'azureheartc':['AzureHeartC','Functions, numeric variables and branches / CPython WASI']}
def register(reg):
 fib='''Function fib start with type int.
arguments: int x.
if x == 0:
 return 0
elif x == 1:
 return 1
else:
 return fib(x-2)+fib(x-1)
endif.
End Function.
'''
 def parity(n):return main('defvar x -> int\nx='+str(n)+'\nif x modulo 2 equals to 0:\nprint("even")\nelse:\nprint("odd")\nendif.')
 reg('azureheartc','python',['-B','/tools/nova02b/azureheartc.py'],[
 (fib+main('print(fib(9))'),'34'),(parity(4),'even'),(parity(5),'odd'),
 (main('defvar a, b -> float\na=2.25\nb=a+1\nprint(b)'),'3.25'),
 (encode('abc"\\é\n'),'abc"\\é\n')],'https://esolangs.org/w/index.php?title=AzureHeartC&oldid=125103')
