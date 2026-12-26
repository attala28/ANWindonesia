//! ANWindonesia clean loader: GTA VI (`game_scarlett_master.exe` v1.0.2.1) text-database hook.
//!
//! Hooks the single call site (`+0x3758453`) of `fwTextDatabase::FindInBank` (`+0x04FFE10`).
//! Every localized string in the game (menus, settings, HUD, map, phone, missions, and subtitles)
//! resolves through this SwissTable lookup and reads a null-terminated UTF-8 string via
//! `CTextEntry::vtable[1](entry, variant, &out_buf) -> out_buf[+0x18]`.
//!
//! Adapted from `gta6-tr-yama` (MIT License, Copyright (c) 2026 gta6-tr-yama contributors).

use std::collections::{HashMap, HashSet};
use std::ffi::{CStr, c_void};
use std::fs::{self, OpenOptions};
use std::io::{BufWriter, Write};
use std::path::PathBuf;
use std::sync::atomic::{AtomicBool, AtomicPtr, AtomicU64, AtomicUsize, Ordering};
use std::sync::{Mutex, OnceLock};

use crate::patch::{self, Config};
use crate::win32::{
    FlushInstructionCache, GetCurrentProcess, GetModuleFileNameW, HMODULE, MEM_COMMIT, MEM_FREE,
    MEM_RESERVE, MEMORY_BASIC_INFORMATION, PAGE_EXECUTE_READWRITE, VirtualAlloc, VirtualProtect,
    VirtualQuery,
};

/// Verified RVAs in `game_scarlett_master.exe` v1.0.2.1 (ImageBase `0x140000000`).
const CALL_SITE_RVA: usize = 0x0375_8453;
const FIND_IN_BANK_RVA: usize = 0x004F_FE10;
const GET_BANK_RVA: usize = 0x004F_FEF0;
const OUT_CTOR_RVA: usize = 0x00C3_F620;

/// Expected bytes at `+0x3758453` (`call +0x04FFE10`) and first 16 bytes of `+0x04FFE10`.
const EXPECTED_CALL: [u8; 5] = [0xE8, 0xB8, 0x79, 0xDA, 0xFC];
const EXPECTED_FIND: [u8; 16] = [
    0x56, 0x48, 0x83, 0xEC, 0x20, 0x89, 0xC8, 0xF7,
    0xD0, 0xA9, 0xFF, 0xFF, 0x3F, 0x00, 0x0F, 0x84,
];

static IMAGE_BASE: AtomicUsize = AtomicUsize::new(0);
static HOOK_INSTALLED: AtomicBool = AtomicBool::new(false);
static DLL_HMODULE: AtomicUsize = AtomicUsize::new(0);
static STATE: OnceLock<PatchState> = OnceLock::new();

pub fn set_dll_module(h: HMODULE) {
    DLL_HMODULE.store(h as usize, Ordering::Release);
}

/// Translation data folder: `<folder containing the loader DLL>\ANWindonesia`.
fn data_dir() -> PathBuf {
    let h = DLL_HMODULE.load(Ordering::Acquire) as HMODULE;
    let mut buf = [0u16; 1024];
    let len = if !h.is_null() {
        // SAFETY: `buf` is valid writable memory of `buf.len()` UTF-16 code units.
        unsafe { GetModuleFileNameW(h, buf.as_mut_ptr(), buf.len() as u32) as usize }
    } else {
        0
    };
    if len > 0 && len < buf.len() {
        let dll_path = PathBuf::from(String::from_utf16_lossy(&buf[..len]));
        if let Some(parent) = dll_path.parent() {
            return parent.join(patch::DATA_DIR_NAME);
        }
    }
    PathBuf::from(patch::DATA_DIR_NAME)
}

