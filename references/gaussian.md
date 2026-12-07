# Gaussian 16 C.01 的个人 CPU 模板与本地 scratch

先在 yskit 选择 Gaussian → 安装到个人目录，在当前目录复制 CPU 模板。作业以 sbatch sub_gaussian_8173m.sh 自己的输入.gjf 提交。当前运行器限定单节点、1 task、56 CPU，每一个 Link1 段都需显式 %NProcShared=56 与 %Mem（以 180G 模板为例可用 160GB，留出开销）。保持 %Chk 所需的结果持久化，临时积分文件用节点本地 scratch，避免在输入里指定 %RWF、%Int 或 %D2E。

比同方法、同基组、同几何的 Elapsed time、收敛和 Normal termination。历史 GPU/28 线程数据用于理解方法与规模，不能直接复制到当前公开模板。[Gaussian 实测及个人模板](https://yuansuan.top/docs/compute-bench-gaussian/)
