"""Penentuan status build dari exit code, penanda, dan diagnostic. Tidak menyimpulkan sukses hanya dari tulisan di log."""
from __future__ import annotations

from typing import Optional

from .models import ERROR_SEVERITIES
from .normalize import Finding

STATUSES = ["BUILD_SUCCESS", "BUILD_SUCCESS_WITH_WARNINGS", "BUILD_FAILED", "TEST_FAILED", "PARTIAL_SUCCESS", "UNKNOWN"]


def determine_status(findings: dict[str, Finding], markers_by_log: dict[str, list], cli_exit: Optional[int]) -> dict:
    errs = [f for f in findings.values() if f.primary.severity in ERROR_SEVERITIES]
    test_errs = [f for f in errs if f.primary.category in ("TEST_FAILURE", "TEST_TIMEOUT")]
    non_test_errs = [f for f in errs if f not in test_errs]
    warns = [f for f in findings.values() if f.primary.severity in ("WARNING", "DEPRECATED")]
    succ = [(log, m) for log, ms in markers_by_log.items() for m in ms if m["kind"] == "success"]
    fail = [(log, m) for log, ms in markers_by_log.items() for m in ms if m["kind"] == "failure"]
    exits = [(log, m) for log, ms in markers_by_log.items() for m in ms if m["kind"] == "exit_code"]
    evidence: list[str] = []
    for log, m in (fail[:2] + succ[:2] + exits[:2]):
        evidence.append(f"{log}:{m['line']} {m['text']}")

    def failed_status() -> str:
        return "TEST_FAILED" if test_errs and not non_test_errs else "BUILD_FAILED"

    if cli_exit is not None:
        evidence.insert(0, f"exit code dari pengguna (--build-exit-code): {cli_exit}")
        if cli_exit != 0:
            return {"status": failed_status(), "certainty": "confirmed", "evidence": evidence,
                    "note": "Exit code non-nol dari proses build."}
        if errs:
            return {"status": "PARTIAL_SUCCESS", "certainty": "uncertain", "evidence": evidence,
                    "note": "Exit code 0 tetapi log memuat error; log mungkin berasal dari proses lain atau sebelumnya."}
        return {"status": "BUILD_SUCCESS_WITH_WARNINGS" if warns else "BUILD_SUCCESS", "certainty": "confirmed",
                "evidence": evidence, "note": "Exit code 0 dan tidak ada error pada log."}
    nonzero = [e for e in exits if e[1]["code"] != 0]
    if errs or fail or nonzero:
        if succ and not errs:
            return {"status": "PARTIAL_SUCCESS", "certainty": "uncertain", "evidence": evidence,
                    "note": "Log memuat penanda sukses dan gagal sekaligus tanpa diagnostic error; sinyal bertentangan."}
        return {"status": failed_status(), "certainty": "inferred", "evidence": evidence,
                "note": "Disimpulkan dari isi log (tanpa exit code proses)."}
    if succ:
        return {"status": "BUILD_SUCCESS_WITH_WARNINGS" if warns else "BUILD_SUCCESS", "certainty": "uncertain", "evidence": evidence,
                "note": "Hanya berdasar penanda sukses pada log; log bisa berasal dari proses sebelumnya. Berikan --build-exit-code untuk memastikan."}
    return {"status": "UNKNOWN", "certainty": "uncertain", "evidence": evidence,
            "note": "Tidak ada penanda sukses/gagal maupun exit code pada log yang dibaca."}