#[repr(C)]
struct ProxyVtable {
    slot0: unsafe extern "system" fn(*const ProxyTextEntry, u64) -> u64,
    slot1_get_text: unsafe extern "system" fn(*const ProxyTextEntry, u8, *mut u8) -> u8,
    slot2: unsafe extern "system" fn(*const ProxyTextEntry) -> u64,
    slot3: unsafe extern "system" fn(*const ProxyTextEntry) -> u64,
    slot4: unsafe extern "system" fn(*const ProxyTextEntry) -> u64,
    slot5: unsafe extern "system" fn(*const ProxyTextEntry) -> u64,
    slot6: unsafe extern "system" fn(*const ProxyTextEntry, u64, u64, u64) -> u64,
    slot7: unsafe extern "system" fn(*const ProxyTextEntry, u64, u64, u64) -> u64,
}

#[repr(C)]
struct ProxyTextEntry {
    vtable: *const ProxyVtable,
    orig: AtomicPtr<c_void>,
    tr_ptr: *const u8,
}

// SAFETY: `vtable` points to a static Sync table, `orig` is atomic, and `tr_ptr` points into
// `PatchState::_arena` which is immutable for the entire process lifetime inside `OnceLock`.
unsafe impl Send for ProxyTextEntry {}
unsafe impl Sync for ProxyTextEntry {}

static PROXY_VTABLE: ProxyVtable = ProxyVtable {
    slot0: proxy_slot0,
    slot1_get_text: proxy_slot1_get_text,
    slot2: proxy_slot2,
    slot3: proxy_slot3,
    slot4: proxy_slot4,
    slot5: proxy_slot5,
    slot6: proxy_slot6,
    slot7: proxy_slot7,
};

unsafe fn orig_vtable_fn(orig: *const c_void, slot: usize) -> usize {
    // SAFETY: `orig` is a valid C++ object with a vtable pointer at offset 0.
    unsafe {
        let vt = *(orig as *const *const usize);
        *vt.add(slot)
    }
}

unsafe extern "system" fn proxy_slot0(this: *const ProxyTextEntry, a1: u64) -> u64 {
    unsafe {
        let orig = (*this).orig.load(Ordering::Acquire);
        if orig.is_null() {
            return 0;
        }
        let f: unsafe extern "system" fn(*const c_void, u64) -> u64 =
            std::mem::transmute(orig_vtable_fn(orig, 0));
        f(orig, a1)
    }
}

unsafe extern "system" fn proxy_slot1_get_text(
    this: *const ProxyTextEntry,
    variant: u8,
    out_buf: *mut u8,
) -> u8 {
    unsafe {
        let orig = (*this).orig.load(Ordering::Acquire);
        if orig.is_null() || out_buf.is_null() {
            return 0;
        }
        let f: unsafe extern "system" fn(*const c_void, u8, *mut u8) -> u8 =
            std::mem::transmute(orig_vtable_fn(orig, 1));
        let ok = f(orig, variant, out_buf);
        if ok != 0 && !(*this).tr_ptr.is_null() {
            // Both `0x0C3F3E0` and `0x375D280` read the null-terminated UTF-8 string at `out_buf + 0x18`.
            *(out_buf.add(0x18) as *mut *const u8) = (*this).tr_ptr;
        }
        ok
    }
}

unsafe extern "system" fn proxy_slot2(this: *const ProxyTextEntry) -> u64 {
    unsafe {
        let orig = (*this).orig.load(Ordering::Acquire);
        if orig.is_null() {
            return 0;
        }
        let f: unsafe extern "system" fn(*const c_void) -> u64 =
            std::mem::transmute(orig_vtable_fn(orig, 2));
        f(orig)
    }
}

unsafe extern "system" fn proxy_slot3(this: *const ProxyTextEntry) -> u64 {
    unsafe {
        let orig = (*this).orig.load(Ordering::Acquire);
        if orig.is_null() {
            return 0;
        }
        let f: unsafe extern "system" fn(*const c_void) -> u64 =
            std::mem::transmute(orig_vtable_fn(orig, 3));
        f(orig)
    }
}

unsafe extern "system" fn proxy_slot4(this: *const ProxyTextEntry) -> u64 {
    unsafe {
        let orig = (*this).orig.load(Ordering::Acquire);
        if orig.is_null() {
            return 0;
        }
        let f: unsafe extern "system" fn(*const c_void) -> u64 =
            std::mem::transmute(orig_vtable_fn(orig, 4));
        f(orig)
    }
}

