# VASPKIT 的交互分析与批处理

小体系的结构、k 路径与结果查看可在登录节点加载 vaspkit 后交互操作。给用户说明实际菜单号、需要准备的输入与生成文件。多体系并发或大文件分析使用 Slurm，各 worker 使用独立目录。本站 8173M 四份 k 路径输入在 1 个 worker 时为 6.5103 份/秒，4 个 worker 时降至 0.06589 份/秒，先用同一批输入计时再选并发数。[VASPKIT 功能与实例](https://yuansuan.top/docs/vaspkit/) · [独立输入批处理实测](https://yuansuan.top/docs/compute-bench-batch/)
