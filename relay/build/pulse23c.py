import json
header='''module Main where
open import IO using (Main; run; putStr; putStrLn)
open import Data.String using (String; _++_)
open import Data.Nat using (_+_; _*_)
open import Data.Nat.Show using (show)
'''
def unit(expr,definitions=''):
 return header+definitions+'main : Main\nmain = run ('+expr+')\n'
def encode(s):
 return unit('putStr '+json.dumps(s,ensure_ascii=False))
wrap={'agda2':encode}
labels={'agda2':['Agda2','Agda equations, strings, naturals and IO actions / CPython WASI']}
controls=[(unit('putStrLn (hello "Ada")','hello : String -> String\nhello x = "Hi " ++ x\n'),'Hi Ada\n'),(unit('putStr (show (3 + 4 * 5))'),'23'),(unit('putStr (g "Y" "Z")','g : String -> String -> String\ng a b = b ++ a\n'),'ZY'),(encode('a\\b"\n'),'a\\b"\n')]
def register(reg):
 reg('agda2','python',['-B','/tools/pulse23c.py'],controls,'github.com/agda/agda-stdlib/tree/master/src')
