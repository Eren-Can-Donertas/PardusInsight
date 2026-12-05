#!/usr/bin/env python3
"""Aşama 2 teslim ZIP'ini oluşturur ve içeriğini yeniden açarak denetler.

Yapı (BIL461-Proje-Asama2.pdf, bölüm 3):

    PardusInsight.zip
    ├── source_code/        Git'te izlenen kaynak dosyalar (uygulama, testler, senaryolar, belgeler)
    ├── README.md           bağlantıları source_code/ yapısına göre düzenlenmiş README
    ├── technical_report.pdf
    └── VIDEO_LINK.txt

Yalnızca `git ls-files` ile izlenen dosyalar alınır; .venv, __pycache__, .pytest_cache,
kişisel dosyalar ve kurs PDF'leri böylece dışarıda kalır. Arşiv yeniden üretilebilirdir: aynı
commit'ten (aynı içerikle) her derleme bayt bayt aynı ZIP'i ve aynı SHA-256'yı verir.
Geliştirici kalite belgeleri (TEST_REPORT.md vb.) görev tanımı gereği ZIP'e eklenmez.

Kullanım:
    python3 scripts/build_submission.py                  # dist/PardusInsight.zip
    python3 scripts/build_submission.py --verify-only dist/PardusInsight.zip
"""
from __future__ import annotations

import argparse
import os
import posixpath
import re
import stat
import subprocess  # yalnızca bu geliştirici betiğinde: `git ls-files` (uygulama kodunda yok)
import sys
import tempfile
import time
import zipfile
from typing import Iterable, List, Set, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_FILES = ("README.md", "technical_report.pdf", "VIDEO_LINK.txt")
#: Geliştirici çalışma klasöründe kalan, teslim ZIP'ine girmeyen belgeler
DEVELOPER_DOCS = {"TEST_REPORT.md", "REQUIREMENTS_MATRIX.md", "PARDUS_VALIDATION.md",
                  "VIDEO_PLAN.md", "ORAL_EXAM_PREP.md", "FINAL_CHECKLIST.md",
                  "FINAL_RELEASE_REPORT.md", "GROUP_CONTRIBUTIONS_REVIEW.md"}
#: source_code/ altına konmayan dosya ve klasörler (kök düzeyde ayrıca yer alanlar dahil)
SOURCE_EXCLUDES = DEVELOPER_DOCS | {"technical_report.pdf", "VIDEO_LINK.txt"}
SOURCE_EXCLUDE_DIRS = ("report/",)  # teknik rapor kaynakları; PDF kökte yer alır
FORBIDDEN_PARTS = (".git/", ".venv/", "venv/", "__pycache__/", ".pytest_cache/", ".mypy_cache/",
                   ".ruff_cache/", "dist/", ".egg-info/")
FORBIDDEN_SUFFIXES = (".pyc", ".pyo", ".log", ".tmp", ".env", ".pem", ".key")
MAX_FILE_BYTES = 2 * 1024 * 1024  # tek dosya için üst sınır: büyük veri dosyası girmesin


def tracked_files() -> List[str]:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True,
                         capture_output=True).stdout.decode("utf-8")
    return sorted(f for f in out.split("\0") if f)


def source_files(files: Iterable[str]) -> List[str]:
    return [f for f in files
            if f not in SOURCE_EXCLUDES and not f.startswith(SOURCE_EXCLUDE_DIRS)
            and os.path.isfile(os.path.join(ROOT, f))]


_LINK = re.compile(r"\[([^\]]+)\]\(([^)#\s]+)(#[^)\s]*)?\)")


def rewrite_readme(text: str, included: Set[str]) -> str:
    """Kökteki README'nin göreli bağlantılarını source_code/ altına yönlendirir.

    ZIP'te bulunmayan geliştirici belgelerine verilen bağlantılar düz metne çevrilir.
    """
    def repl(match: "re.Match[str]") -> str:
        label, target, anchor = match.group(1), match.group(2), match.group(3) or ""
        if re.match(r"^[a-z]+://", target) or target.startswith("mailto:"):
            return match.group(0)
        clean = target.lstrip("./")
        if clean in ROOT_FILES:
            return match.group(0)
        if _in_archive(clean, included):
            return f"[{label}](source_code/{clean}{anchor})"
        return f"{label} (yalnızca Git deposunda)"

    return _LINK.sub(repl, text)