unsafe extern "system" fn proxy_slot5(this: *const ProxyTextEntry) -> u64 {
    unsafe {
        let orig = (*this).orig.load(Ordering::Acquire);
        if orig.is_null() {
            return 0;
        }
        let f: unsafe extern "system" fn(*const c_void) -> u64 =
            std::mem::transmute(orig_vtable_fn(orig, 5));
        f(orig)
    }
}

unsafe extern "system" fn proxy_slot6(
    this: *const ProxyTextEntry,
    a1: u64,
    a2: u64,
    a3: u64,
) -> u64 {
    unsafe {
        let orig = (*this).orig.load(Ordering::Acquire);
        if orig.is_null() {
            return 0;
        }
        let f: unsafe extern "system" fn(*const c_void, u64, u64, u64) -> u64 =
            std::mem::transmute(orig_vtable_fn(orig, 6));
        f(orig, a1, a2, a3)
    }
}

unsafe extern "system" fn proxy_slot7(
    this: *const ProxyTextEntry,
    a1: u64,
    a2: u64,
    a3: u64,
) -> u64 {
    unsafe {
        let orig = (*this).orig.load(Ordering::Acquire);
        if orig.is_null() {
            return 0;
        }
        let f: unsafe extern "system" fn(*const c_void, u64, u64, u64) -> u64 =
            std::mem::transmute(orig_vtable_fn(orig, 7));
        f(orig, a1, a2, a3)
    }
}

struct DumpState {
    dumped_hashes: HashSet<u32>,
    dumped_banks: HashSet<u32>,
    dump_path: PathBuf,
}

struct PatchState {
    dir: PathBuf,
    cfg: Config,
    /// Single contiguous null-terminated UTF-8 arena backing every `ProxyTextEntry::tr_ptr`.
    _arena: Box<[u8]>,
    /// Single contiguous pinned slice of proxy entries (stable addresses for process lifetime).
    entries: Box<[ProxyTextEntry]>,
    /// `u32 hash -> index into entries`.
    index: HashMap<u32, u32>,
    hits: AtomicU64,
    dump: Option<Mutex<DumpState>>,
}

impl PatchState {
    fn load() -> Self {
        let dir = data_dir();
        let cfg = Config::load_or_default(&dir);
        let (arena_vec, offsets, file_count) = if cfg.enabled {
            patch::load_all_tsv_arena(&dir)
        } else {
            (Vec::new(), HashMap::new(), 0)
        };

        // Pin arena before deriving raw `tr_ptr` pointers into it.
        let arena: Box<[u8]> = arena_vec.into_boxed_slice();
        let arena_base = arena.as_ptr();
        let mut entries_vec = Vec::with_capacity(offsets.len());
        let mut index = HashMap::with_capacity(offsets.len());
        for (hash, off) in offsets {
            let slot = entries_vec.len() as u32;
            // SAFETY: `off` was produced as a valid byte offset inside `arena` pointing to a NUL-terminated UTF-8 string.
            let tr_ptr = unsafe { arena_base.add(off as usize) };
            entries_vec.push(ProxyTextEntry {
                vtable: &PROXY_VTABLE,
                orig: AtomicPtr::new(std::ptr::null_mut()),
                tr_ptr,
            });
            index.insert(hash, slot);
        }
        let entries = entries_vec.into_boxed_slice();

        let dump = if cfg.dump_en || cfg.dump_banks {
            let _ = fs::create_dir_all(&dir);
            let dump_path = dir.join(patch::DUMP_FILE_NAME);
            let mut dumped_hashes = HashSet::new();
            if let Ok(existing) = fs::read_to_string(&dump_path) {
                for line in existing.lines() {
                    if let Some(h) = line.split('\t').next().and_then(patch::parse_hash_or_label) {
                        dumped_hashes.insert(h);
                    }
                }
            }
            Some(Mutex::new(DumpState {
                dumped_hashes,
                dumped_banks: HashSet::new(),
                dump_path,
            }))
        } else {
            None
        };

        patch::append_log(
            &dir,
            cfg.log_enabled,
            &format!(
                "[ANWindonesia v{}] active | dir={} | enabled={} | files={} | entries={} | dump_en={} | dump_banks={}",
                patch::LOADER_VERSION,
                dir.display(),
                cfg.enabled,
                file_count,
                entries.len(),
                cfg.dump_en,
                cfg.dump_banks
            ),
        );

        Self {
            dir,
            cfg,
            _arena: arena,
            entries,
            index,
            hits: AtomicU64::new(0),
            dump,
        }
    }
}

