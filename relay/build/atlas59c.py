def easytrieve(s):
 assert s.endswith('\n') and '\r' not in s
 return 'JOB INPUT NULL\n'+''.join("DISPLAY '"+x.replace("'","''")+"'\n" for x in s[:-1].split('\n'))+'STOP\n'
wrap={'easytrieve':easytrieve}
labels={'easytrieve':['Easytrieve','Original Easytrieve JOB subset / Python WASI']}
controls=[("DEFINE CNT W 2 N VALUE 0\nJOB INPUT NULL\nCNT = CNT + 1\nIF CNT EQ 3\nDISPLAY 'finished'\nSTOP\nELSE\nDISPLAY 'again'\nEND-IF\n","again\nagain\nfinished\n"),("DEFINE A W 1 N\nJOB INPUT NULL\nA = 2 * 3 + 1\nDISPLAY A\nSTOP\n","7\n"),(easytrieve("X 'AB'\nY\n"),"X 'AB'\nY\n")]
def register(reg):
 reg('easytrieve','python',['-B','/tools/atlas59c/run.py'],controls,'github.com/BroadcomMFD/easytrieve-language-support/tree/ff07cbe67deed59915d89d69d2a812961a041204')