def _in_archive(path: str, included: Set[str]) -> bool:
    return path in included or any(f.startswith(path.rstrip("/") + "/") for f in included)


def delink_missing(text: str, doc: str, included: Set[str]) -> str:
    """source_code/ altındaki bir Markdown belgesinde ZIP'te olmayan dosyalara giden bağlantıları
    (ör. yalnızca Git deposunda tutulan TEST_REPORT.md) düz metne çevirir.

    Depodaki dosya değişmez; bağlantılar orada geçerlidir. Değişiklik yalnızca ZIP'teki kopyadadır.
    """
    def repl(match: "re.Match[str]") -> str:
        label, target = match.group(1), match.group(2)
        if re.match(r"^[a-z]+://", target) or target.startswith("mailto:"):
            return match.group(0)
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(doc), target))
        if _in_archive(resolved, included):
            return match.group(0)
        return f"{label} (yalnızca Git deposunda)"

    return _LINK.sub(repl, text)


def archive_time() -> Tuple[int, int, int, int, int, int]:
    """Bütün arşiv üyelerinin zaman damgası: HEAD commit'inin zamanı (UTC).

    Dosya sistemi zamanları (checkout, düzenleme) ve derleme anı kullanılmaz; böylece aynı
    commit'ten üretilen ZIP bayt bayt aynı olur ve SHA-256'sı karşılaştırılabilir.
    ``SOURCE_DATE_EPOCH`` ortam değişkeni verilirse o kullanılır.
    """
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch is None:
        out = subprocess.run(["git", "log", "-1", "--format=%ct"], cwd=ROOT, check=True,
                             capture_output=True).stdout.decode("ascii").strip()
        epoch = out or "315532800"  # commit yoksa ZIP'in en erken tarihi (1980-01-01)
    stamp = time.gmtime(max(int(epoch), 315532800))
    return (stamp.tm_year, stamp.tm_mon, stamp.tm_mday, stamp.tm_hour, stamp.tm_min,
            stamp.tm_sec)


def _add(zf: zipfile.ZipFile, arcname: str, data: bytes, mode: int,
         date_time: Tuple[int, int, int, int, int, int]) -> None:
    info = zipfile.ZipInfo(arcname, date_time=date_time)
    # Git yalnızca çalıştırma bitini izler; izinler yerel umask'tan bağımsız olsun
    perm = 0o755 if mode & 0o111 else 0o644
    info.external_attr = (stat.S_IFREG | perm) << 16
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3  # Unix: izinler her platformda aynı yorumlansın
    zf.writestr(info, data, compresslevel=9)


def build(output: str) -> str:
    files = tracked_files()
    missing = [f for f in ROOT_FILES if f not in files]
    if missing:
        raise SystemExit(f"Git'te izlenmeyen zorunlu dosya(lar): {', '.join(missing)}")
    included = source_files(files)
    stamp = archive_time()
    os.makedirs(os.path.dirname(os.path.abspath(output)), exist_ok=True)
    tmp = output + ".tmp"

    def add_file(rel: str, arcname: str) -> None:
        path = os.path.join(ROOT, rel)
        with open(path, "rb") as handle:
            _add(zf, arcname, handle.read(), os.stat(path).st_mode, stamp)

    with zipfile.ZipFile(tmp, "w") as zf:
        for rel in included:
            if rel.endswith(".md"):
                with open(os.path.join(ROOT, rel), "r", encoding="utf-8") as handle:
                    text = delink_missing(handle.read(), rel, set(included))
                _add(zf, f"source_code/{rel}", text.encode("utf-8"),
                     os.stat(os.path.join(ROOT, rel)).st_mode, stamp)
            else:
                add_file(rel, f"source_code/{rel}")
        with open(os.path.join(ROOT, "README.md"), "r", encoding="utf-8") as handle:
            readme = rewrite_readme(handle.read(), set(included))
        _add(zf, "README.md", readme.encode("utf-8"), 0o644, stamp)
        add_file("technical_report.pdf", "technical_report.pdf")
        add_file("VIDEO_LINK.txt", "VIDEO_LINK.txt")
    os.replace(tmp, output)
    return output


