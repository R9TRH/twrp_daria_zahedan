#!/usr/bin/env python3
import gzip, hashlib, io, os, struct, sys

def read_cpio_newc(data):
    out = {}
    off = 0
    while off + 110 <= len(data):
        if data[off:off+6] != b'070701':
            # align search
            idx = data.find(b'070701', off+1)
            if idx == -1:
                break
            off = idx
        h = data[off:off+110]
        vals = [int(h[6+i*8:14+i*8], 16) for i in range(13)]
        mode, fsize, nsize = vals[1], vals[6], vals[11]
        name_start = off + 110
        name = data[name_start:name_start+nsize-1].decode(errors='replace')
        off2 = (name_start + nsize + 3) & ~3
        body = data[off2:off2+fsize]
        off = (off2 + fsize + 3) & ~3
        if name == 'TRAILER!!!':
            break
        out[name] = (mode, body)
    return out

def u32(b,o): return struct.unpack_from('<I', b, o)[0]
def u64(b,o): return struct.unpack_from('<Q', b, o)[0]
def align(x,a): return (x+a-1) & ~(a-1)

def main():
    if len(sys.argv) < 3:
        print('usage: verify_vendor_boot.py <vendor_boot.img> <expected_dtb>')
        sys.exit(2)
    imgp, dtbp = sys.argv[1], sys.argv[2]
    img = open(imgp,'rb').read()
    dtb = open(dtbp,'rb').read()
    assert img[:8] == b'VNDRBOOT', 'bad magic'
    hver = u32(img,8); page = u32(img,12)
    hdr_sz = u32(img,2112); vrd_sz = u32(img,24); dtb_sz = u32(img,2100)
    tbl_sz = u32(img,2128); tbl_num = u32(img,2132); ent_sz = u32(img,2136); bc_sz = u32(img,2140)
    print('header:', {'hver':hver,'page':page,'hdr_sz':hdr_sz,'vrd_sz':vrd_sz,'dtb_sz':dtb_sz,'tbl_num':tbl_num,'ent_sz':ent_sz,'bc_sz':bc_sz,'total':len(img)})
    assert hver == 4
    assert page == 4096
    assert hdr_sz in (2128, 4096) or hdr_sz >= 2128
    # offsets per v4
    ram_st = align(hdr_sz, page)
    dtb_st = align(ram_st + vrd_sz, page)
    tbl_st = align(dtb_st + dtb_sz, page)
    bc_st = align(tbl_st + tbl_sz, page)
    img_dtb = img[dtb_st:dtb_st+dtb_sz]
    print('dtb sha256:', hashlib.sha256(img_dtb).hexdigest())
    assert img_dtb == dtb, 'DTB mismatch vs prebuilt/dtb/zahedan.dtb'
    # table
    assert tbl_num == 2 and ent_sz == 108
    entries = []
    for i in range(tbl_num):
        e = tbl_st + i*ent_sz
        sz, off, ty = u32(img,e), u32(img,e+4), u32(img,e+8)
        nm = img[e+12:e+44].split(b'\0')[0].decode()
        entries.append((sz,off,ty,nm))
        print('entry', i, entries[-1])
    assert entries[0][2] == 1 and entries[0][3] == '' # platform
    assert entries[1][2] == 2 and entries[1][3] == 'recovery'

    frags = []
    for sz,off,ty,nm in entries:
        blob = img[ram_st+off:ram_st+off+sz]
        data = gzip.decompress(blob)
        frags.append(read_cpio_newc(data))
        print(f'frag {nm or "platform"} type={ty} gz={len(blob)} cpio={len(data)} entries={len(frags[-1])}')

    plat, rec = frags[0], frags[1]
    # platform must contain modules
    mods = [k for k in plat.keys() if k.startswith('lib/modules/') and k.endswith('.ko')]
    print('platform .ko count:', len(mods))
    assert len(mods) >= 150
    assert 'lib/modules/modules.load.recovery' in plat
    assert 'lib/modules/modules.load' in plat

    # recovery must contain key files
    must = [
        'init',
        'system/bin/recovery',
        'system/bin/hw/android.hardware.boot-service.mtk_recovery',
        'vendor/bin/teei_daemon',
        'vendor/bin/hw/android.hardware.keymaster@4.1-service.beanpod',
        'system/bin/hw/android.hardware.gatekeeper@1.0-service',
        'system/lib64/libmtk_bsg.so',
        'vendor/lib64/libTEECommon.so',
        'vendor/lib64/libimsg_log.so',
        'vendor/lib64/libteei_daemon_vfs.so',
        'vendor/lib64/hw/gatekeeper.beanpod.so',
        'vendor/lib64/hw/kmsetkey.beanpod.so',
        'vendor/etc/vintf/manifest/android.hardware.boot-service.mtk.xml',
        'vendor/etc/vintf/manifest/android.hardware.keymaster@4.1-service.beanpod.xml',
        'vendor/etc/vintf/manifest/android.hardware.gatekeeper@1.0-service.xml',
        'vendor/etc/vintf/manifest.xml',
        'system/etc/recovery.fstab',
        'init.recovery.mt6877.rc',
        'system/etc/init/vendor.boot-default.rc',
        'system/etc/init/vendor.keymaster-4-1-beanpod.rc',
        'system/etc/init/vendor.gatekeeper-1-0.rc',
        'system/etc/init/teei_daemon.rc',
        'system/etc/ueventd.rc',
        'system/etc/ld.config.txt',
    ]
    missing = [p for p in must if p not in rec]
    print('missing:', missing)
    assert not missing

    # no bad files
    bad = [k for k in rec if k.endswith('libSoftGatekeeper.so') or 'android.hardware.boot@1.0-impl-1.2-mtkimpl' in k]
    assert not bad, bad
    assert 'system/etc/twrp.flags' not in rec

    # service rc points at real binaries
    rc = rec['system/etc/init/vendor.boot-default.rc'][1].decode()
    assert '/system/bin/hw/android.hardware.boot-service.mtk_recovery' in rc
    rc2 = rec['system/etc/init/vendor.keymaster-4-1-beanpod.rc'][1].decode()
    assert '/vendor/bin/hw/android.hardware.keymaster@4.1-service.beanpod' in rc2
    rc3 = rec['system/etc/init/teei_daemon.rc'][1].decode()
    assert '/vendor/bin/teei_daemon' in rc3
    # fstab has data/metadata
    fstab = rec['system/etc/recovery.fstab'][1].decode()
    assert '/data' in fstab and '/metadata' in fstab and 'fileencryption=' in fstab
    print('VERIFY OK')
    return 0

if __name__ == '__main__':
    sys.exit(main())
