#!/usr/bin/env python3
"""Minimal, checked Mach-O and archive helpers for a user-provided copy."""
import hashlib, pathlib, struct

MAGIC=0xfeedfacf; ARM64=0x0100000c; LC_SEGMENT_64=0x19; LC_LOAD_DYLIB=0xc; LC_ENCRYPTION_INFO_64=0x2c; LC_CODE_SIGNATURE=0x1d
LIBNAME=b'@executable_path/Frameworks/MuseOSVersion.dylib\0'

def header(data):
    if len(data)<32: raise ValueError('Short Mach-O')
    magic,cpu,sub,filetype,ncmds,size,flags,res=struct.unpack_from('<8I',data,0)
    if magic!=MAGIC or cpu!=ARM64: raise ValueError('Expected thin ARM64 Mach-O')
    if 32+size>len(data): raise ValueError('Invalid header size')
    commands=[]; offset=32
    for _ in range(ncmds):
        if offset+8>32+size: raise ValueError('Truncated load command')
        cmd,n=struct.unpack_from('<II',data,offset)
        if n<8 or n%8 or offset+n>32+size: raise ValueError('Invalid command size')
        commands.append((cmd,data[offset:offset+n])); offset+=n
    if offset!=32+size: raise ValueError('Load-command size mismatch')
    return commands,size

def cryptid(data):
    commands,_=header(data)
    return [struct.unpack_from('<I',p,16)[0] for c,p in commands if c==LC_ENCRYPTION_INFO_64]

def inject(data):
    commands,old_size=header(data)
    if any(cryptid(data)): raise ValueError('FairPlay encrypted; provide an already decrypted Muse IPA')
    first_section=len(data)
    for cmd,p in commands:
        if cmd!=LC_SEGMENT_64: continue
        if len(p)<72: raise ValueError('Truncated segment')
        section_count=struct.unpack_from('<I',p,64)[0]
        if 72+section_count*80>len(p): raise ValueError('Truncated section data')
        for n in range(section_count):
            section_offset=struct.unpack_from('<I',p,72+n*80+48)[0]
            if section_offset: first_section=min(first_section,section_offset)
    if any(LIBNAME in p for c,p in commands if c in (LC_LOAD_DYLIB,0x80000018,0x8000001f)):
        raise ValueError('Hook is already loaded')
    # Strip stale code-signature load command only. The unreferenced blob and
    # all other offsets remain intact; LiveContainer re-signs after import.
    kept=[p for c,p in commands if c!=LC_CODE_SIGNATURE]
    size=(24+len(LIBNAME)+7)&~7
    newcmd=(struct.pack('<6I',LC_LOAD_DYLIB,size,24,0,0,0)+LIBNAME).ljust(size,b'\0')
    payload=b''.join(kept)+newcmd; newend=32+len(payload); oldend=32+old_size
    if newend>first_section or (newend>oldend and any(data[oldend:newend])):
        raise ValueError('Insufficient clean Mach-O header padding')
    result=bytearray(data); struct.pack_into('<II',result,16,len(kept)+1,len(payload)); result[32:max(oldend,newend)]=payload.ljust(max(oldend,newend)-32,b'\0')
    if len(result)!=len(data) or bytes(result[first_section:])!=data[first_section:]:
        raise ValueError("Unexpected changes outside the load-command area")
    return bytes(result)

def safe_entries(z):
    seen=set()
    for info in z.infolist():
        path=pathlib.PurePosixPath(info.filename)
        if path.is_absolute() or '..' in path.parts or '\\' in info.filename or info.filename in seen: raise ValueError('Unsafe archive entry')
        # No extraction is performed; preserve symlinks and file modes as data.
        seen.add(info.filename)
    return seen

def text_digest(data):
    for cmd, seg in header(data)[0]:
        if cmd != LC_SEGMENT_64 or seg[8:24].rstrip(b'\0') != b'__TEXT':
            continue
        count = struct.unpack_from('<I', seg, 64)[0]
        if len(seg) < 72 + count * 80: raise ValueError('Bad segment')
        for i in range(count):
            section = seg[72+i*80:152+i*80]
            if section[:16].rstrip(b'\0') == b'__text':
                _, size, off = struct.unpack_from('<QQI', section, 32)
                if off + size > len(data): raise ValueError('Bad text bounds')
                return hashlib.sha256(data[off:off+size]).hexdigest()
    raise ValueError('Missing __text')

def strip_signature(data):
    commands, old_size = header(data)
    keep = [c for kind, c in commands if kind != LC_CODE_SIGNATURE]
    payload = b''.join(keep)
    result = bytearray(data)
    struct.pack_into('<II', result, 16, len(keep), len(payload))
    result[32:32+old_size] = payload.ljust(old_size, b'\x00')
    return result
