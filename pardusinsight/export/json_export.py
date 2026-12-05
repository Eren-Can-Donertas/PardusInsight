"""JSON raporu: meta veri, ayarlar, özet istatistikler, uyarılar ve örnekler.

Aynı biçim "kayıt yeniden analizi" için de okunur (scenarios/ klasöründeki
önceden kaydedilmiş sentetik senaryolar bu biçimdedir). Raporda kullanıcı adı
veya makine adı bulunmaz.
"""
from __future__ import annotations

import json
import math
import os
import platform
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Optional, Sequence

from .. import APP_NAME, __version__
from ..analysis.windows import mean
from ..core.formatting import fmt_iso
from ..core.models import (SAMPLE_METRIC_FIELDS, SAMPLE_UNITS, Alert, SystemSample,
                           alert_from_dict, alert_to_dict, sample_from_dict, sample_to_dict)
from .atomic import atomic_write

REPORT_SCHEMA = "pardusinsight.report"
REPORT_SCHEMA_VERSION = 1

SUMMARY_METRICS = (
    "cpu_percent", "mem_used_percent", "mem_available_percent", "swap_used_percent",
    "swap_in_pages_per_s", "swap_out_pages_per_s", "major_faults_per_s",
    "disk_read_bytes_per_s", "disk_write_bytes_per_s", "disk_busy_percent", "load1",
)


#: Kabul edilen zaman damgası aralığı (Unix sn, 1970–5138). Dışındaki değerler
#: time.localtime() ve zaman pencereleri için anlamsızdır.
MAX_TIMESTAMP = 1e11
#: Ölçüm değerleri için üst sınır (mutlak değer). En büyük gerçek alan, açılıştan beri
#: kümülatif disk baytıdır; 1e18 B (~888 PiB) bunun çok üstündedir. 1e308 civarı sonlu
#: değerler özet hesabında (fsum) ve grafik ekseninde taşma hatasına yol açıyordu.
MAX_METRIC_VALUE = 1e18
#: Kayıt dosyası sınırları. Uygulamanın üretebileceği en büyük kayıt 240 dk × 0,2 sn = 72.000
#: örnektir; çok daha büyük bir dosya arayüzü dakikalarca dondurup GiB'larca bellek tüketiyordu.
MAX_REPORT_BYTES = 256 * 1024 * 1024
MAX_REPORT_SAMPLES = 100_000


class ReportError(ValueError):
    """Rapor dosyası okunamadı veya biçimi geçersiz."""


@dataclass
class ReportData:
    samples: List[SystemSample]
    alerts: List[Alert]
    settings: Dict[str, Any] = field(default_factory=dict)
    meta: Dict[str, Any] = field(default_factory=dict)


