import json
def hollywood(s):
    assert s.isascii()
    return 'DebugPrintNR('+json.dumps(s)+')\n'
wrap={'hollywood':hollywood}
labels={'hollywood':['Hollywood','Hollywood debug console and loop subset / CPython WASI']}
cases=[
('For i = 5 To 1 Step -2\n DebugPrintNR(i)\nNext\n','531'),
('n = 1\nWhile n < 40\n n = n * 2\nWend\nDebugPrint("n =",n)\n','n = 64\n'),
('name$ = "script"\nIf 7 > 2\n DebugPrint("Hollywood " .. name$)\nElse\n DebugPrint("no")\nEndIf\n','Hollywood script\n'),
('s = 0\nFor i = 1 To 6\n s = s + i\nNext\nDebugPrint(s * 2)\n','42\n'),
(hollywood('a\\b\n"xx"\n'),'a\\b\n"xx"\n')]
def register(reg):
    reg('hollywood','python',['-B','/tools/orbit07b/hollywood.py'],cases,'www.hollywood-mal.com/docs/html/hollywood/DebugPrint.html')