/// Inspects a newly loaded module from `LdrRegisterDllNotification`.
/// If it matches `game_scarlett_master.exe` v1.0.2.1, patches `+0x3758453` before title code runs.
pub unsafe fn try_install_on_module(base: usize, image_size: usize) -> bool {
    if HOOK_INSTALLED.load(Ordering::Acquire) {
        return false;
    }
    if image_size < CALL_SITE_RVA + EXPECTED_CALL.len()
        || image_size < FIND_IN_BANK_RVA + EXPECTED_FIND.len()
    {
        return false;
    }
    let call_addr = base + CALL_SITE_RVA;
    let find_addr = base + FIND_IN_BANK_RVA;
    // SAFETY: bounds checked against `image_size`.
    let call_bytes = unsafe { std::slice::from_raw_parts(call_addr as *const u8, EXPECTED_CALL.len()) };
    let find_bytes = unsafe { std::slice::from_raw_parts(find_addr as *const u8, EXPECTED_FIND.len()) };
    if call_bytes != EXPECTED_CALL || find_bytes != EXPECTED_FIND {
        let dir = data_dir();
        patch::append_log(
            &dir,
            true,
            &format!(
                "[ANWindonesia] skipped large module base={base:#x} size={image_size:#x} (bytes differ)"
            ),
        );
        return false;
    }

    let Some(trampoline) = alloc_near(call_addr) else {
        patch::append_log(&data_dir(), true, "[ANWindonesia] ERROR: alloc_near failed");
        return false;
    };
    let Ok(rel) = i32::try_from(trampoline as i64 - (call_addr as i64 + 5)) else {
        patch::append_log(&data_dir(), true, "[ANWindonesia] ERROR: trampoline out of rel32 range");
        return false;
    };

    IMAGE_BASE.store(base, Ordering::Release);

    // 12-byte absolute jump stub: `mov rax, hook_find_in_bank; jmp rax`.
    let target = hook_find_in_bank as *const () as usize as u64;
    let mut stub = [0u8; 12];
    stub[0] = 0x48;
    stub[1] = 0xB8;
    stub[2..10].copy_from_slice(&target.to_le_bytes());
    stub[10] = 0xFF;
    stub[11] = 0xE0;

    let mut patch_bytes = [0u8; 5];
    patch_bytes[0] = 0xE8;
    patch_bytes[1..5].copy_from_slice(&rel.to_le_bytes());

    unsafe {
        std::ptr::copy_nonoverlapping(stub.as_ptr(), trampoline as *mut u8, stub.len());
        FlushInstructionCache(GetCurrentProcess(), trampoline as *const c_void, stub.len());
        let mut old = 0u32;
        if VirtualProtect(
            call_addr as *const c_void,
            patch_bytes.len(),
            PAGE_EXECUTE_READWRITE,
            &mut old,
        ) == 0
        {
            return false;
        }
        std::ptr::copy_nonoverlapping(patch_bytes.as_ptr(), call_addr as *mut u8, patch_bytes.len());
        VirtualProtect(call_addr as *const c_void, patch_bytes.len(), old, &mut old);
        FlushInstructionCache(GetCurrentProcess(), call_addr as *const c_void, patch_bytes.len());
    }

    HOOK_INSTALLED.store(true, Ordering::Release);
    patch::append_log(
        &data_dir(),
        true,
        &format!(
            "[ANWindonesia] hook installed | base={base:#x} size={image_size:#x} call_site=+{CALL_SITE_RVA:#x} trampoline={trampoline:#x}"
        ),
    );
    true
}

