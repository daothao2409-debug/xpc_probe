#!/usr/bin/env python3
# xpc_min.py — chỉ create + resume + sleep + cancel (không gửi message)
import ctypes, time

def p(*a): print(*a, flush=True)

xpc = ctypes.CDLL("/usr/lib/system/libxpc.dylib")
xpc.xpc_connection_create_mach_service.restype = ctypes.c_void_p
xpc.xpc_connection_create_mach_service.argtypes = [ctypes.c_char_p, ctypes.c_void_p, ctypes.c_uint64]
xpc.xpc_connection_resume.restype = None
xpc.xpc_connection_resume.argtypes = [ctypes.c_void_p]
xpc.xpc_connection_cancel.restype = None
xpc.xpc_connection_cancel.argtypes = [ctypes.c_void_p]

p("=== xpc_min ===")

services = [
    (b"com.apple.system.notification_center", "control (ai cũng connect được)"),
    (b"com.apple.siri.VoiceShortcuts.xpc", "target (blobswap dùng)"),
    (b"com.apple.siriactionsd.xpc", "target (tên đoán ban đầu)"),
]

for svc, note in services:
    p(f"\n[*] {svc.decode()}  — {note}")
    p("  calling create...")
    conn = xpc.xpc_connection_create_mach_service(svc, None, 0)
    p(f"  conn = {conn}")
    if not conn:
        p("  → NULL: sandbox chặn lookup hoặc service không tồn tại")
        continue
    p("  calling resume...")
    xpc.xpc_connection_resume(conn)
    p("  resumed — đợi 2s để sandbox kiểm tra nền...")
    time.sleep(2)
    p("  calling cancel...")
    xpc.xpc_connection_cancel(conn)
    p("  cancelled OK")

p("\n=== done ===")