def verify(path: str) -> List[str]:
    """ZIP'i geçici klasöre açar ve yapıyı denetler; bulunan sorunları döndürür."""
    problems: List[str] = []
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        bad = zf.testzip()
        if bad:
            problems.append(f"bozuk arşiv üyesi: {bad}")
        with tempfile.TemporaryDirectory(prefix="pi-verify-") as tmpdir:
            zf.extractall(tmpdir)
            for required in ROOT_FILES + ("source_code/pardusinsight/__init__.py",
                                          "source_code/requirements.txt",
                                          "source_code/pyproject.toml", "source_code/tests"):
                if not os.path.exists(os.path.join(tmpdir, required)):
                    problems.append(f"eksik: {required}")
            top = {n.split("/", 1)[0] for n in names}
            if top != {"source_code", *ROOT_FILES}:
                problems.append(f"beklenmeyen kök öğeler: {sorted(top)}")
            for name in names:
                if any(part in name for part in FORBIDDEN_PARTS) or name.endswith(
                        FORBIDDEN_SUFFIXES):
                    problems.append(f"teslime girmemesi gereken dosya: {name}")
                if os.path.basename(name) in DEVELOPER_DOCS:
                    problems.append(f"geliştirici belgesi ZIP'e girmiş: {name}")
                if zf.getinfo(name).file_size > MAX_FILE_BYTES:
                    problems.append(f"çok büyük dosya: {name}")
                if name.lower().endswith(".pdf") and name != "technical_report.pdf":
                    problems.append(f"beklenmeyen PDF: {name}")
            for name in names:  # kökteki README ve source_code/ altındaki bütün belgeler
                if not name.endswith(".md"):
                    continue
                with open(os.path.join(tmpdir, name), "r", encoding="utf-8") as handle:
                    for match in _LINK.finditer(handle.read()):
                        target = match.group(2)
                        if re.match(r"^[a-z]+://", target) or target.startswith("mailto:"):
                            continue
                        local = os.path.join(tmpdir, os.path.dirname(name), target)
                        if not os.path.exists(local):
                            problems.append(f"{name} içinde kırık bağlantı: {target}")
            with open(os.path.join(tmpdir, "VIDEO_LINK.txt"), "r", encoding="utf-8") as handle:
                first = handle.readline().strip()
            if not (first == "VIDEO_LINK_PENDING" or first.startswith("https://")):
                problems.append(f"VIDEO_LINK.txt ilk satırı geçersiz: {first!r}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", default=os.path.join(ROOT, "dist", "PardusInsight.zip"))
    parser.add_argument("--verify-only", metavar="ZIP")
    args = parser.parse_args()
    path = args.verify_only or build(args.output)
    problems = verify(path)
    with zipfile.ZipFile(path) as zf:
        infos = zf.infolist()
        with zf.open("VIDEO_LINK.txt") as handle:
            pending = handle.readline().decode("utf-8").strip() == "VIDEO_LINK_PENDING"
    size = os.path.getsize(path)
    print(f"Arşiv: {path}")
    print(f"Dosya sayısı: {len(infos)} · sıkıştırılmış boyut: {size / 1024:.1f} KiB · "
          f"açılmış boyut: {sum(i.file_size for i in infos) / 1024:.1f} KiB")
    if problems:
        print("DENETİM BAŞARISIZ:")
        for problem in problems:
            print("  -", problem)
        return 1
    print("Denetim: yapı, yasaklı dosyalar, belge bağlantıları ve VIDEO_LINK.txt uygun.")
    if pending:
        print("DURUM: ÖN TESLİM — video bağlantısı bekleniyor (VIDEO_LINK_PENDING). "
              "Video eklenmeden nihai teslim tamamlanmış sayılmaz.")
    else:
        print("DURUM: video bağlantısı mevcut.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
