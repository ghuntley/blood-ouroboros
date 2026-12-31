import json
def emit(s):return 'S(1,0): (0,0) <= '+json.dumps(s).replace("'",r"\u0027")
wrap={'spreadsheet17':emit}
labels={'spreadsheet17':['SPREADSHEET','Synchronous grid updates and postfix evaluation / CPython WASI']}
controls=[(emit('hello'),'hello'),('V(1,1): 7\nS(2,1): (0,0) <= (1,1) $ 6 *','42'),('V(2,0): 5\nS(1,1): (0,0) <= (2,0) $\nS(1,0): (2,0) <= 7','57'),('S(1,0): (0,0) <= "abc" # 2 ^','9')]
bad=['S(1,0): (0,0) <= +','V(2,1): 7\nS(3,2): 7 <= 3','wat']
def register(reg):
    reg('spreadsheet17','python',['-B','/tools/arc49717d/main.py'],controls,'esolangs.org/w/index.php?title=SPREADSHEET&oldid=96891')
