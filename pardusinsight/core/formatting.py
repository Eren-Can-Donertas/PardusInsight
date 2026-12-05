"""Türkçe sayı, bayt ve zaman biçimlendirme yardımcıları (Qt'den bağımsız)."""
from __future__ import annotations

import time
from typing import Optional, Tuple

NA = "—"


def tr_num(value: float, digits: int = 1) -> str:
    """Ondalık ayırıcı olarak virgül kullanır: 12.5 -> '12,5'."""
    return f"{value:.{digits}f}".replace(".", ",")


def fold_tr(text: str) -> str:
    """Büyük/küçük harf ve İ/I/ı/i ayrımı gözetmeyen arama anahtarı.

    str.lower() 'İ' harfini iki karaktere çevirir, 'I' harfini 'ı' saymaz; bu yüzden
    "izle" araması "İzleyici" adını bulamıyordu.
    """
    return text.replace("İ", "i").replace("I", "i").replace("ı", "i").lower()


#: Türk alfabesi (q, w, x Latin sırasındaki yerlerinde)
_TR_ALPHABET = "abcçdefgğhıijklmnoöpqrsştuüvwxyz"
_TR_ORDER = {ch: i for i, ch in enumerate(_TR_ALPHABET)}


def tr_sort_key(text: str) -> Tuple[Tuple[int, int], ...]:
    """Türkçe alfabe sırası: 'çağrı' c'den sonra, 'ömer' o'dan sonra gelir.

    Kod noktası sırasında Türkçe harfler 'z'den sonraya düşüyordu. Rakam ve noktalama
    harflerden önce, alfabe dışı diğer karakterler sonra gelir.
    """
    lowered = text.replace("I", "ı").replace("İ", "i").lower()
    return tuple((1, _TR_ORDER[ch]) if ch in _TR_ORDER else (0 if ord(ch) < 128 else 2, ord(ch))
                 for ch in lowered)


def fmt_pct(value: Optional[float], digits: int = 1) -> str:
    return NA if value is None else f"%{tr_num(value, digits)}"


def fmt_bytes(value: Optional[float], digits: Optional[int] = None) -> str:
    if value is None:
        return NA
    size = float(value)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(size) < 1024.0 or unit == "TiB":
            used = (0 if unit == "B" else 1) if digits is None else digits
            return f"{tr_num(size, used)} {unit}"
        size /= 1024.0
    return NA  # pragma: no cover


def fmt_rate(value: Optional[float], digits: Optional[int] = None) -> str:
    return NA if value is None else f"{fmt_bytes(value, digits)}/sn"


def fmt_time(ts: Optional[float]) -> str:
    return NA if ts is None else time.strftime("%H:%M:%S", time.localtime(ts))


def fmt_datetime(ts: Optional[float]) -> str:
    return NA if ts is None else time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts))


def fmt_iso(ts: Optional[float]) -> str:
    if ts is None:
        return ""
    return time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(ts))


def fmt_duration(seconds: float) -> str:
    seconds = int(round(max(seconds, 0)))
    minutes, sec = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours} sa {minutes} dk"
    if minutes:
        return f"{minutes} dk {sec} sn" if sec else f"{minutes} dk"
    return f"{sec} sn"


def fmt_span(start: float, end: float) -> str:
    return f"{fmt_time(start)}–{fmt_time(end)} ({fmt_duration(end - start)})"


def _default_digits(unit: str) -> int:
    return 2 if unit == "oran" else 1


def fmt_value(value: Optional[float], unit: str, digits: Optional[int] = None) -> str:
    """Kanıt değerlerini birimine göre biçimlendirir."""
    if value is None:
        return "ölçülemedi"
    d = _default_digits(unit) if digits is None else digits
    if unit == "%":
        return fmt_pct(value, d)
    if unit == "B/sn":
        return fmt_rate(value, digits)
    if unit == "B":
        return fmt_bytes(value, digits)
    if unit == "oran":
        return tr_num(value, d)
    return f"{tr_num(value, d)} {unit}".strip()


def fmt_value_near(value: Optional[float], threshold: Optional[float], unit: str) -> str:
    """Değeri, eşikle aynı görünmeyecek kadar ondalıkla yazar.

    9,97 ile eşik 10 tek ondalıkta "%10,0 (eşik < %10,0)" görünüp açıklamayla çelişiyordu.
    Değer eşikten farklıysa yazılı hâli de farklı olana dek (en çok 4 ek basamak) ondalık
    eklenir; eşiğe uzak değerler her zamanki gibi yazılır.
    """
    if value is None or threshold is None or value == threshold:
        return fmt_value(value, unit)
    base = _default_digits(unit)
    text = fmt_value(value, unit)
    for extra in range(0, 5):
        text = fmt_value(value, unit, base + extra)
        if text != fmt_value(threshold, unit, base + extra):
            return text
    return text


def fmt_compact(value: float, digits: int = 2) -> str:
    """Gereksiz sıfırlar olmadan Türkçe sayı: 2.5 -> '2,5', 5.0 -> '5', 82.5 -> '82,5'."""
    text = tr_num(value, digits)
    return text.rstrip("0").rstrip(",") if "," in text else text
