def zephyr(s):
 assert '"' not in s and "'" not in s
 return '{payload = "'+s+'"}{payload}'
def kitten_raw(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 s=s[:-1]
 markers=[]
 for c in [34,39,96]:
  k='~Q'+str(c)+'~'
  if chr(c) in s:
   assert k not in s
   s=s.replace(chr(c),k)
   markers.append((k,c))
 exp='`'+s+'`'
 for k,c in markers:exp=f'replace({exp},`{k}`,char({c}))'
 return 'print('+exp+')\n'
wrap={'sailzephyr':zephyr}
labels={'sailzephyr':['Zephyr (Sailthru)','ianhoffman/interpret_z']}
def register(reg):
 reg('sailzephyr','python',['-B','/tools/pyily/run.py'],[('{n = 6}{if n == 6}{n * 7}{else}{0}{/if}','42'),(zephyr('a\nb\n'),'a\nb\n')],'github.com/ianhoffman/interpret_z')
def ksm_emit(s):
 from json import dumps
 return '.ksm\npush '+dumps(s,ensure_ascii=False).replace(chr(96),chr(92)+"x60")+'\nemit\n'
