def emit(s):
 assert '\r' not in s and s.endswith('\n')
 return ''.join(('Set Toilet {msg} To '+l+'\nToilet {msg}\n' if '"' in l else 'Toilet "'+l+'"\n') for l in s[:-1].split('\n'))
wrap={'skibidi28':emit}
labels={'skibidi28':['Skibidi Toilet','Batch-style variable and loop subset / CPython WASI']}
payload='abc xyz\n9\n'
bad=['Toilet {unknown}\n','End Skibidi\n']
def register(reg):
 reg('skibidi28','python',['-B','/tools/spire48628a.py'],[
 ('Set Toilet {x} To "a b"\nToilet {x}\n','a b\n'),
 ('Set Toilet {i} To 1\nStart Skibidi {i} = 1\nSkibidi Toilet\nSet Toilet {i} To 2\nEnd Skibidi\nToilet {i}\n','Skibidi Toilet\n2\n'),
 ('Set Toilet {i} To 4\nStart Skibidi {i} < 2\nToilet "bad"\nEnd Skibidi\nToilet "hi"\n','hi\n'),
 (emit(payload),payload)],'esolangs.org/w/index.php?title=Skibidi_Toilet&oldid=129196')