/// Allocates one RWX page within `±1.9 GiB` of `target` so a 5-byte `call rel32` reaches it.
fn alloc_near(target: usize) -> Option<usize> {
    const GRANULARITY: usize = 0x1_0000; // 64 KiB
    const MAX_DIST: usize = 0x7800_0000; // ~1.875 GiB

    let min_addr = target.saturating_sub(MAX_DIST).max(0x1000_0000);
    let max_addr = target.saturating_add(MAX_DIST);

    // Scan upward from `target`, then downward from `target`.
    let mut addr = (target + GRANULARITY) & !(GRANULARITY - 1);
    while addr < max_addr {
        let mut mbi = MEMORY_BASIC_INFORMATION::default();
        let ret = unsafe {
            VirtualQuery(
                addr as *const c_void,
                &mut mbi,
                std::mem::size_of::<MEMORY_BASIC_INFORMATION>(),
            )
        };
        if ret == 0 {
            break;
        }
        if mbi.State == MEM_FREE {
            let candidate = (mbi.BaseAddress as usize + GRANULARITY - 1) & !(GRANULARITY - 1);
            if candidate < max_addr {
                let p = unsafe {
                    VirtualAlloc(
                        candidate as *const c_void,
                        0x1000,
                        MEM_COMMIT | MEM_RESERVE,
                        PAGE_EXECUTE_READWRITE,
                    )
                };
                if !p.is_null() {
                    return Some(p as usize);
                }
            }
        }
        let next = (mbi.BaseAddress as usize).saturating_add(mbi.RegionSize.max(GRANULARITY));
        if next <= addr {
            break;
        }
        addr = next;
    }

    let mut addr = target.saturating_sub(GRANULARITY) & !(GRANULARITY - 1);
    while addr > min_addr {
        let mut mbi = MEMORY_BASIC_INFORMATION::default();
        let ret = unsafe {
            VirtualQuery(
                addr as *const c_void,
                &mut mbi,
                std::mem::size_of::<MEMORY_BASIC_INFORMATION>(),
            )
        };
        if ret == 0 {
            break;
        }
        if mbi.State == MEM_FREE {
            let p = unsafe {
                VirtualAlloc(
                    addr as *const c_void,
                    0x1000,
                    MEM_COMMIT | MEM_RESERVE,
                    PAGE_EXECUTE_READWRITE,
                )
            };
            if !p.is_null() {
                return Some(p as usize);
            }
        }
        let base_a = mbi.BaseAddress as usize;
        if base_a <= min_addr + GRANULARITY {
            break;
        }
        addr = (base_a - GRANULARITY) & !(GRANULARITY - 1);
    }
    None
}

/// Safely reads the original English UTF-8 string of a `CTextEntry*` using its own `vtable[1]`.
unsafe fn read_entry_english(base: usize, entry: *const c_void) -> Option<String> {
    if entry.is_null() {
        return None;
    }
    unsafe {
        let fn_out_ctor: unsafe extern "system" fn(*mut u8) =
            std::mem::transmute(base + OUT_CTOR_RVA);
        let mut out_buf = [0u8; 64];
        fn_out_ctor(out_buf.as_mut_ptr());
        let f: unsafe extern "system" fn(*const c_void, u8, *mut u8) -> u8 =
            std::mem::transmute(orig_vtable_fn(entry, 1));
        if f(entry, 0, out_buf.as_mut_ptr()) == 0 {
            return None;
        }
        let ptr = *(out_buf.as_ptr().add(0x18) as *const *const i8);
        if ptr.is_null() {
            return None;
        }
        CStr::from_ptr(ptr).to_str().ok().map(str::to_owned)
    }
}

