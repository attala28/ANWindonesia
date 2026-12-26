use std::env;
use std::fs;
use std::io::Write;
use std::path::PathBuf;

fn main() {
    println!("cargo:rerun-if-changed=winmm_exports.txt");
    println!("cargo:rerun-if-changed=build.rs");

    let manifest_dir = PathBuf::from(env::var("CARGO_MANIFEST_DIR").unwrap());
    let out_dir = PathBuf::from(env::var("OUT_DIR").unwrap());
    let raw = fs::read_to_string(manifest_dir.join("winmm_exports.txt"))
        .expect("winmm_exports.txt missing");

    let mut exports: Vec<(u32, String)> = Vec::new();
    for line in raw.lines() {
        let line = line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let mut parts = line.split_whitespace();
        let ord: u32 = parts.next().unwrap().parse().expect("invalid ordinal");
        let name = parts.next().unwrap().to_owned();
        exports.push((ord, name));
    }

    // 1) Generate winmm.def exporting all 180 standard Windows x64 winmm.dll symbols.
    let def_path = out_dir.join("winmm.def");
    {
        let mut f = fs::File::create(&def_path).unwrap();
        writeln!(f, "LIBRARY winmm").unwrap();
        writeln!(f, "EXPORTS").unwrap();
        for (idx, (ord, name)) in exports.iter().enumerate() {
            writeln!(f, "    {name}=__winmm_thunk_{idx} @{ord}").unwrap();
        }
    }

    // 2) Generate Rust file with the export name table + x64 lazy-forwarding thunks.
    let gen_path = out_dir.join("winmm_proxy_gen.rs");
    {
        let mut f = fs::File::create(&gen_path).unwrap();
        writeln!(f, "pub const WINMM_EXPORT_COUNT: usize = {};", exports.len()).unwrap();
        writeln!(f, "pub static WINMM_EXPORT_NAMES: [&[u8]; WINMM_EXPORT_COUNT] = [").unwrap();
        for (_, name) in &exports {
            writeln!(f, "    b\"{name}\\0\",").unwrap();
        }
        writeln!(f, "];").unwrap();

        writeln!(
            f,
            "#[unsafe(no_mangle)]\npub static mut WINMM_PROCS: [usize; WINMM_EXPORT_COUNT] = [0; WINMM_EXPORT_COUNT];"
        )
        .unwrap();

        writeln!(f, "#[cfg(all(windows, target_arch = \"x86_64\"))]").unwrap();
        writeln!(f, "core::arch::global_asm!(").unwrap();
        writeln!(f, "    \".text\",").unwrap();
        for idx in 0..exports.len() {
            let offset = idx * 8;
            writeln!(f, "    \".globl __winmm_thunk_{idx}\",").unwrap();
            writeln!(f, "    \"__winmm_thunk_{idx}:\",").unwrap();
            writeln!(f, "    \"    lea rax, [rip + WINMM_PROCS]\",").unwrap();
            writeln!(f, "    \"    mov rax, qword ptr [rax + {offset}]\",").unwrap();
            writeln!(f, "    \"    test rax, rax\",").unwrap();
            writeln!(f, "    \"    jz 1f\",").unwrap();
            writeln!(f, "    \"    jmp rax\",").unwrap();
            writeln!(f, "    \"1:\",").unwrap();
            writeln!(f, "    \"    push rcx\",").unwrap();
            writeln!(f, "    \"    push rdx\",").unwrap();
            writeln!(f, "    \"    push r8\",").unwrap();
            writeln!(f, "    \"    push r9\",").unwrap();
            writeln!(f, "    \"    sub rsp, 0x28\",").unwrap();
            writeln!(f, "    \"    call winmm_ensure_loaded\",").unwrap();
            writeln!(f, "    \"    add rsp, 0x28\",").unwrap();
            writeln!(f, "    \"    pop r9\",").unwrap();
            writeln!(f, "    \"    pop r8\",").unwrap();
            writeln!(f, "    \"    pop rdx\",").unwrap();
            writeln!(f, "    \"    pop rcx\",").unwrap();
            writeln!(f, "    \"    lea rax, [rip + WINMM_PROCS]\",").unwrap();
            writeln!(f, "    \"    mov rax, qword ptr [rax + {offset}]\",").unwrap();
            writeln!(f, "    \"    test rax, rax\",").unwrap();
            writeln!(f, "    \"    jz 2f\",").unwrap();
            writeln!(f, "    \"    jmp rax\",").unwrap();
            writeln!(f, "    \"2:\",").unwrap();
            writeln!(f, "    \"    xor eax, eax\",").unwrap();
            writeln!(f, "    \"    ret\",").unwrap();
        }
        writeln!(f, ");").unwrap();
    }

    if env::var("CARGO_CFG_TARGET_OS").as_deref() == Ok("windows") {
        println!("cargo:rustc-cdylib-link-arg=/DEF:{}", def_path.display());
    }
}
