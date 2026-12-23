#!/usr/bin/env python3
# xpc_probe.py — xác nhận a-Shell có connect được VoiceShortcuts XPC không
import ctypes

def p(*a): print(*a, flush=True)

xpc = ctypes.CDLL("/usr/lib/system/libxpc.dylib")
xpc.xpc_connection_create_mach_service.restype = ctypes.c_void_p
xpc.xpc_connection_create_mach_service.argtypes = [ctypes.c_char_p, ctypes.c_void_p, ctypes.c_uint64]
xpc.xpc_connection_resume.restype = None
xpc.xpc_connection_resume.argtypes = [ctypes.c_void_p]
xpc.xpc_connection_cancel.restype = None
xpc.xpc_connection_cancel.argtypes = [ctypes.c_void_p]
xpc.xpc_dictionary_create.restype = ctypes.c_void_p
xpc.xpc_dictionary_create.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_char_p), ctypes.c_size_t]
xpc.xpc_connection_send_message_with_reply_sync.restype = ctypes.c_void_p
xpc.xpc_connection_send_message_with_reply_sync.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
xpc.xpc_copy_description.restype = ctypes.c_char_p
xpc.xpc_copy_description.argtypes = [ctypes.c_void_p]

p("=== xpc_probe ===")

# 1. Thử connect
p("\n[1] connect com.apple.siri.VoiceShortcuts.xpc")
conn = xpc.xpc_connection_create_mach_service(b"com.apple.siri.VoiceShortcuts.xpc", None, 0)
p(f"    conn = {conn}")
if not conn:
    p("    → NULL: mach service không tồn tại hoặc chưa resume")
    raise SystemExit(1)

# 2. Resume
xpc.xpc_connection_resume(conn)
p("    resumed")

# 3. Gửi 1 message rỗng (không cần protocol — chỉ test mach-lookup có bị chặn không)
p("\n[2] send 1 empty message")
msg = xpc.xpc_dictionary_create(None, None, 0)
p(f"    msg = {msg}")

# Gửi message — nếu entitlement thiếu, reply sẽ có lỗi hoặc timeout
# API này là sync, sẽ block nếu daemon không trả lời → giới hạn ~5s (chạy Ctrl+C nếu quá lâu)
p("    sending (sẽ block nếu không có reply)...")
try:
    reply = xpc.xpc_connection_send_message_with_reply_sync(conn, msg, None)
    p(f"    reply = {reply}")
    if reply:
        desc = xpc.xpc_copy_description(reply)
        p(f"    reply desc: {desc.decode(errors='ignore')[:500] if desc else None}")
except Exception as e:
    p(f"    send lỗi: {e}")

p("\n=== done ===")
