from json import dumps
def hole(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'module Main exposing (main)\nmain :: IO () = do\n  println '+dumps(s,ensure_ascii=False)+'\n'
wrap={'hole':hole}
labels={'hole':['Hole','sjusjdkzhsiqjqbz-rgb/hole-lang']}
def register(reg):
 reg('hole',"teamrustkf",[],[('module Main exposing (main)\n\nadd a b :: Int -> Int -> Int = a + b\n\nmain :: IO () = do\n  println (show (add 40 2))\n', '42\n'), ('module Main exposing (main)\nmain :: IO () = do\n  println "Hi"', 'Hi\n'), ('module Main exposing (main)\nmain :: IO () = do\n  println "a\\nb"', 'a\nb\n')],'github.com/sjusjdkzhsiqjqbz-rgb/hole-lang')
