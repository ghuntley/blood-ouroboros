def rust(s):
 assert s.count('__INSERT_TABLE__')==1 and '"###' not in s
 pieces=s.partition('__INSERT_TABLE__')
 return 'fn main() { for part in ['+', '.join('r###"'+p+'"###' for p in pieces)+'] { print!("{}", part); } }\n'
wrap={'rust':rust}
labels={'rust':['Rust','Ouroboros interpreter using syn (Rust 2021 subset)']}
def register(reg):
 reg('rust','teamruste',[],[('fn main(){let x=6*7;println!("x={}",x);}','x=42\n'),('fn main(){for x in ["hi","!"] { print!("{}",x); }}','hi!')],'www.rust-lang.org/')
