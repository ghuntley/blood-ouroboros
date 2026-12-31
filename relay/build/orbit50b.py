def cache(s):
 assert '\r' not in s
 return 'Relay\n'+''.join(' set msg="'+part.replace('"','""')+'"\n write msg'+(',!' if i<s.count('\n') else '')+'\n' for i,part in enumerate(s.split('\n')))+' quit\n'
wrap={'cacheobj50':cache}
labels={'cacheobj50':['Caché ObjectScript','Local Caché ObjectScript routine subset / CPython WASI']}
controls=[('HALVE\n set x = 8\n while (x > 0) {\n write x,!\n set x = (x \\ 2)\n }\n quit\n','8\n4\n2\n1\n'),(' set a=6*7\n write a,!','42\n'),(' set a="hi"\n set b=a _ a\n write b','hihi'),(cache('a"b\nx'),'a"b\nx')]
def register(reg):reg('cacheobj50','python',['-B','/tools/orbit50b/cache.py'],controls,'rosettacode.org/wiki/Loops/While#Cach%C3%A9_ObjectScript')
