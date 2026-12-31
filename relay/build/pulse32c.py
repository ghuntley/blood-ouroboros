"""Meaoiu, using a literal with an actual Chinese call and statement tail."""
import teamjsaf
def encode(s):
 assert s.endswith('\n') and "'" not in s and '\\' not in s
 t=teamjsaf.Program(''.join("扒[='"+line+"'=]喵~\n" for line in s[:-1].split('\n')))
 if hasattr(s,'target'):t.target=s.target
 return t
wrap={'meaoiu':encode}
labels={'meaoiu':['喵谕 Meaoiu','Meaoiu scalar expression and binding interpreter / Python WASI']}
controls=[
 ('蹭 甲 就是 10+2*3 -, 7 *, 2~ 扒[=甲=]喵~','18\n'),
 ('蹭 甲 就是 3~ 蹭 乙 就像 甲~ 甲 就是 5~ 扒[=乙=]喵~','3\n'),
 ("蹭 甲 就是 'hello'~ 蹭 乙 才是 甲~ 扒[=乙=]喵~",'hello\n'),
 ('蹭 x 就是 2~ [# 扒[="yes"=]喵~ #] 好不好? x > 1 不然 [# 扒[="no"=]喵~ #]~','yes\n'),
 (encode('abc"hi"\n'),'abc"hi"\n')]
bad=['蹭甲','扒[=unknown=]喵~','蹭 甲 就是 7~ 蹭 乙 才是 甲~ 扒[=甲=]喵~']
def register(reg):reg('meaoiu','python',['-B','/tools/pulse32c/cat.py'],controls,'esolangs.org/w/index.php?title=%E5%96%B5%E8%B0%95_Meaoiu&oldid=188213')
