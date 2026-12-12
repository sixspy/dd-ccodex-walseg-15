"""切口 15 · 页型 0xaf · 隔离卷与正式卷混读。

主链路「隔离与正式混列禁亮齐套绿」。
拍板口径：甲路径——归属标志字节错译/串卷页当场硬拒且不留草稿，
隔离卷与正式卷视图严格分账，正式侧零增混入。
检测真源见 :mod:`walseg.wal.ownership`，齐套灯真源见
:func:`walseg.store.volume_stats.volume_dashboard`。
"""

CUT_ID = 15
PAGE_TYPE = 0xaf
SLUG = 'mix_read_quarantine'
TITLE = '隔离卷与正式卷混读'
SYMPTOM = '隔离段与正式段混列仍可读'
H3_AXIS = "拒页 vs 隔离页卷"

POLICY = "hard_reject_no_draft"


def wired() -> bool:
    return True
