# REST 2026.1.1.6 的线程配置

ctrl.in 的 [ctrl] 中 num_threads 应等于脚本 --cpus-per-task，保持 --ntasks=1。

可在不同目录对照 14、28、56 线程，核对线程是否实际生效、最终能量与墙时。按整节点计费，少线程本身不降低每小时单价。[REST 水分子算例](https://yuansuan.top/docs/rest-water-cpu/)
