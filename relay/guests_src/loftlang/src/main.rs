#![forbid(unsafe_code)]

use loft_check::{Prog, check, infer};
use loft_eval::{
    eval::{Eval, RowVal},
    refine,
};
use loft_ir::{Code, Diag, Res, Sources, Span};
use loft_parse::ast::{FnDecl, Item};
use std::io::{self, Read, Write};
use std::process::ExitCode;

/// Extract stdout bytes from Stage-0 emitted rows of `kind Out`:
/// - `kind Out @World (b: u ...)` -> 1 byte per row (`b` in 0..=255)
/// - `kind Out @World (n: u ..., w0: u, ...)` -> first `n` little-endian bytes packed across `w0..`
fn extract_out_bytes(prog: &Prog<'_>, tables: &[Vec<Vec<RowVal>>]) -> Res<Vec<u8>> {
    let Some(kind_idx) = prog.kind_order.iter().position(|&k| k == "Out") else {
        return Err(Diag::new(
            Code::E011,
            Span::NONE,
            "program has no `kind Out` output buffer",
            "declare `kind Out @World (b: u in 0..255) {}` or `kind Out @World (n: u, w: u) {}`",
        ));
    };
    let decl = prog.kinds["Out"];
    let rows = &tables[kind_idx];
    let cols: Vec<&str> = decl.row.iter().map(|f| f.name.name.as_str()).collect();

    if cols.as_slice() == ["b"] {
        let mut out = Vec::with_capacity(rows.len());
        for row in rows {
            match row.as_slice() {
                [RowVal::U(v)] if *v <= 255 => out.push(*v as u8),
                [RowVal::U(v)] => {
                    return Err(Diag::new(
                        Code::E602,
                        decl.row[0].name.span,
                        format!("Out.b = {v} exceeds byte range 0..=255"),
                        "emit a u32 value in 0..=255",
                    ));
                }
                _ => {
                    return Err(Diag::new(
                        Code::E003,
                        decl.name.span,
                        "Out.b must have type `u`",
                        "declare `b: u in 0..255`",
                    ));
                }
            }
        }
        return Ok(out);
    }

    if cols.len() >= 2 && cols[0] == "n" {
        let max_bytes = (cols.len() - 1) * 4;
        let mut out = Vec::with_capacity(rows.len() * max_bytes);
        for row in rows {
            let Some(RowVal::U(n)) = row.first() else {
                return Err(Diag::new(
                    Code::E003,
                    decl.row[0].name.span,
                    "Out.n must have type `u`",
                    "declare `n: u` as the byte count column",
                ));
            };
            let n = *n as usize;
            if n > max_bytes {
                return Err(Diag::new(
                    Code::E602,
                    decl.row[0].name.span,
                    format!("Out.n = {n} exceeds packed word capacity {max_bytes}"),
                    "keep n <= 4 * word_columns",
                ));
            }
            let mut rem = n;
            for cell in &row[1..] {
                let RowVal::U(word) = cell else {
                    return Err(Diag::new(
                        Code::E003,
                        decl.name.span,
                        "Out word columns must have type `u`",
                        "declare packed word columns with type `u`",
                    ));
                };
                let take = rem.min(4);
                out.extend_from_slice(&word.to_le_bytes()[..take]);
                rem -= take;
                if rem == 0 {
                    break;
                }
            }
        }
        return Ok(out);
    }

    Err(Diag::new(
        Code::E003,
        decl.name.span,
        "unsupported `kind Out` schema",
        "use `(b: u in 0..255)` or `(n: u, w0: u, ...)`",
    ))
}

fn run_loft(source: &str) -> Res<Vec<u8>> {
    let mut next = 0u32;
    let module = loft_parse::parse(0, source, &mut next)?;
    for item in &module.items {
        if let Item::Use(import) = item {
            return Err(Diag::new(
                Code::E405,
                import.span,
                "module imports are disabled in offline WASI mode",
                "inline the needed declarations in this file",
            ));
        }
    }
    let mut modules = vec![module];
    infer::run(&mut modules)?;
    let prog = Prog::index(&modules)?;
    let mut types = vec![];
    check::check(&prog, &mut types)?;
    refine::check(&prog, &types, &[])?;

    let builds: Vec<&FnDecl> = modules
        .iter()
        .flat_map(|m| &m.items)
        .filter_map(|item| match item {
            Item::Build(f) => Some(f),
            Item::Use(_)
            | Item::Space(_)
            | Item::Struct(..)
            | Item::TypeAlias(..)
            | Item::Const(_)
            | Item::Fn(_)
            | Item::Kind(_)
            | Item::Scan(_)
            | Item::Schedule(_)
            | Item::Law(_)
            | Item::Kernel(_)
            | Item::Check(_)
            | Item::Camera(_)
            | Item::Target(_)
            | Item::World(..)
            | Item::Bake(_) => None,
        })
        .collect();

    if builds.is_empty() {
        return Err(Diag::new(
            Code::E003,
            Span::NONE,
            "program has no `build` block",
            "add a `build { ... }` block to execute at Stage 0",
        ));
    }

    let mut ev: Eval<f32> = Eval::new(&prog, &types, vec![vec![]; prog.kind_order.len()], &[]);
    for f in builds {
        ev.call_fn(f, vec![], f.name.span)?;
    }
    extract_out_bytes(&prog, &ev.tables)
}

fn main() -> ExitCode {
    let mut bytes = Vec::new();
    if let Err(err) = io::stdin().read_to_end(&mut bytes) {
        let _ = writeln!(io::stderr(), "io error reading stdin: {err}");
        return ExitCode::FAILURE;
    }
    let source = match String::from_utf8(bytes) {
        Ok(s) => s,
        Err(err) => {
            let _ = writeln!(io::stderr(), "invalid UTF-8 source: {err}");
            return ExitCode::FAILURE;
        }
    };
    match run_loft(&source) {
        Ok(out) => {
            let stdout = io::stdout();
            let mut lock = stdout.lock();
            if let Err(err) = lock.write_all(&out).and_then(|()| lock.flush()) {
                let _ = writeln!(io::stderr(), "io error writing stdout: {err}");
                return ExitCode::FAILURE;
            }
            ExitCode::SUCCESS
        }
        Err(diag) => {
            let mut sources = Sources::default();
            sources.add("<stdin>", source);
            let _ = writeln!(io::stderr(), "{}", diag.render(&sources));
            ExitCode::FAILURE
        }
    }
}
