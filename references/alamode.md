# ALAMODE 的力常数拟合与声子求解

按阶段选择对应模板。alm 的 suggest 产生位移图样，DFT 力计算按位移分目录提交，alm 的 optimize 拟合力常数，anphon 用拟合结果计算声子。先确认各自可用的 MPI/线程布局。比较拟合时固定结构、力数据、单位与拟合条件。比较声子求解时固定力常数和 q 网格，分别读耗时和声子结果。[位移、力常数拟合与独立检查](https://yuansuan.top/docs/alamode-force-constants-practical/)