def _os_pretty_name() -> Optional[str]:
    try:
        with open("/etc/os-release", "r", encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("PRETTY_NAME="):
                    return line.split("=", 1)[1].strip().strip('"')
    except OSError:
        return None
    return None


def system_info() -> Dict[str, Any]:
    return {
        "os": _os_pretty_name(),
        "kernel": platform.release(),
        "machine": platform.machine(),
        "python": platform.python_version(),
    }


def summarize(samples: Sequence[SystemSample]) -> Dict[str, Any]:
    metrics: Dict[str, Any] = {}
    for name in SUMMARY_METRICS:
        values = [float(v) for v in (getattr(s, name) for s in samples) if v is not None]
        if values:
            metrics[name] = {"min": round(min(values), 2), "mean": round(mean(values) or 0, 2),
                             "max": round(max(values), 2), "count": len(values)}
    return {
        "sample_count": len(samples),
        "start": fmt_iso(samples[0].timestamp) if samples else None,
        "end": fmt_iso(samples[-1].timestamp) if samples else None,
        "duration_s": round(samples[-1].timestamp - samples[0].timestamp, 1) if samples else 0,
        "metrics": metrics,
    }


def build_report(samples: Sequence[SystemSample], alerts: Sequence[Alert],
                 settings: Optional[Mapping[str, Any]] = None, source: str = "unknown",
                 include_system_info: bool = True) -> Dict[str, Any]:
    by_rule: Dict[str, int] = {}
    for a in alerts:
        by_rule[a.rule_id] = by_rule.get(a.rule_id, 0) + 1
    summary = summarize(samples)
    summary["alert_count"] = len(alerts)
    summary["alerts_by_rule"] = by_rule
    now = time.time()
    return {
        "schema": REPORT_SCHEMA,
        "schema_version": REPORT_SCHEMA_VERSION,
        "generator": {"name": APP_NAME, "version": __version__},
        "created_at": fmt_iso(now),
        "created_at_epoch": round(now, 3),
        "source": source,
        "is_synthetic": "synthetic" in source,
        "system": system_info() if include_system_info else {},
        "units": dict(SAMPLE_UNITS),
        "settings": dict(settings or {}),
        "summary": summary,
        "alerts": [alert_to_dict(a) for a in alerts],
        "samples": [sample_to_dict(s) for s in samples],
    }


def write_json_report(path: str, report: Mapping[str, Any], compact: bool = False) -> None:
    with atomic_write(path, newline="\n") as handle:
        if compact:
            json.dump(report, handle, ensure_ascii=False, separators=(",", ":"))
        else:
            json.dump(report, handle, ensure_ascii=False, indent=1)
        handle.write("\n")


def _check_time(value: float, what: str) -> None:
    if not (math.isfinite(value) and 0 <= value <= MAX_TIMESTAMP):
        raise ValueError(f"{what} geçerli bir zaman değil: {value!r}")


def _check_sample(sample: SystemSample, number: int) -> None:
    """NaN/sonsuz değerleri reddeder: bunlar grafik çiziminde uygulamayı çökertiyordu."""
    _check_time(sample.timestamp, f"{number}. örneğin zaman damgası")
    for name in SAMPLE_METRIC_FIELDS:
        value = getattr(sample, name)
        if value is not None and not math.isfinite(value):
            raise ValueError(f"{number}. örnekte '{name}' sonlu bir sayı değil")
        if value is not None and abs(value) > MAX_METRIC_VALUE:
            raise ValueError(f"{number}. örnekte '{name}' gerçekçi olmayan bir değer: {value!r}")
    for proc in (*sample.top_cpu, *sample.top_memory, *sample.top_io):
        for value in (proc.cpu_percent, proc.rss_bytes, proc.io_bytes_per_s):
            if value is not None and not (math.isfinite(value)
                                          and abs(value) <= MAX_METRIC_VALUE):
                raise ValueError(f"{number}. örnekteki süreç değeri geçersiz: {value!r}")


def _check_alert(alert: Alert, number: int) -> None:
    for value in (alert.window_start, alert.window_end, alert.first_seen, alert.last_seen):
        _check_time(value, f"{number}. uyarının zamanı")
    if alert.resolved_at is not None:
        _check_time(alert.resolved_at, f"{number}. uyarının çözülme zamanı")


def _object_list(data: Mapping[str, Any], key: str) -> List[Mapping[str, Any]]:
    items = data.get(key, [])
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        raise ValueError(f"'{key}' alanı nesne listesi olmalı")
    return items


def load_json_report(path: str) -> ReportData:
    """Raporu okur. Dosya ne kadar bozuk olursa olsun yalnızca ReportError fırlatır."""
    try:
        size = os.path.getsize(path)
    except OSError as exc:
        raise ReportError(f"Dosya okunamadı: {exc.strerror or exc}") from exc
    if size > MAX_REPORT_BYTES:
        raise ReportError(f"Dosya çok büyük ({size / 1024 / 1024:.0f} MiB; en çok "
                          f"{MAX_REPORT_BYTES // 1024 // 1024} MiB).")
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except OSError as exc:
        raise ReportError(f"Dosya okunamadı: {exc.strerror or exc}") from exc
    except json.JSONDecodeError as exc:
        raise ReportError(f"Geçersiz JSON (satır {exc.lineno}): {exc.msg}") from exc
    except UnicodeDecodeError as exc:
        raise ReportError("Dosya UTF-8 metin değil; PardusInsight raporu olamaz.") from exc
    except RecursionError as exc:
        raise ReportError("Geçersiz JSON: iç içe yapı çok derin.") from exc
    except ValueError as exc:  # ör. çok uzun tam sayı
        raise ReportError(f"Geçersiz JSON: {exc}") from exc
    if not isinstance(data, dict) or data.get("schema") != REPORT_SCHEMA:
        raise ReportError("Bu dosya bir PardusInsight raporu değil.")
    version = data.get("schema_version")
    if not isinstance(version, int) or version > REPORT_SCHEMA_VERSION:
        raise ReportError(f"Desteklenmeyen rapor sürümü: {version!r}")
    raw_samples = data.get("samples")
    if isinstance(raw_samples, list) and len(raw_samples) > MAX_REPORT_SAMPLES:
        raise ReportError(f"Kayıtta çok fazla örnek var ({len(raw_samples)}; en çok "
                          f"{MAX_REPORT_SAMPLES}).")
    try:
        samples = [sample_from_dict(s) for s in _object_list(data, "samples")]
        alerts = [alert_from_dict(a) for a in _object_list(data, "alerts")]
        for number, sample in enumerate(samples, 1):
            _check_sample(sample, number)
        for number, alert in enumerate(alerts, 1):
            _check_alert(alert, number)
    except (KeyError, TypeError, ValueError, OverflowError, AttributeError) as exc:
        raise ReportError(f"Rapor içeriği bozuk: {exc}") from exc
    samples.sort(key=lambda s: s.timestamp)
    meta = {k: v for k, v in data.items() if k not in ("samples", "alerts", "settings")}
    settings = data.get("settings")
    return ReportData(samples=samples, alerts=alerts,
                      settings=dict(settings) if isinstance(settings, dict) else {}, meta=meta)
