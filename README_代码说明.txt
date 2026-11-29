PLS-SEM 代码整理包
=================

文件夹结构
----------
01_模型估计
- PLS_SEM_code_extracted.py：按当前名称整理的完整 PLS-PM/PLS-SEM 估计脚本。模型结构为六项驱动因素 -> VDI，以及六项驱动因素 + VDI -> CEI。Energy efficiency 使用 Electric efficiency 列；Tech money 和 Tech staff 组成 Mode B 形成性构念。包含 5,000 次 bootstrap、路径系数、间接/总效应、R²、外部权重和 VIF 输出。
- reestimate_pls_sem_final.py：当时实际用于估计的原始主脚本，保留原始构念标签，可用于核对历史输出。

02_辅助统计分析
- compute_pls_sem_assessment.py：辅助路径回归、稳健性和预测诊断；它不是 Plspm 库实现的 PLS-SEM 估计器。
- estimate_without_fossil.py：以标准化回归计算中介效应的辅助/对照脚本，不应当称为 PLS-SEM 主估计。

03_绘图代码
结构方程路径图、三行布局图、效应分解图和版式调整脚本。

04_报告生成与文档处理
分析报告、补充材料 Word 内容和 Markdown/PDF 处理脚本。

运行前需要
----------
1. 将数据文件 4城.xlsx 放在脚本所设定的位置，或修改脚本中的 DATA 路径。
2. 主估计脚本依赖 Python、pandas、numpy、statsmodels 和项目本地 plspm 包。原始主脚本将 plspm 搜索路径设为 E:\Administrator\Documents\_codex_plspm_runtime；换电脑后请改成对应安装位置。
3. 工作簿现有 Electric efficiency 列作为模型观测变量；该指标定义为总电量/GDP。工作簿中另一个 Energy efficiency 列（化石燃料占比）不进入当前模型。
4. PLS_SEM_code_extracted.py 保留了此前复现结果时的 Excel 第 82 行数值覆盖语句。若使用已更新的数据，应先检查并按需删除该语句，避免重复覆盖。
5. 代码包不包含原始 Excel 数据、模型输出表格或图像，只包含源代码与本说明。

典型运行
--------
python PLS_SEM_code_extracted.py

注意：部分绘图/报告脚本引用原工作目录中的结果 CSV、Markdown 或图像；迁移到新电脑时需同步相应输入文件并更新脚本路径。
