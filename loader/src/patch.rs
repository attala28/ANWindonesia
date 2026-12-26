//! Configuration, offline `.tsv` dictionary loader, and hashing helpers for the
//! ANWindonesia clean loader (v1.2.1).
//!
//! Adapted from `gta6-tr-yama` (MIT License, Copyright (c) 2026 gta6-tr-yama
//! contributors) for the ANWindonesia Indonesian localization data format.

use std::collections::HashMap;
use std::ffi::CString;
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};

pub const DATA_DIR_NAME: &str = "ANWindonesia";
pub const CONFIG_FILE_NAME: &str = "ANWindonesia.ini";
pub const LOG_FILE_NAME: &str = "ANWindonesia.log";
pub const DUMP_FILE_NAME: &str = "dump_en.tsv";
pub const LOADER_VERSION: &str = env!("CARGO_PKG_VERSION");

#[derive(Debug, Clone)]
pub struct Config {
    pub enabled: bool,
    pub dump_en: bool,
    pub dump_banks: bool,
    pub log_enabled: bool,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            enabled: true,
            dump_en: false,
            dump_banks: false,
            log_enabled: true,
        }
    }
}

impl Config {
    pub fn parse(text: &str) -> Self {
        let mut cfg = Self::default();
        for raw in text.lines() {
            let line = raw.trim().trim_start_matches('\u{FEFF}');
            if line.is_empty()
                || line.starts_with('#')
                || line.starts_with(';')
                || line.starts_with('[')
            {
                continue;
            }
            let Some((k, v)) = line.split_once('=') else {
                continue;
            };
            let key = k.trim().to_ascii_lowercase();
            let val = v
                .split(['#', ';'])
                .next()
                .unwrap_or("")
                .trim()
                .to_ascii_lowercase();
            let b = matches!(
                val.as_str(),
                "1" | "true" | "yes" | "on" | "ya" | "aktif"
            );
            match key.as_str() {
                "enabled" | "aktif" => cfg.enabled = b,
                "dump_en" => cfg.dump_en = b,
                "dump_banks" | "banka_dokumu" => cfg.dump_banks = b,
                "log" | "log_enabled" => cfg.log_enabled = b,
                _ => {}
            }
        }
        cfg
    }

    pub fn load_or_default(dir: &Path) -> Self {
        let path = dir.join(CONFIG_FILE_NAME);
        match fs::read_to_string(&path) {
            Ok(text) => Self::parse(&text),
            Err(_) => Self::default(),
        }
    }
}

/// RAGE Jenkins one-at-a-time hash (ASCII lowercased), matching GTA label hashing.
/// Kept for tests and for label-keyed rows in TSV files.
pub fn joaat(key: &str) -> u32 {
    let mut hash: u32 = 0;
    for b in key.bytes() {
        let b = b.to_ascii_lowercase();
        hash = hash.wrapping_add(u32::from(b));
        hash = hash.wrapping_add(hash << 10);
        hash ^= hash >> 6;
    }
    hash = hash.wrapping_add(hash << 3);
    hash ^= hash >> 11;
    hash = hash.wrapping_add(hash << 15);
    hash
}

/// Parses a hex hash (`1a2b3c4d` or `0x1a2b3c4d`), or hashes a text label via `joaat`.
pub fn parse_hash_or_label(raw: &str) -> Option<u32> {
    let s = raw.trim().trim_start_matches('\u{FEFF}');
    if s.is_empty() {
        return None;
    }
    if let Some(hex) = s.strip_prefix("0x").or_else(|| s.strip_prefix("0X")) {
        return u32::from_str_radix(hex, 16).ok();
    }
    if s.len() == 8 && s.bytes().all(|b| b.is_ascii_hexdigit()) {
        return u32::from_str_radix(s, 16).ok();
    }
    Some(joaat(s))
}

/// Escapes a translation for a single TSV line. Inverse of `unescape_tsv`.
pub fn escape_tsv(s: &str) -> String {
    s.replace('\\', "\\\\")
        .replace('\t', "\\t")
        .replace('\r', "")
        .replace('\n', "\\n")
}

