def encode(s):
 assert '\r' not in s
 n=s.count('\n')
 return ''.join('{'+t.replace("'","''").replace('}',"'}")+'}'+('p' if i<n else 'P') for i,t in enumerate(s.split('\n')) if t or i<n)+'q\n'
wrap={'unilinear':encode}
labels={'unilinear':['Unilinear','Grouped string and postfix stack language / CPython WASI']}
def register(reg):
 reg('unilinear','python',['-B','/tools/pulse02b/unilinear.py'],[
 ('89*7-aPq','A'),('{abc}3*23$pq','bca\n'),('1?{oops}{ok}Pq','ok'),('{abc}#2+Pq','5'),
 (encode('abc}\'x\n\nz'),'abc}\'x\n\nz')],'https://esolangs.org/w/index.php?title=Unilinear&oldid=96997')
