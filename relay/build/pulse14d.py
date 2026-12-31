import json
def prog(body):return 'instr 1\n'+body+'\nendin\n'
def emit(s):
 if '}}' in s or s.endswith('}'):return prog('Smsg = '+json.dumps(s)+'\nprints "%s", Smsg')
 return prog('Smsg = {{'+s+'}}\nprints "%s", Smsg')
wrap={'csound':emit}
labels={'csound':['Csound','Independent initialization-time text opcode interpreter / CPython WASI']}
controls=[
 (prog('iN init 1\nwhile iN < 4 do\nprints "%d", iN\niN = iN + 1\nod'),'123'),
 (prog('Sout strcat "a", "bc"\niL strlen Sout\nprints "%s:%d", Sout, iL'),'abc:3'),
 (prog('iN = 4 + 6 * 2\nSline sprintf "n=%d", iN\nprints "%s", Sline'),'n=16'),
 (prog('prints "hello\\n"'),'hello\n'),
 (emit('}} " and 30%\n'),'}} " and 30%\n'),
 (emit('quote " and 87%\n\tline 2\n'),'quote " and 87%\n\tline 2\n')]
def register(reg):reg('csound','python',['-B','/tools/pulse14d/csound.py'],controls,'csound.com/manual/opcodes/prints/')
