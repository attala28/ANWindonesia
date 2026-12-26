//! ANWindonesia clean loader (v1.2.1): lightweight `winmm.dll` proxy for GTA VI offline
//! Indonesian localization.
//!
//! - Zero modifications to `victory.exe` or `game_scarlett_master.exe`.
//! - Transparently forwards all 180 standard Windows `winmm.dll` exports to `%SystemRoot%\System32\winmm.dll`.
//! - Uses `ntdll!LdrRegisterDllNotification` (zero polling, zero loader-lock deadlock) to catch
//!   `game_scarlett_master.exe` the exact moment it is mapped, before title code starts.
//! - Also hooks the game immediately if it was mapped before this DLL was loaded (e.g. mods
//!   folders/ASI loaders that inject after the game executable is already running).
//! - Reads the Indonesian dictionary from `ANWindonesia\*.tsv` next to this DLL.
//!
//! Adapted from `gta6-tr-yama` (MIT License, Copyright (c) 2026 gta6-tr-yama contributors).

mod hook;
pub mod patch;
mod win32;

use std::ffi::c_void;
use std::sync::Once;

use win32::{
    BOOL, DLL_PROCESS_ATTACH, DisableThreadLibraryCalls, GetCurrentProcess, GetModuleHandleW,
    GetProcAddress, GetSystemDirectoryW, HMODULE, K32EnumProcessModules, K32GetModuleInformation,
    LDR_DLL_NOTIFICATION_DATA, LDR_DLL_NOTIFICATION_REASON_LOADED, LdrRegisterDllNotificationFn,
    LoadLibraryW, MODULEINFO, wide,
};

/// Modules at or below this size cannot be `game_scarlett_master.exe`.
const MIN_GAME_IMAGE_SIZE: u32 = 0x0500_0000;

include!(concat!(env!("OUT_DIR"), "/winmm_proxy_gen.rs"));

static INIT_REAL_WINMM: Once = Once::new();

/// Lazily loads the real `%SystemRoot%\System32\winmm.dll` outside `DllMain` and populates all 180 thunks.
#[unsafe(no_mangle)]
pub extern "system" fn winmm_ensure_loaded() {
    INIT_REAL_WINMM.call_once(|| unsafe {
        let mut sys_dir = [0u16; 512];
        let n = GetSystemDirectoryW(sys_dir.as_mut_ptr(), sys_dir.len() as u32) as usize;
        let path: Vec<u16> = if n > 0 && n < sys_dir.len() - 16 {
            let mut v = sys_dir[..n].to_vec();
            if *v.last().unwrap_or(&0) != b'\\' as u16 {
                v.push(b'\\' as u16);
            }
            v.extend("winmm.dll\0".encode_utf16());
            v
        } else {
            wide("C:\\Windows\\System32\\winmm.dll")
        };

        let real = LoadLibraryW(path.as_ptr());
        if real.is_null() {
            return;
        }
        for (i, name) in WINMM_EXPORT_NAMES.iter().enumerate() {
            let p = GetProcAddress(real, name.as_ptr()) as usize;
            let dst = std::ptr::addr_of_mut!(WINMM_PROCS) as *mut usize;
            std::ptr::write_volatile(dst.add(i), p);
        }
    });
}

unsafe extern "system" fn on_dll_notification(
    reason: u32,
    data: *const LDR_DLL_NOTIFICATION_DATA,
    _ctx: *mut c_void,
) {
    if reason != LDR_DLL_NOTIFICATION_REASON_LOADED || data.is_null() {
        return;
    }
    unsafe {
        let loaded = &(*data).Loaded;
        if !loaded.DllBase.is_null() && loaded.SizeOfImage > MIN_GAME_IMAGE_SIZE {
            let _ = hook::try_install_on_module(loaded.DllBase as usize, loaded.SizeOfImage as usize);
        }
    }
}

/// Hooks the game if it was mapped before this DLL was loaded.
///
/// larp-more-better loads `mods\\*.asi` after `game_scarlett_master.exe`, so the notification
/// registered in `DllMain` never fires for it there.
unsafe fn install_on_loaded_modules() {
    let mut modules: [HMODULE; 1024] = [std::ptr::null_mut(); 1024];
    let mut needed = 0u32;
    unsafe {
        let process = GetCurrentProcess();
        let bytes = std::mem::size_of_val(&modules) as u32;
        if K32EnumProcessModules(process, modules.as_mut_ptr(), bytes, &mut needed) == 0 {
            return;
        }
        let count = (needed as usize / std::mem::size_of::<HMODULE>()).min(modules.len());
        for &module in &modules[..count] {
            let mut info: MODULEINFO = std::mem::zeroed();
            let size = std::mem::size_of::<MODULEINFO>() as u32;
            if K32GetModuleInformation(process, module, &mut info, size) != 0
                && info.SizeOfImage > MIN_GAME_IMAGE_SIZE
                && hook::try_install_on_module(info.lpBaseOfDll as usize, info.SizeOfImage as usize)
            {
                return;
            }
        }
    }
}

#[unsafe(no_mangle)]
pub extern "system" fn DllMain(hinst: HMODULE, reason: u32, _reserved: *mut c_void) -> BOOL {
    if reason == DLL_PROCESS_ATTACH {
        hook::set_dll_module(hinst);
        unsafe {
            DisableThreadLibraryCalls(hinst);
            let ntdll = GetModuleHandleW(wide("ntdll.dll").as_ptr());
            if !ntdll.is_null() {
                let proc = GetProcAddress(ntdll, b"LdrRegisterDllNotification\0".as_ptr());
                if !proc.is_null() {
                    let register: LdrRegisterDllNotificationFn = std::mem::transmute(proc);
                    let mut cookie: *mut c_void = std::ptr::null_mut();
                    let _ = register(0, on_dll_notification, std::ptr::null_mut(), &mut cookie);
                }
            }
            install_on_loaded_modules();
        }
    }
    1
}
