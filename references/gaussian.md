# Gaussian 16 C.01 的个人 CPU 模板与本地 scratch

先在 yskit 选择 Gaussian → 安装到个人目录，在当前目录复制 CPU 模板。作业以 sbatch sub_gaussian_8173m.sh 自己的输入.gjf 提交。当前运行器限定单节点、1 task、56 CPU，每一个 Link1 段都需显式 %NProcShared=56 与 %Mem（以 180G 模板为例可用 160GB，留出开销）。保持 %Chk 所需的结果持久化，临时积分文件用节点本地 scratch，避免在输入里指定 %RWF、%Int 或 %D2E。

比同方法、同基组、同几何的 Elapsed time、收敛和 Normal termination。历史 GPU/28 线程数据用于理解方法与规模，不能直接复制到当前公开模板。[Gaussian 实测及个人模板](https://yuansuan.top/docs/compute-bench-gaussian/)

## Gaussian 的临时文件与续算

Gaussian 使用节点 /tmp 上的作业专属目录，建议在输入开头写 `%Chk=文件名.chk`，把检查点保存在提交目录。

启动前和运行中检查临时盘，运行期间每 2 秒检查一次。可用空间降至 30 GiB 时警告一次，剩余不超过 20 GiB 时拒绝启动或停止本次计算。作业正常结束、报错或取消均尝试清理自己的临时目录。强制中断遗留的新版目录由 CPU 节点定时复查，首次确认空闲满 30 分钟后才可能回收。请勿将需要续算的文件放到临时目录。

如果出现本地盘空间不足，请向技术支持提供作业号和节点名。不要清空 /tmp。预留线是定期检查的停止条件，无法限制一次性大写入。
