"""M55 小规模实验：训练期选三段模板，冻结后比较较晚时期。"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from pattern_adapter import features, causal_dedup

DATA = Path.home() / 'stu/found_0/data'
OUTPUT = Path(__file__).resolve().parent / 'output'
WINDOW = 20
HORIZON = 20
SEED = 55


def load_windows(paths, cutoff):
    rows = []
    for path in paths:
        frame = pd.read_csv(path, parse_dates=['date']).sort_values('date').reset_index(drop=True)
        if frame['date'].duplicated().any():
            raise ValueError(f'{path.name}: 日期重复')
        prices = frame['close'].to_numpy(dtype=float)
        dates = frame['date']
        for end in range(WINDOW - 1, len(frame)):
            start = end - WINDOW + 1
            x = features(prices[start:end + 1], 6, 13)
            future = end + HORIZON
            ret = prices[future] / prices[end] - 1 if future < len(frame) else np.nan
            label_date = dates.iloc[future] if future < len(frame) else pd.NaT
            period = 'train' if label_date <= cutoff else ('test' if dates.iloc[end] > cutoff and pd.notna(label_date) else 'gap')
            rows.append(dict(stock=path.stem, start=start, end=end, date=dates.iloc[end],
                             label_date=label_date, period=period, ret=ret, x=x))
    return rows


def signals(rows, template, scale, threshold):
    by_stock = {}
    for r in rows:
        score = float(np.linalg.norm((np.array(r['x']) - template) / scale))
        if score <= threshold:
            by_stock.setdefault(r['stock'], []).append({**r, 'score': score})
    # 全时间顺序处理，训练边界附近的信号也保留状态，不用未来收益过滤信号。
    return [r for group in by_stock.values() for r in causal_dedup(group)]


def compare(hits, pool, rounds=100, seed=SEED):
    """按股票匹配数量；随机窗口可能重叠，需作为局限报告。"""
    stocks = sorted({r['stock'] for r in hits})
    if not stocks:
        return None
    grouped_hits = {s: [r['ret'] for r in hits if r['stock'] == s] for s in stocks}
    grouped_pool = {s: np.array([r['ret'] for r in pool if r['stock'] == s]) for s in stocks}
    if any(len(grouped_pool[s]) < len(grouped_hits[s]) for s in stocks):
        raise ValueError('随机候选不足')
    observed = float(np.median([np.median(grouped_hits[s]) for s in stocks]))
    rng = np.random.default_rng(seed)
    values = [np.median([np.median(rng.choice(grouped_pool[s], len(grouped_hits[s]), replace=False))
                         for s in stocks]) for _ in range(rounds)]
    baseline = float(np.median(values))
    return dict(n=len(hits), stocks=len(stocks), hit_median=observed,
                baseline_median=baseline, difference=observed - baseline)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cutoff', default='2026-06-30', help='训练期最后可知收益日期')
    parser.add_argument('--stocks', type=int, default=4, help='按文件名排序取前 N 只；0 表示全部')
    parser.add_argument('--templates', type=int, default=12)
    parser.add_argument('--min-hits', type=int, default=8)
    parser.add_argument('--quantile', type=float, default=0.2, help='训练期距离分位数，用于固定信号阈值')
    args = parser.parse_args()
    if args.stocks < 0 or args.templates < 1 or args.min_hits < 1 or not 0 < args.quantile < 1:
        parser.error('stocks 须非负，templates 和 min-hits 须为正，quantile 须在 0 到 1 之间')
    paths = sorted(DATA.glob('*.csv'))
    if args.stocks:
        paths = paths[:args.stocks]
    rows = load_windows(paths, pd.Timestamp(args.cutoff))
    train = [r for r in rows if r['period'] == 'train']
    test = [r for r in rows if r['period'] == 'test']
    if len(train) < args.templates or not test:
        raise SystemExit('训练或测试数据不足，请检查截止日期和股票数量')
    x = np.array([r['x'] for r in train])
    scale = np.std(x, axis=0)
    scale[scale < 1e-8] = 1.0
    rng = np.random.default_rng(SEED)
    indices = rng.choice(len(train), args.templates, replace=False)
    results = []
    for index in indices:
        template = x[index]
        distances = np.linalg.norm((x - template) / scale, axis=1)
        threshold = float(np.quantile(distances, args.quantile))
        found = signals(rows, template, scale, threshold)
        train_hits = [r for r in found if r['period'] == 'train']
        if len(train_hits) < args.min_hits:
            continue
        result = compare(train_hits, train)
        results.append((result['difference'], int(index), threshold, template, result))
    if not results:
        raise SystemExit('没有模板达到最低有效命中数；请检查设定，不自动降低门槛')
    _, index, threshold, template, training = max(results, key=lambda item: item[0])
    final = signals(rows, template, scale, threshold)
    test_hits = [r for r in final if r['period'] == 'test']
    report = dict(settings=vars(args), window=WINDOW, horizon=HORIZON, seed=SEED,
                  stocks=[p.stem for p in paths], candidates_tested=len(indices),
                  candidates_eligible=len(results), template=template.tolist(),
                  template_source={'stock': train[index]['stock'], 'date': str(train[index]['date'].date())},
                  scale=scale.tolist(), threshold=threshold, train=training,
                  test=compare(test_hits, test), test_hits=len(test_hits),
                  limitation='随机窗口可重叠；测试数据之前已参与探索；本实验不等于实际交易。')
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / 'fit_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