pub fn unescape_tsv(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    let mut chars = s.chars();
    while let Some(c) = chars.next() {
        if c == '\\' {
            match chars.next() {
                Some('t') => out.push('\t'),
                Some('n') => out.push('\n'),
                Some('\\') => out.push('\\'),
                Some(other) => {
                    out.push('\\');
                    out.push(other);
                }
                None => out.push('\\'),
            }
        } else {
            out.push(c);
        }
    }
    out
}

/// Loads a single `.tsv` translation file into `out`.
///
/// Supported row formats:
/// - `HASH \t INDONESIAN` (2 columns)
/// - `HASH \t ENGLISH \t INDONESIAN` (3 columns; empty 3rd column is skipped)
#[allow(dead_code)]
pub fn load_tsv_str(text: &str, out: &mut HashMap<u32, CString>) -> usize {
    let mut count = 0usize;
    for raw in text.lines() {
        let line = raw.trim_start_matches('\u{FEFF}');
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let cols: Vec<&str> = line.split('\t').collect();
        let (key_col, tr_col) = match cols.as_slice() {
            [k, tr] => (*k, *tr),
            [k, _en, tr, ..] => (*k, *tr),
            _ => continue,
        };
        let tr_trimmed = tr_col.trim_end_matches('\r');
        if tr_trimmed.is_empty() {
            continue;
        }
        let Some(hash) = parse_hash_or_label(key_col) else {
            continue;
        };
        let mut tr = unescape_tsv(tr_trimmed);
        // Strip embedded NULs if any so CString creation never fails.
        if tr.contains('\0') {
            tr = tr.replace('\0', "");
        }
        if let Ok(cstr) = CString::new(tr) {
            out.insert(hash, cstr);
            count += 1;
        }
    }
    count
}

/// Loads every `.tsv` file inside `dir` (sorted deterministically by filename) into a single
/// contiguous null-terminated UTF-8 byte arena (`bytes`) plus a `hash -> byte_offset` map.
/// Avoids per-entry heap allocations when scaling to 500k+ game strings.
pub fn load_all_tsv_arena(dir: &Path) -> (Vec<u8>, HashMap<u32, u32>, usize) {
    let mut bytes: Vec<u8> = Vec::new();
    let mut offsets: HashMap<u32, u32> = HashMap::new();
    let mut files: Vec<PathBuf> = match fs::read_dir(dir) {
        Ok(rd) => rd
            .filter_map(|e| e.ok().map(|e| e.path()))
            .filter(|p| {
                p.is_file()
                    && p.extension().is_some_and(|e| e.eq_ignore_ascii_case("tsv"))
                    && !p
                        .file_name()
                        .and_then(|n| n.to_str())
                        .is_some_and(|n| n.eq_ignore_ascii_case(DUMP_FILE_NAME))
            })
            .collect(),
        Err(_) => return (bytes, offsets, 0),
    };
    files.sort();
    let total_size: u64 = files
        .iter()
        .filter_map(|p| fs::metadata(p).ok().map(|m| m.len()))
        .sum();
    bytes.reserve((total_size as usize).min(64 * 1024 * 1024));
    offsets.reserve((total_size as usize / 48).min(700_000));

    let mut loaded_files = 0usize;
    for path in files {
        let Ok(text) = fs::read_to_string(&path) else {
            continue;
        };
        let mut added = 0usize;
        for raw in text.lines() {
            let line = raw.trim_start_matches('\u{FEFF}');
            if line.is_empty() || line.starts_with('#') {
                continue;
            }
            let mut cols = line.split('\t');
            let Some(k) = cols.next() else { continue };
            let Some(c2) = cols.next() else { continue };
            let tr_col = match cols.next() {
                Some(c3) => c3,
                None => c2,
            };
            let tr_trimmed = tr_col.trim_end_matches('\r');
            if tr_trimmed.is_empty() {
                continue;
            }
            let Some(hash) = parse_hash_or_label(k) else {
                continue;
            };
            let mut tr = unescape_tsv(tr_trimmed);
            if tr.contains('\0') {
                tr = tr.replace('\0', "");
            }
            let Ok(off) = u32::try_from(bytes.len()) else {
                break;
            };
            bytes.extend_from_slice(tr.as_bytes());
            bytes.push(0);
            offsets.insert(hash, off);
            added += 1;
        }
        if added > 0 {
            loaded_files += 1;
        }
    }
    bytes.shrink_to_fit();
    (bytes, offsets, loaded_files)
}

