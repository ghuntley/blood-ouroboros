def encode(s):
 assert s.isascii() and '^n' not in s and '\r' not in s
 return 'DFS '+s.replace('\n','^n')+'\nMOV C*::%s\n'
wrap={'asm6969':encode}
labels={'asm6969':['6969 Assembler','Slot, arithmetic and jump interpreter / CPython WASI']}
controls=[('DFF 7\nMML 6\nMOV C*::%f','42.0'),('MEM 2\nDFS hi\nMOV M*[1]::%s\nADD M*[1]::there\nMOV C*::%s','hithere'),('DFS foo\nCMP %s=foo\nJMP ?ok\nMOV C*::miss\nPNT ok\nMOV C*::hit^n','hit\n'),(encode('hi!\n'),'hi!\n')]
reject='MEM 2\nMOV C*::M*[2]'
def register(reg):reg('asm6969','python',['-B','/tools/spire48619f/asm.py'],controls,'esolangs.org/wiki/6969_Assembler')
