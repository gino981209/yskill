# DPGEN2 0.1.0

在 login01 运行 `yskit`，选择「机器学习势 → DPGEN2 → 0.1.0 → 生成主动学习工作流」，按提示生成 dpgen2-work。检查账号、训练后端、模型数、训练与探索分区、VASP 版本及标注分区。模型训练和标注可选 CPU、P100、V100，向导的探索阶段使用配套的 P100 或 V100 版 LAMMPS。核时 GPU 走 hs，套餐 GPU 走相应 tc。每个 GPU 作业默认单卡，多个模型会分别排队。CPU 整节点从核时余额扣费。

    module load dpgen2/0.1.0
    dpgen2 -v
    yskit
    cd dpgen2-work
    cat README.md
    cat input.json
    cat train.json
    cat INCAR

用户须提供 init 下的 deepmd/npy 标注数据和 POSCAR。按 type_map.raw 核对元素顺序、质量和赝势，使用 vim 修改训练步数、探索温度和时长、偏差阈值、最大迭代轮数、每轮标注上限及 INCAR。配置含绝对路径，换工作目录重新生成。

    bash check.sh
    bash run.sh

主控在 login01 的 screen 中运行。各计算步骤通过 DPDispatcher 的 LocalContext 提交 Slurm。不要在登录节点直接运行训练或计算程序，不要让用户将 SSH 密钥、云端账号等填入配置。保留原有 DP-GEN 任务的配置和版本。

在同一目录执行 squeue -u "$USER" 及 sacct，按实际 ID 用 dpgen2 status input.json 工作流ID 和 cat 工作流ID/status。每轮 iter-XXXXXX--collect-data/workdir 下是回流数据。核查 lcurve.out、model_devi.out 及 OUTCAR。流程标记 Succeeded 只表示工作流执行成功，达到轮数上限也可能结束，判断模型质量还需要测试集与物理量验证。重启前检查存活主控和 Slurm 残余作业。详情见 /public/software/dpgen2/0.1.0/README.md。
