#!/usr/bin/env python3
"""Patch a locally supplied decrypted Muse 21.0.0 build 1142803028 IPA.
No downloads, signing, account access, or installation. Never overwrite inputs.
"""
import argparse
import copy
import hashlib
import os
import pathlib
import plistlib
import stat
import struct
import zipfile
from macho import header, cryptid, safe_entries, inject, strip_signature, text_digest, LC_LOAD_DYLIB, LIBNAME

MAIN_TEXT = '745f2506c914379e6bc701fc4e73ebd982e2f23ac1a38a0de17fdaa3ea23880c'
META_TEXT = '378af96c4ed083fd17832009e7aa48678977d6531540871e47038ec2f5d3b280'
HOOK_SHA = '8e5c366787379f3d70744def5a9dffe2c84cb3ef3c9ca8f264b2574d77968c35'
GATE_OFFSET = 0x337e8
META_OFFSET = 0x76f18
GATE_BEFORE = struct.pack('<4I', 0x910143e8,0x94ebcd22,0xa94557f3,0xf94033f6)
GATE_AFTER = struct.pack('<4I', 0xd2800373,0xd2800075,0xd2800036,0xd503201f)
META_BEFORE = bytes.fromhex('fd 7b bf a9 ac e1 fe 97 f3 03 08 aa 20 7f 09 94 a0 00 00 b4 e8 03 13 aa e0 03 14 aa 11 7f 09 94 02 00 00 14 5a e0 fe 97 61 3b fe 97 66 6d 09 14')
META_AFTER = struct.pack('<12I', 0xd2800369,0xd280006a,0xd280002b,0xa9002909,0xf900090b,0xd65f03c0,*([0xd503201f]*6))

def check(condition, failure):
    if not condition: raise ValueError(failure)

def change(data, offset, before, after):
    check(len(before)==len(after) and data[offset:offset+len(before)]==before, 'Unexpected instructions; refusing to patch')
    data[offset:offset+len(after)] = after
    return data

def package(source, output, hook_path):
    check(source.resolve()!=output.resolve() and not output.exists(), 'Choose a new output path')
    hook = hook_path.read_bytes(); header(hook)
    check(hashlib.sha256(hook).hexdigest()==HOOK_SHA, 'Use the exact UIKit-only release dylib (not the standalone dylib)')
    app='Payload/HatchApp.app/'
    main=app+'HatchApp'
    framework=app+'Frameworks/HCHNetworkStack.framework/'
    network=framework+'HCHNetworkStack'
    library=app+'Frameworks/MuseOSVersion.dylib'
    skips=(app+'_CodeSignature/',framework+'_CodeSignature/')
    temp=output.with_suffix(output.suffix+'.tmp')
    check(not temp.exists(), 'Temporary output exists')
    with zipfile.ZipFile(source) as src:
        names=safe_entries(src)
        info=plistlib.loads(src.read(app+'Info.plist'))
        check((info.get('CFBundleIdentifier'), info.get('CFBundleExecutable'), info.get('CFBundleShortVersionString'), info.get('CFBundleVersion')) == ('com.facebook.hatch','HatchApp','21.0.0','1142803028'), 'Unsupported app/build')
        check(library not in names,'Tweak already present')
        before=src.read(main); meta=src.read(network)
        check(cryptid(before)==[0] and cryptid(meta)==[0], 'Executable must already be decrypted')
        check(text_digest(before)==MAIN_TEXT and text_digest(meta)==META_TEXT, 'Unrecognized executable code; exact build required')
        patched=change(bytearray(inject(before)),GATE_OFFSET,GATE_BEFORE,GATE_AFTER)
        patched_meta=change(strip_signature(meta),META_OFFSET,META_BEFORE,META_AFTER)
        check(any(c==LC_LOAD_DYLIB and LIBNAME in p for c,p in header(patched)[0]), 'Missing UIKit hook load command')
        changes={main:patched,network:patched_meta,library:hook}
        try:
            with zipfile.ZipFile(temp,'x',allowZip64=True) as dst:
                for entry in src.infolist():
                    if entry.filename.startswith(skips): continue
                    dst.writestr(copy.copy(entry), changes[entry.filename] if entry.filename in changes else src.read(entry))
                z=zipfile.ZipInfo(library); z.external_attr=(stat.S_IFREG|0o755)<<16;z.compress_type=zipfile.ZIP_DEFLATED;dst.writestr(z,hook)
            with zipfile.ZipFile(temp) as out:
                check(out.testzip() is None,'Output archive damaged')
                expected=({n for n in names if not n.startswith(skips)}|{library})
                check(safe_entries(out)==expected,'Unexpected output entries')
                for n,value in changes.items():check(out.read(n)==value,'Patch readback failed: '+n)
                for n in expected-set(changes):check(hashlib.sha256(src.read(n)).digest()==hashlib.sha256(out.read(n)).digest(),'Unchanged archive entry differs: '+n)
            # Atomic no-overwrite publication on the same filesystem.
            os.link(temp, output)
            temp.unlink()
        except BaseException:
            temp.unlink(missing_ok=True); raise
    print(f'Patched Muse 21.0.0 (1142803028): {output}')
    print('SHA256:',hashlib.sha256(output.read_bytes()).hexdigest())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=pathlib.Path)
    p.add_argument('output',type=pathlib.Path)
    p.add_argument('--hook',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parent/'MuseOSVersion-UIKit-only.dylib')
    a=p.parse_args(); package(a.source,a.output,a.hook)
