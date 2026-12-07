# ORCA 6.1.1 的进程与每进程内存

选 8173M CPU 脚本，真实输入名写在 INPUT。使用 orca-run 只启动一次，由 ORCA 调度 MPI 子模块。模板使用整节点 56 核，以 %pal nprocs 56 end 和显式 %maxcore 配套。%maxcore 是每个进程的 MB，例如 2500×56 约 140000 MB，另须给 MPI、积分和系统留空间。

看 TOTAL RUN TIME、ORCA TERMINATED NORMALLY、最终能量和峰值内存。比较独立分子批次时记录整批吞吐，避免把 MPI 驱动重复启动。[ORCA 指南](https://yuansuan.top/docs/orca/)
