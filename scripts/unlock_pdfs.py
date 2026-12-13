"""Make unlocked copies of password-protected PDFs (tax evidence backup).

Originals are never modified, moved or deleted. For every locked PDF found
under ROOT, an unlocked copy is written to an `_unlocked/` folder next to it:

    4-Trades/ConfirmNote/X.pdf            <- original (stays locked)
    4-Trades/ConfirmNote/_unlocked/X.pdf  <- copy, opens without password

Password-protected .zip files (e.g. Dime monthly statements) are also handled:
the PDFs inside are extracted and unlocked into `_unlocked/` next to the zip.
If the same file name appears in several zips with identical content, it is
saved once; if the content differs, the later copy gets a `__<zip name>` suffix.

The password is typed at the prompt (hidden) and kept only in memory for this
run. It is never written to disk, logs or arguments. If some files need a
different password (e.g. bank vs broker), you are asked again for the ones
that failed; press Enter to stop.

Usage (from the project folder):
    .venv_dashboard\\Scripts\\python.exe scripts\\unlock_pdfs.py
    .venv_dashboard\\Scripts\\python.exe scripts\\unlock_pdfs.py "D:\\other\\folder"

Requires: pypdf (pip install pypdf).
"""
from __future__ import annotations

import getpass
import hashlib
import io
import logging
import sys
import zipfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter

DEFAULT_ROOT = Path.home() / "Dropbox" / "Dime (Tax)"
OUT_DIR = "_unlocked"


