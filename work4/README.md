# 十二个失败时的修复距离及后续研究

[英文论文 PDF](paper.pdf) · [LaTeX 源码](paper.tex) · [补充稿审查](g12_review.md) · [文献查新](novelty_review.md) · [模拟审稿](referee_report.md) · [后续研究详解](further.md)

计 $D$ 为所有有序三元组上的结合失败数，允许重复。修后仍须交换、幂等，在原集合上取半格。每个改变的非对角无序对计一次。$g(k)$ 固定 $D=k$，对所有有限阶取普通距离上确界。

| 结论 | 位置和依赖 |
|---|---|
| $k_\infty=24$，可实现的 $k$ 中仅 $k<24$ 或 $k=26$ 有界 | §§2–6，纯数学。旧分类和本轮枚举均不参与 |
| $k_1=12$ | 排除十以内依赖附录 A 的旧引理，越界有纸笔例子 |
| $g(12)=5$ | §7，旧低缺陷引理及新十二缺陷分类。16 元例的普通下界独立手证 |
| $g(14)=3$ | §9.1，另用 1570 类证书及 291 条重端标记，附录 C |
| $D=12$ 普通距离五的最小阶为 14 | §§9.2–9.3，排除更小阶用十二缺陷分类，再作下集计数 |
| $D=24$ 保核不可修复的最小阶为 15 | §9.4，排除更小阶用 3437 条标记的分析。见证本身可直接检查 |
| 最坏保核代价 | §§7.1、9.5，允许商内已有多层核作用，仅展开底零为核内理想 |

**“五对唯一”是最短通用证书的唯一类型。** 只问是否有某份五对证书会得到错误结论，见 [四活跃点反例](audit12.txt)。[六元反例](counterexample.txt) 则针对不加外部地址条件的一步消去猜想。没有给出完全免有限分类的十二缺陷上界。

## 核验

在仓库根目录运行，Python 3.13.12、python-sat 1.9.dev2，保留断言。以下新程序均不运行旧研究程序。两份旧数据分别读取 work/certificates.tsv 和 work2/certificates10.tsv。原始外来压缩包仅用于可选的转码和原程序重建，详见审查报告。

~~~sh
python -B work4/recheck.py
mkdir -p work4/tmp
g++ -std=c++17 -O3 work4/count14.cpp -o work4/tmp/count14
python -B work4/verify_new.py work4/tmp/count14
~~~

第一行在隔离临时目录中复制已给的输入，重建和比对本轮数据与脚本输出，见 [日志](recheck.txt)。后三行在有 g++ 的环境复查逐形状计数，见 [第二份日志](verify_new.txt)。本轮实际使用 WSL Ubuntu、g++ 15.2.0、Python 3.14.4 执行该独立复核，不需要 PySAT。只做主要检查可独立执行以下命令。

~~~sh
python -B work4/audit.py
python -B work4/audit.py 14
python -B work4/direct.py
python -B work4/verify_new.py
~~~

| 程序 | 作用及主要数据 |
|---|---|
| extract12.py、audit.py | 从原包可选转码。独立直查证书，按标号覆盖构造形状，SAT 排漏。cert12.tsv、cert14.tsv 和 audit12.txt、audit14.txt |
| generate14.py、count14.cpp、verify_new.py | SAT 生成十四缺陷证书，另以多重集形状、C++ 强制填表、Horn 证书复查。后者还核对两个标记列表 |
| weighted.py、heavy.py | 读取旧代表，分别生成 weighted.tsv、heavy.tsv。后者保留一个有纸笔分析的例外 |
| examples.py、direct.py | 生成并独立核验十四元和十五元见证。table14.tsv、failures14.tsv、fixed14.tsv、table15.tsv、failures15.tsv。文件编号是阶数 |
| extension_test.py、layers.py | 单层极端扩张及含额外核点版本的反驳检查 |
| small_order.py、structural.py、counterexample.py | 检查小阶代价模板、孤立坏集规则、无条件猜想的最小失败样本 |

证书每行依次给普通标签数 $m$、严格上三角和空格分开的编辑。输入和输出均为单字符，A 为 10。单位 $m$，零 $m+1$。编辑前三位是两个端点和目标，若改零，随后两位给旧零见证。weighted.tsv 前五列为像内缺陷、$m$、编码、单个重端和提升和。heavy.tsv 前四列为像内缺陷、$m$、编码和三个重端。每一记录只代表固定标号的代表与指定标记。

论文用 TeX Live，进入 work4/ 后运行两次 pdflatex -halt-on-error paper.tex。未作机器形式化。计算机辅助引理中的不可满足性仍以所列编码、求解器和独立计数实现为可信基础。

## 贡献与范围

用户给出课题、研究规范、旧项目与外来材料。基线为 [5248f73](https://github.com/ChenKaichen-SCUT/logics/tree/5248f73ff7e08b3681cbb01a7dae651372fcc0e3)。十二缺陷上界的方案、原始分类证书、16 元例及单层最坏扩张定理来自用户交付的 g12 补稿，作者身份未核实。AI 负责本轮数学审查、另写核验、检索、整合、第五阶段推导和代码。程序给出有限覆盖、编辑合法性和反驳检查。不存在外部审稿背书，没有优先权声明。旧项目中的保核笔记及旧证书另列于论文的出处说明。

后续一问是能否去掉十二缺陷上界中剩余的有限分类。