pub fn append_log(dir: &Path, enabled: bool, msg: &str) {
    if !enabled {
        return;
    }
    let _ = fs::create_dir_all(dir);
    if let Ok(mut f) = fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open(dir.join(LOG_FILE_NAME))
    {
        let _ = writeln!(f, "{msg}");
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_ini_flags() {
        let cfg = Config::parse(
            "\u{FEFF}# comment\n[ANWindonesia]\nenabled = 1\nlog = 0 ; quiet\ndump_banks = true\n",
        );
        assert!(cfg.enabled);
        assert!(!cfg.log_enabled);
        assert!(cfg.dump_banks);
        assert!(!cfg.dump_en);
    }

    #[test]
    fn loads_two_and_three_column_tsv() {
        let data = "\u{FEFF}# header\n\
            0x1234abcd\tHalo\\nBaris 2 \\\\ tab\\there\n\
            deadbeef\tStart Game\tMulai Game\n\
            cafebabe\tUntranslated line\t\n\
            PAUSE_MENU\tJeda\n";
        let mut map = HashMap::new();
        let n = load_tsv_str(data, &mut map);
        assert_eq!(n, 3);
        assert_eq!(
            map.get(&0x1234_ABCD).unwrap().to_str().unwrap(),
            "Halo\nBaris 2 \\ tab\there"
        );
        assert_eq!(map.get(&0xDEAD_BEEF).unwrap().to_str().unwrap(), "Mulai Game");
        assert!(!map.contains_key(&0xCAFE_BABE));
        assert_eq!(map.get(&joaat("PAUSE_MENU")).unwrap().to_str().unwrap(), "Jeda");
    }

    #[test]
    fn joaat_matches_standard_rage_hash() {
        // Known standard RAGE joaat test vector: joaat("adder") == 0xB779A091.
        assert_eq!(joaat("adder"), 0xB779_A091);
        assert_eq!(joaat("ADDER"), 0xB779_A091);
    }

    #[test]
    fn arena_loader_packs_nul_terminated_strings() {
        let dir = std::env::temp_dir().join("anwindonesia_arena_test");
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        fs::write(
            dir.join("01_test.tsv"),
            "\u{FEFF}01020304\tHalo dunia\n05060708\tStart Game\tMulai Game\n",
        )
        .unwrap();
        let (bytes, offsets, files) = load_all_tsv_arena(&dir);
        let _ = fs::remove_dir_all(&dir);
        assert_eq!(files, 1);
        assert_eq!(offsets.len(), 2);
        let read_cstr = |h: u32| -> String {
            let off = offsets[&h] as usize;
            let end = bytes[off..].iter().position(|&b| b == 0).unwrap();
            String::from_utf8(bytes[off..off + end].to_vec()).unwrap()
        };
        assert_eq!(read_cstr(0x0102_0304), "Halo dunia");
        assert_eq!(read_cstr(0x0506_0708), "Mulai Game");
    }

    #[test]
    fn loads_repo_release_pack_cleanly() {
        let dir = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("..")
            .join("release")
            .join("ANWindonesia");
        if !dir.exists() {
            return;
        }
        let t0 = std::time::Instant::now();
        let (bytes, offsets, files) = load_all_tsv_arena(&dir);
        let elapsed_ms = t0.elapsed().as_millis();
        assert!(files >= 6, "expected >=6 tsv parts, got {files}");
        // 575,000 container entries minus 16 entries whose source text is empty
        // (empty lines are skipped so the game keeps its original empty string).
        assert_eq!(offsets.len(), 574_984, "expected 574984 hashes, got {}", offsets.len());
        assert!(bytes.len() > 20_000_000);
        eprintln!(
            "Loaded {} files, {} entries ({:.2} MB arena) in {} ms",
            files,
            offsets.len(),
            bytes.len() as f64 / (1024.0 * 1024.0),
            elapsed_ms
        );
    }
}