def find_pdfs(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.pdf") if OUT_DIR not in p.parts)


def out_path(src: Path) -> Path:
    return src.parent / OUT_DIR / src.name


def unlock_one(src: Path, password: str) -> bool:
    """Write an unlocked copy of `src`. Return False if the password is wrong."""
    reader = PdfReader(src)
    if not reader.decrypt(password):
        return False
    writer = PdfWriter(clone_from=reader)
    dst = out_path(src)
    dst.parent.mkdir(exist_ok=True)
    tmp = dst.with_suffix(".pdf.part")
    with open(tmp, "wb") as fh:
        writer.write(fh)
    tmp.replace(dst)
    return True


def find_zips(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.zip") if OUT_DIR not in p.parts)


def zip_pdf_members(zf: zipfile.ZipFile) -> list[zipfile.ZipInfo]:
    return [i for i in zf.infolist() if not i.is_dir() and i.filename.lower().endswith(".pdf")]


def zip_done(zp: Path) -> bool:
    if zp.with_suffix("").is_dir():  # already extracted by hand next to the zip
        return True
    with zipfile.ZipFile(zp) as zf:
        return all((zp.parent / OUT_DIR / Path(i.filename).name).exists() for i in zip_pdf_members(zf))


def _read_member(zf: zipfile.ZipFile, info: zipfile.ZipInfo, passwords: list[str]) -> bytes | None:
    if not info.flag_bits & 0x1:
        return zf.read(info)
    for pw in passwords:
        try:
            return zf.read(info, pwd=pw.encode("utf-8"))
        except (RuntimeError, zipfile.BadZipFile):  # wrong password (or CRC fail from wrong pw)
            continue
    return None


def _unlocked_pdf_bytes(data: bytes, passwords: list[str]) -> bytes | None:
    reader = PdfReader(io.BytesIO(data))
    if not reader.is_encrypted:
        return data
    for pw in passwords:
        if reader.decrypt(pw):
            buf = io.BytesIO()
            PdfWriter(clone_from=reader).write(buf)
            return buf.getvalue()
    return None


def unlock_zip(zp: Path, passwords: list[str], seen: dict[str, str]) -> tuple[bool, int]:
    """Extract + unlock every PDF in `zp`. Returns (all_ok, files_written).

    `seen` maps output file name -> sha256 of the raw zip member, shared across
    zips in this run so identical duplicates are written once.
    """
    out_dir = zp.parent / OUT_DIR
    written = 0
    with zipfile.ZipFile(zp) as zf:
        for info in zip_pdf_members(zf):
            raw = _read_member(zf, info, passwords)
            if raw is None:
                return False, written
            name = Path(info.filename).name
            digest = hashlib.sha256(raw).hexdigest()
            dst = out_dir / name
            if name in seen:
                if seen[name] == digest:
                    continue  # identical copy already saved from another zip
                dst = out_dir / f"{Path(name).stem}__{zp.stem}.pdf"
            elif dst.exists():
                seen[name] = digest
                continue  # saved in an earlier run
            pdf = _unlocked_pdf_bytes(raw, passwords)
            if pdf is None:
                return False, written
            out_dir.mkdir(exist_ok=True)
            tmp = dst.with_suffix(".pdf.part")
            tmp.write_bytes(pdf)
            tmp.replace(dst)
            seen.setdefault(name, digest)
            written += 1
    return True, written


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    logging.getLogger("pypdf").setLevel(logging.ERROR)  # hide noisy parse warnings
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_ROOT
    if not root.is_dir():
        print(f"ไม่พบโฟลเดอร์: {root}")
        return 1

    # Sort files before asking for a password: already done / not locked / unreadable / locked.
    pdfs = find_pdfs(root)
    already = not_locked = 0
    todo: list[Path] = []
    errors: list[tuple[Path, str]] = []
    for p in pdfs:
        if out_path(p).exists():
            already += 1
            continue
        try:
            locked = PdfReader(p).is_encrypted
        except Exception as exc:  # corrupt / not really a PDF
            errors.append((p, f"{type(exc).__name__}: {exc}"))
            continue
        if locked:
            todo.append(p)
        else:
            not_locked += 1
    zips = find_zips(root)
    zip_todo: list[Path] = []
    for z in zips:
        try:
            if not zip_done(z):
                zip_todo.append(z)
        except Exception as exc:
            errors.append((z, f"{type(exc).__name__}: {exc}"))
    print(f"โฟลเดอร์: {root}")
    print(f"PDF ทั้งหมด {len(pdfs)} | ปลดไว้แล้ว {already} | ไม่ได้ล็อก {not_locked} "
          f"| เปิดไม่ได้ {len(errors)} | ต้องปลด {len(todo)}")
    print(f"ZIP ทั้งหมด {len(zips)} | ต้องแตก {len(zip_todo)}")

    done = zip_files = 0
    passwords: list[str] = []  # memory only, cleared at the end
    seen: dict[str, str] = {}
    while todo or zip_todo:
        left = len(todo) + len(zip_todo)
        prompt = ("ใส่รหัส (พิมพ์แล้วจะไม่แสดง): " if not passwords else
                  f"ยังเหลือ {left} ไฟล์ที่รหัสไม่ตรง — ใส่รหัสอื่น (Enter = หยุด): ")
        password = getpass.getpass(prompt)
        if not password:
            break
        passwords.append(password)
        failed: list[Path] = []
        ok = 0
        for i, src in enumerate(todo, 1):
            try:
                if unlock_one(src, password):
                    ok += 1
                else:
                    failed.append(src)
            except Exception as exc:  # unsupported encryption, write error, etc.
                errors.append((src, f"{type(exc).__name__}: {exc}"))
            if i % 25 == 0 or i == len(todo):
                print(f"  PDF ...{i}/{len(todo)}")
        zip_failed: list[Path] = []
        for z in zip_todo:
            try:
                all_ok, n = unlock_zip(z, passwords, seen)
                zip_files += n
                if not all_ok:
                    zip_failed.append(z)
            except Exception as exc:
                errors.append((z, f"{type(exc).__name__}: {exc}"))
        print(f"รอบ {len(passwords)}: PDF ปลดได้ {ok} | รหัสไม่ตรง {len(failed)}"
              + (f" || ZIP สำเร็จ {len(zip_todo) - len(zip_failed)} | รหัสไม่ตรง {len(zip_failed)}" if zip_todo else ""))
        done += ok
        todo, zip_todo = failed, zip_failed
    passwords.clear()

    print("\n=== สรุป ===")
    print(f"ปลดรหัสสำเร็จ: {done} ไฟล์ (สำเนาอยู่ในโฟลเดอร์ {OUT_DIR}/ ข้างไฟล์เดิม)")
    if zip_files:
        print(f"PDF จาก ZIP: {zip_files} ไฟล์ (อยู่ใน {OUT_DIR}/ ข้างไฟล์ zip)")
    if already:
        print(f"ปลดไว้แล้วจากรอบก่อน (ข้าม): {already} ไฟล์")
    if not_locked:
        print(f"ไม่ได้ล็อกอยู่แล้ว (ข้าม): {not_locked} ไฟล์")
    if todo or zip_todo:
        print(f"ยังปลดไม่ได้ (รหัสไม่ตรง): {len(todo) + len(zip_todo)} ไฟล์")
        for p in todo + zip_todo:
            print(f"  - {p.relative_to(root)}")
    if errors:
        print(f"เปิดไฟล์ไม่ได้: {len(errors)} ไฟล์")
        for p, msg in errors:
            print(f"  - {p.relative_to(root)}  ({msg})")
    print("ไฟล์เดิมไม่ถูกแก้ไข/ย้าย/ลบ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
