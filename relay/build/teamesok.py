from functools import lru_cache
import teamjsau
D='__INSERT_TABLE__'
class Program(str):pass
def char(c):
 result='';prev='0'
 for b in f'{ord(c):08b}'[::-1]:
  result+='*'+('!' if b!=prev else '')
  prev=b
 return result+'.'
def pair(b):return '!,,!' if b=='1' else '!,!,'
def encode(bits):
 assert bits[::2]=='1'*(len(bits)//2)
 return ''.join(map(pair,bits[1::2]))
@lru_cache(maxsize=128)
def emit(c):return encode(teamjsau.emit(c))
def pride(s):
 assert s.endswith('.')
 p=Program(D.join(map(encode,s[:-1].split(D)))+char('.'))
 p.target=s.target
 return p
def sibilant(p):
 import json
 return '(std.out.puts (+ (.join (Array.from '+json.dumps(p.target)+' (lambda (c) (.replaceAll (.replaceAll (.join (.reverse (.split (.padStart (.toString (.charCodeAt c 0) 2) 8 "0") "")) "") "1" "!,,!") "0" "!,!,"))) "") "'+char('.')+'"))'
wrap={'pride':pride,'sibilant':sibilant}
labels={'pride':['PRIDE','WASI C port']}
def register(reg):
 reg('pride','teamesok',[],[('!,,!-,,','1100'),(char('A'),'A'),('*!@,,','00'),('[!,],','11')],'github.com/las-r/pride/tree/dc0ebc601a8fec10a677f0d589d9b71d1ffe2f98')
