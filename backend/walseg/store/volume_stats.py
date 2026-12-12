"""段卷统计面板数据。

walseg-15：分列齐套灯只允许由本模块经 ownership.completeness_green 计算，
隔离卷台账（quarantine_rows）、正式段卷列表（segment_files）、齐套标签三处同源。
"""

from __future__ import annotations

from typing import Any

from walseg.store.repos import QuarantineRepo, SegmentRepo, VolumeRepo
from walseg.store.sqlite_store import SqliteStore
from walseg.wal.ownership import completeness_green


def volume_dashboard(store: SqliteStore, vol_key: str) -> dict[str, Any] | None:
    vol_repo = VolumeRepo(store)
    vol = vol_repo.by_key(vol_key)
    if vol is None:
        return None
    volume_id = int(vol["id"])
    segments = SegmentRepo(store).list_for_volume(volume_id)
    quarantine = QuarantineRepo(store).list_for_volume(volume_id)
    formal_segments = [s for s in segments if s.get("formal_status") == "formal"]
    nonformal_segments = [s for s in segments if s.get("formal_status") != "formal"]
    formal_pages = sum(int(s.get("page_count") or 0) for s in formal_segments)
    mixed_pages = sum(int(s.get("page_count") or 0) for s in nonformal_segments)
    used = int(vol["used_pages"])
    quota = int(vol["quota_pages"])
    headroom = max(0, quota - used)
    # 甲路径下 pending_mixed 恒为 0：混列流当场硬拒，不产生待处理草稿。
    green = completeness_green(segments, quarantine, pending_mixed=0)
    return {
        "vol_key": vol_key,
        "shard_id": int(vol["shard_id"]),
        "quota_pages": quota,
        "used_pages": used,
        "headroom_pages": headroom,
        "segment_count": len(segments),
        "formal_page_estimate": formal_pages,
        "mixed_page_estimate": mixed_pages,
        "quarantine_rows": len(quarantine),
        # 分账计数：正式侧只统计 formal 段；隔离侧只统计隔离廊行，互不掺用。
        "formal_ledger_pages": formal_pages,
        "quarantine_ledger_rows": len(quarantine),
        "nonformal_segment_rows": len(nonformal_segments),
        # 唯一齐套口径，前端只许渲染不许重算。
        "completeness_green": green,
        "completeness_reason": _green_reason(green, nonformal_segments, quarantine),
        "status": vol["status"],
        "note": vol["note"],
    }


def _green_reason(
    green: bool, nonformal_segments: list[dict], quarantine: list[dict]
) -> str:
    if green:
        return "正式册无混收段且隔离廊清空，三处同账齐套"
    parts: list[str] = []
    if nonformal_segments:
        parts.append(f"正式段列表存在 {len(nonformal_segments)} 行非正式态段")
    if quarantine:
        parts.append(f"隔离廊挂账 {len(quarantine)} 行待值班核清")
    return "齐套灯保持熄灭：" + "；".join(parts)


def all_volume_cards(store: SqliteStore) -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    for vol in VolumeRepo(store).list_volumes():
        board = volume_dashboard(store, vol["vol_key"])
        if board is not None:
            cards.append(board)
    return cards


def quota_state(used: int, quota: int) -> str:
    if quota <= 0:
        return "unknown"
    ratio = used / quota
    if ratio >= 1.0:
        return "full"
    if ratio >= 0.85:
        return "warn"
    return "ok"


def narrate_quota(used: int, quota: int) -> str:
    state = quota_state(used, quota)
    if state == "full":
        return "段卷已达配额上限，新投喂将被拒绝"
    if state == "warn":
        return "段卷接近配额，请优先清理混收段"
    return "段卷配额充足"
