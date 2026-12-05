# Windows ki apni suraksha (DPAPI) se data band karne ka helper.
# Isse band kiya hua password SIRF isi laptop par, isi Windows
# user account se khulta hai. Password Muse ko kabhi nahi jata,
# aur login.dat file kisi aur computer par kaam nahi karegi.
import ctypes
import ctypes.wintypes as wt


class _BLOB(ctypes.Structure):
    _fields_ = [("cbData", wt.DWORD),
                ("pbData", ctypes.POINTER(ctypes.c_byte))]


def _make_blob(data: bytes):
    buf = ctypes.create_string_buffer(data, len(data))
    blob = _BLOB(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_byte)))
    return blob, buf  # buf ko call ke time zinda rakhna zaroori hai


def protect(data: bytes) -> bytes:
    """Data ko Windows suraksha se band karo."""
    blob_in, _buf = _make_blob(data)
    blob_out = _BLOB()
    ok = ctypes.windll.crypt32.CryptProtectData(
        ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out))
    if not ok:
        raise ctypes.WinError()
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(blob_out.pbData)


def unprotect(data: bytes) -> bytes:
    """Band kiya hua data kholo (sirf isi laptop/account par khulega)."""
    blob_in, _buf = _make_blob(data)
    blob_out = _BLOB()
    ok = ctypes.windll.crypt32.CryptUnprotectData(
        ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out))
    if not ok:
        raise ctypes.WinError()
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(blob_out.pbData)
