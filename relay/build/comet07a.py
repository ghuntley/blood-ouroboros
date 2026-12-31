import json
def program(body,prelude=''):
    return 'module Main\n'+prelude+'fun setup() = {\nIo:beginSerial(9600)\n'+body+'\n}\nfun loop() = ()\n'
def juniper(s):
    assert s.isascii()
    return program('Io:printStr('+json.dumps(s)+')')
wrap={'juniper':juniper}
labels={'juniper':['juniper','Caleb Helbling / independent functional subset with serial output']}
negative={'juniper':program('Io:printStr(42)')}
def register(reg):
    reg('juniper','python',['-B','/tools/comet07a/main.py'],[
        (program('let n = 7\nIo:printInt(times(n,6))','fun times(a : int32,b : int32) : int32 = a*b\n'),'42'),
        (program('Io:printInt(fact(5))','fun fact(n : int32) : int32 = if n==0 {1} else {n*fact(n-1)}\n'),'120'),
        (program('let x = "hello"\nIo:printStr(x)\nIo:printInt(6*7)'), 'hello42'),
        (juniper('Hello\n"\\'),'Hello\n"\\')
    ],'github.com/calebh/Juniper/tree/749216c4b7ceb2abaa5084fd49e4574bc30c2e6a')