/// Walks a loaded SwissTable bank (`bank_slot`) and appends all unseen `HASH \t ENGLISH` entries.
/// Called while GTA VI already holds its text-database mutex (`0xAB444B8`).
unsafe fn dump_entire_bank(base: usize, bank_slot: u32, ds: &mut DumpState) -> usize {
    let fn_get_bank: unsafe extern "system" fn(u32) -> *const u8 =
        unsafe { std::mem::transmute(base + GET_BANK_RVA) };
    let bank_ptr = unsafe { fn_get_bank(bank_slot) };
    if bank_ptr.is_null() {
        return 0;
    }
    let group_count = unsafe { *(bank_ptr as *const u32) as usize };
    let groups_ptr = unsafe { *(bank_ptr.add(8) as *const *const u8) };
    if group_count == 0 || group_count > 1_000_000 || groups_ptr.is_null() {
        return 0;
    }

    let Ok(file) = OpenOptions::new().create(true).append(true).open(&ds.dump_path) else {
        return 0;
    };
    let mut writer = BufWriter::new(file);
    let mut added = 0usize;

    for g in 0..group_count {
        let group = unsafe { groups_ptr.add(g * 0x110) };
        for s in 0..16usize {
            let ctrl = unsafe { *group.add(s) };
            // High bit 0 => occupied SwissTable slot; ctrl == (hash & 0x7F).
            if (ctrl & 0x80) != 0 {
                continue;
            }
            let slot_ptr = unsafe { group.add(0x10 + s * 16) };
            let hash = unsafe { *(slot_ptr as *const u32) };
            if ((hash as u8) & 0x7F) != ctrl {
                continue;
            }
            if ds.dumped_hashes.contains(&hash) {
                continue;
            }
            let entry_ptr = unsafe { *(slot_ptr.add(8) as *const *const c_void) };
            if entry_ptr.is_null() {
                continue;
            }
            if let Some(en) = unsafe { read_entry_english(base, entry_ptr) } {
                if !en.is_empty() {
                    let _ = writeln!(writer, "{hash:08x}\t{}\t", patch::escape_tsv(&en));
                    ds.dumped_hashes.insert(hash);
                    added += 1;
                }
            }
        }
    }
    let _ = writer.flush();
    added
}

/// Replacement for `fwTextDatabase::FindInBank(bank_slot: u32, hash: u32) -> *const CTextEntry`.
unsafe extern "system" fn hook_find_in_bank(bank_slot: u32, hash: u32) -> *const c_void {
    let base = IMAGE_BASE.load(Ordering::Acquire);
    if base == 0 {
        return std::ptr::null();
    }
    let orig_fn: unsafe extern "system" fn(u32, u32) -> *const c_void =
        unsafe { std::mem::transmute(base + FIND_IN_BANK_RVA) };
    let orig = unsafe { orig_fn(bank_slot, hash) };
    if orig.is_null() {
        return std::ptr::null();
    }

    let state = STATE.get_or_init(PatchState::load);

    // Optional author dump mode (`dump_banks=1` / `dump_en=1` in `ANWindonesia.ini`).
    if let Some(dump_lock) = &state.dump {
        if let Ok(mut ds) = dump_lock.try_lock() {
            if state.cfg.dump_banks && ds.dumped_banks.insert(bank_slot) {
                let added = unsafe { dump_entire_bank(base, bank_slot, &mut ds) };
                if added > 0 {
                    patch::append_log(
                        &state.dir,
                        state.cfg.log_enabled,
                        &format!(
                            "[ANWindonesia] dumped bank slot={bank_slot:#x} new_strings={added} total={}",
                            ds.dumped_hashes.len()
                        ),
                    );
                }
            } else if state.cfg.dump_en && !ds.dumped_hashes.contains(&hash) {
                if let Some(en) = unsafe { read_entry_english(base, orig) } {
                    if !en.is_empty() {
                        if let Ok(mut f) = OpenOptions::new()
                            .create(true)
                            .append(true)
                            .open(&ds.dump_path)
                        {
                            let _ = writeln!(f, "{hash:08x}\t{}\t", patch::escape_tsv(&en));
                            ds.dumped_hashes.insert(hash);
                        }
                    }
                }
            }
        }
    }

    if !state.cfg.enabled {
        return orig;
    }

    if let Some(&slot) = state.index.get(&hash) {
        let proxy = &state.entries[slot as usize];
        proxy.orig.store(orig as *mut c_void, Ordering::Release);
        let hits = state.hits.fetch_add(1, Ordering::Relaxed) + 1;
        if hits == 1 {
            patch::append_log(
                &state.dir,
                state.cfg.log_enabled,
                &format!("[ANWindonesia] first Indonesian translation served (hash={hash:08x})"),
            );
        }
        return (proxy as *const ProxyTextEntry).cast::<c_void>();
    }

    orig
}
