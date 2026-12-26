//! Minimal Win32 / ntdll FFI declarations (zero external crate dependencies).
#![allow(non_camel_case_types, non_snake_case, dead_code)]

use std::ffi::c_void;

pub type HMODULE = *mut c_void;
pub type HANDLE = *mut c_void;
pub type BOOL = i32;
pub type NTSTATUS = i32;

pub const DLL_PROCESS_ATTACH: u32 = 1;
pub const DLL_PROCESS_DETACH: u32 = 0;

pub const LDR_DLL_NOTIFICATION_REASON_LOADED: u32 = 1;

pub const MEM_COMMIT: u32 = 0x0000_1000;
pub const MEM_RESERVE: u32 = 0x0000_2000;
pub const MEM_FREE: u32 = 0x0001_0000;
pub const PAGE_EXECUTE_READWRITE: u32 = 0x40;

#[repr(C)]
pub struct UNICODE_STRING {
    pub Length: u16,
    pub MaximumLength: u16,
    pub Buffer: *const u16,
}

#[repr(C)]
pub struct LDR_DLL_LOADED_NOTIFICATION_DATA {
    pub Flags: u32,
    pub FullDllName: *const UNICODE_STRING,
    pub BaseDllName: *const UNICODE_STRING,
    pub DllBase: *mut c_void,
    pub SizeOfImage: u32,
}

#[repr(C)]
pub union LDR_DLL_NOTIFICATION_DATA {
    pub Loaded: std::mem::ManuallyDrop<LDR_DLL_LOADED_NOTIFICATION_DATA>,
}

pub type PLDR_DLL_NOTIFICATION_FUNCTION = unsafe extern "system" fn(
    notification_reason: u32,
    notification_data: *const LDR_DLL_NOTIFICATION_DATA,
    context: *mut c_void,
);

pub type LdrRegisterDllNotificationFn = unsafe extern "system" fn(
    flags: u32,
    notification_function: PLDR_DLL_NOTIFICATION_FUNCTION,
    context: *mut c_void,
    cookie: *mut *mut c_void,
) -> NTSTATUS;

#[repr(C)]
#[derive(Default)]
pub struct MEMORY_BASIC_INFORMATION {
    pub BaseAddress: *mut c_void,
    pub AllocationBase: *mut c_void,
    pub AllocationProtect: u32,
    pub PartitionId: u16,
    pub RegionSize: usize,
    pub State: u32,
    pub Protect: u32,
    pub Type: u32,
}

#[repr(C)]
pub struct MODULEINFO {
    pub lpBaseOfDll: *mut c_void,
    pub SizeOfImage: u32,
    pub EntryPoint: *mut c_void,
}

#[link(name = "kernel32")]
unsafe extern "system" {
    pub fn K32EnumProcessModules(
        hProcess: HANDLE,
        lphModule: *mut HMODULE,
        cb: u32,
        lpcbNeeded: *mut u32,
    ) -> BOOL;
    pub fn K32GetModuleInformation(
        hProcess: HANDLE,
        hModule: HMODULE,
        lpmodinfo: *mut MODULEINFO,
        cb: u32,
    ) -> BOOL;
    pub fn DisableThreadLibraryCalls(hLibModule: HMODULE) -> BOOL;
    pub fn GetModuleHandleW(lpModuleName: *const u16) -> HMODULE;
    pub fn LoadLibraryW(lpLibFileName: *const u16) -> HMODULE;
    pub fn GetProcAddress(hModule: HMODULE, lpProcName: *const u8) -> *const c_void;
    pub fn GetModuleFileNameW(hModule: HMODULE, lpFilename: *mut u16, nSize: u32) -> u32;
    pub fn GetSystemDirectoryW(lpBuffer: *mut u16, uSize: u32) -> u32;
    pub fn GetCurrentProcess() -> HANDLE;
    pub fn VirtualQuery(
        lpAddress: *const c_void,
        lpBuffer: *mut MEMORY_BASIC_INFORMATION,
        dwLength: usize,
    ) -> usize;
    pub fn VirtualAlloc(
        lpAddress: *const c_void,
        dwSize: usize,
        flAllocationType: u32,
        flProtect: u32,
    ) -> *mut c_void;
    pub fn VirtualProtect(
        lpAddress: *const c_void,
        dwSize: usize,
        flNewProtect: u32,
        lpflOldProtect: *mut u32,
    ) -> BOOL;
    pub fn FlushInstructionCache(
        hProcess: HANDLE,
        lpBaseAddress: *const c_void,
        dwSize: usize,
    ) -> BOOL;
}

pub fn wide(s: &str) -> Vec<u16> {
    s.encode_utf16().chain(Some(0)).collect()
}
