# phono3py 的力常数与热导率

分别记录位移力计算、力常数生成与热输运求解的时间。用同一套二、三阶力常数、q 网格、温度和展宽来比较并行布局。从同一求解方法起测，再单独比较 RTA 与直接 LBTE 的耗时、内存和热导率张量。结果可在 kappa HDF5 文件中读取。[同网格下对照 RTA 与 LBTE](https://yuansuan.top/docs/phono3py-rta-lbte/)
