"""M55 的形态表示：三段有符号变化与按时间执行的去重。"""

import numpy as np


def features(prices, t1, t2):
    """以窗口首价归一化各段拟合直线的变化；三段共用断点。"""
    y = np.asarray(prices, dtype=float)
    if not (0 < t1 < t2 < len(y) - 1) or not np.isfinite(y).all() or y[0] <= 0:
        raise ValueError('价格或分段位置无效')
    out = []
    for segment in (y[:t1 + 1], y[t1:t2 + 1], y[t2:]):
        slope = np.polyfit(np.arange(len(segment)), segment, 1)[0]
        out.append(float(slope * (len(segment) - 1) / y[0]))
    return tuple(out)


def causal_dedup(candidates, overlap_ratio=0.7):
    """同日先比较分数；后日候选不能撤销已记录信号。端点均含。"""
    if not 0 < overlap_ratio <= 1:
        raise ValueError('overlap_ratio 须在 (0, 1]')
    ordered = sorted(candidates, key=lambda c: (c['end'], c['score'], c['start']))
    kept = []
    last_day = None
    for candidate in ordered:
        start, end = candidate['start'], candidate['end']
        if start > end:
            raise ValueError('窗口起点晚于终点')
        if end == last_day:
            continue
        duplicate = any(
            max(0, min(end, old['end']) - max(start, old['start']) + 1)
            >= overlap_ratio * min(end - start + 1, old['end'] - old['start'] + 1)
            for old in kept if old['end'] >= start
        )
        if not duplicate:
            kept.append(candidate)
            last_day = end
    return kept
