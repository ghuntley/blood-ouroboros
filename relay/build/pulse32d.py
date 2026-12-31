import teamjsaf
def encode(s):
 assert s.endswith('\n') and len(s.split())==1 and s[:-1]==s.strip() and '(' not in s and ')' not in s
 t=teamjsaf.Program('PRINT (STRING '+s[:-1]+')\n')
 if hasattr(s,'target'):t.target=s.target
 return t
wrap={'keyword32':encode}
labels={'keyword32':['KEYWORD','Keyword-based prefix language, lists and code blocks / Python WASI']}
controls=[
 ('VAR a (NUMBER NUM NUM)\nPRINT (MUL (VAR a) (NUMBER NUM NUM NUM))','6\n'),
 ('KEYWORD HI (STRING hello)\nLOOP 2 CODE\nPRINT (HI)\nEND','hello\nhello\n'),
 ('PRINT (INDEX (LIST (STRING abc) NEXT (STRING def) END) (NUMBER NUM))','def\n'),
 ('GOTO next\nPRINT (STRING wrong)\nLABEL next\nPRINT (STRING ok)','ok\n'),
 (encode('2/-101010\n'),'2/-101010\n')]
bad=['PRINT (VAR x)','GOTO unknown','LOOP 3 CODE','PRINT (STRING abc']
def register(reg):reg('keyword32','python',['-B','/tools/pulse32d/keywordrun.py'],controls,'esolangs.org/w/index.php?title=KEYWORD&oldid=123845')
