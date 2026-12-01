# m54差异与证据
今天的学习依旧是围绕着具体实践展开，实践目录不在当前根目录，而是在*~/stu/found_0*中。因为这是本来就已经存在的项目，所以这次的实践涉及到的文件比较稀碎，下面是ai对各个文件在今天学习中的位置

ai generate
```
这次实践实际位于 `~/stu/found_0`，承接 M53 的一次性随机对照。各文件在今天学习中的位置如下：

- `data/*.csv`：上游原始材料。每只股票按日期排列的收盘价；本次用它们为每只股票枚举“结束后仍有完整 20 日”的候选窗口。
- `analysis/data/pattern_hits.csv`：形态识别与分析之间的桥梁。每行代表一次命中，提供命中组样本的来源。
- `analysis/forward_returns/forward_returns.py`：上游收益计算。以形态结束日收盘价为基准，算出每次命中后 1-20 个交易日的累计收益。
- `analysis/forward_returns/output/forward_return_paths.csv`：本次检验的直接输入。按股票提取有效的 `ret_20`，得到每只股票的有效命中数与命中中位数。
- `analysis/random_control/`：M53 的一次随机对照。今天把它改造成按股票、按命中数、可重复多次的对照抽样。
- `analysis/evidence_test/plan.md`：我今天先写下的主张、比较基线、主要指标和判断边界；固定口径的学生证据。
- `analysis/evidence_test/evidence_test.py`：蒙特卡洛重复抽样脚本。每轮按每只股票的有效命中数从候选池无放回抽样，先取股票内中位数，再对 18 只股票等权取中位数；只输出数值，不作判断。
- `analysis/evidence_test/output/random_baseline_<seed>.csv`：每个种子 5,000 轮的全场随机中位数分布，用来判断观察差异在对照分布中的位置。
- `analysis/evidence_test/output/seed_comparison.csv`：两个种子的五项数值汇总：H、median(C)、差异、`C <= H` 的比例，以及三档阈值是否达到。
- `analysis/evidence_test/output/random_baseline_vs_hits.png`：随机基线分布与命中组中位数 H 的对照图；绘图脚本临时使用，未保留。
- `analysis/evidence_test/conclusion.md`：我根据实际输出写下的结果、判断和证据边界，特别是同股重叠窗口带来的限制。
- `analysis/README.md`：约定分析目录的组织方式；`evidence_test/` 按同样的结构存放代码、说明和输出。
```
