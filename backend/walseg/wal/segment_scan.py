"""段文件顺序扫页。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from walseg.wal.constants import PAGE_SIZE
from walseg.wal.ownership import cross_volume_code, declared_owner, formal_readable
from walseg.wal.page_codec import PageCodecError, WalPage, decode_page, summarize_records


@dataclass(slots=True)
class PageScanRow:
    index: int
    offset: int
    ok: bool
    code: str | None
    page: WalPage | None


def scan_segment_bytes(data: bytes, strict_crc: bool = True) -> list[PageScanRow]:
    rows: list[PageScanRow] = []
    if not data:
        return rows
    if len(data) % PAGE_SIZE != 0:
        extra = len(data) % PAGE_SIZE
        data = data[: len(data) - extra]
    for index, offset in enumerate(range(0, len(data), PAGE_SIZE)):
        chunk = data[offset : offset + PAGE_SIZE]
        try:
            page = decode_page(chunk, strict_crc=strict_crc)
        except PageCodecError as exc:
            rows.append(
                PageScanRow(index=index, offset=offset, ok=False, code=exc.code, page=None)
            )
            continue
        # walseg-15：解码通过但页属隔离卷，在正式卷扫描视图中按串卷硬拒，
        # 与 strict_crc 无关——归属口径不允许被宽松开关绕过。
        cross_code = cross_volume_code(page.header.page_type, page.header.flags)
        if cross_code is not None:
            rows.append(
                PageScanRow(index=index, offset=offset, ok=False, code=cross_code, page=None)
            )
            continue
        rows.append(PageScanRow(index=index, offset=offset, ok=True, code=None, page=page))
    return rows


def scan_segment_file(path: Path, strict_crc: bool = True) -> list[PageScanRow]:
    return scan_segment_bytes(path.read_bytes(), strict_crc=strict_crc)


def scan_to_api(rows: list[PageScanRow]) -> list[dict]:
    payload: list[dict] = []
    for row in rows:
        if row.ok and row.page is not None:
            header = row.page.header
            owner = declared_owner(header.page_type, header.flags)
            payload.append(
                {
                    "index": row.index,
                    "offset": row.offset,
                    "ok": True,
                    "page_type": header.page_type,
                    "epoch": header.epoch,
                    "lsn": header.lsn,
                    "flags": header.flags,
                    "owner": owner,
                    "formal_readable": formal_readable(header.page_type, header.flags),
                    "crc_ok": row.page.crc_ok,
                    "records": summarize_records(row.page.records),
                }
            )
        else:
            payload.append(
                {
                    "index": row.index,
                    "offset": row.offset,
                    "ok": False,
                    "owner": None,
                    "formal_readable": False,
                    "error_code": row.code,
                }
            )
    return payload


def stream_completeness(rows: list[PageScanRow]) -> dict:
    """流级齐套口径：与 ownership.completeness_green 同账。

    混列/串卷/任何坏页存在时齐套灯必须熄灭，前端不得自行另算绿灯。
    """
    total = len(rows)
    rejected = sum(1 for row in rows if not row.ok)
    return {
        "total_pages": total,
        "rejected_pages": rejected,
        "formal_readable_pages": sum(1 for row in rows if row.ok),
        "completeness_green": total > 0 and rejected == 0,
    }
