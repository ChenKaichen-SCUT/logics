# 第五轮复现与研究记录

基线为 [fa77874](https://github.com/ChenKaichen-SCUT/logics/tree/fa77874ddd1047868c9fe6f213bb928173ec5d2a)。只运行 work5 下本轮新增程序。对旧材料的机器读取限于 [15 元表](../work4/table15.tsv)、[八缺陷代表](../work/certificates.tsv) 和 [旧标记清单](../work4/heavy.tsv)。由旧文稿引入的有限覆盖引理仍是前提。原始外来稿不作为程序输入。

## 最短复核路径

在仓库根目录，Python 3.13.12，python-sat 1.9.dev2，启用断言。C++ 用 Ubuntu 的 g++ 15.2.0、C++17 和 OpenMP。本次在 Windows 下调用 WSL Ubuntu 编译。以下命令直接检验保存的证书、覆盖和小例，不需要编译器。

~~~sh
python -B work5/growth_check.py
python -B work5/reduction.py
python -B work5/verify16.py --sat
~~~

最后一条命令不读生成器和临时枚举文件。它从 patterns16.tsv、counts16.tsv、cert16.tsv 出发，核对候选支撑总数、同构互斥、每个编辑的旧布尔赋值条件、所有修后括号值，并逐形状找遗漏。省略 --sat 会跳过排漏，不足以单独核查残余分类的完整性。结构消元的前提与证明见 [g16.md 第 4 节](g16.md)。[核验输出](verify16.txt)

## 隔离重建

在有上述编译器的环境运行。Windows 默认 WSL 发行版名称为 Ubuntu。Linux 直接调用 g++。

~~~sh
python -B work5/recheck.py
~~~

该命令在 work5/tmp/ 中创建一次性副本，复制本轮源码与三份静态输入，重新产生 TSV 和文本输出，逐一与保存结果比较，按文本处理换行差异。[本轮完整输出](recheck.txt)

如需手工重建，进入 work5，在有 g++ 的 Linux shell 逐行运行。手工路径将在当前目录写入本轮的派生文件。先检查四槽及以下的直接枚举结果，再处理大形状。

~~~sh
mkdir -p tmp/all
python3 -B shapes16.py
g++ -std=c++17 -O3 -fopenmp enumerate16.cpp -o tmp/enumerate16
OMP_NUM_THREADS=6 ./tmp/enumerate16 0 214 > tmp/pilot.txt
python3 -B pilot.py
OMP_NUM_THREADS=6 ./tmp/enumerate16 215 1513 > tmp/main.txt
python3 -B certify16.py
python3 -B verify16.py --sat
python3 -B reduction.py
python3 -B growth_check.py
python3 -B copies.py
python3 -B witness.py
~~~

两个 PDF 在 work5/ 内分别使用 TeX Live 2026 编译。编译无需运行数学核验。

~~~sh
pdflatex -halt-on-error paper.tex
pdflatex -halt-on-error paper.tex
xelatex -halt-on-error summary.tex
xelatex -halt-on-error summary.tex
~~~

## 文件约定

- [形状](patterns16.tsv) 每行是编号、活跃数、处理方式和带类型的输入集。Aij 表示 $i(ij)\ne ij$ 的单向箭头，Bij 双向，Tijk、Uijk 表示三种括号值分别有二种或三种。点名为单个小写十六进制数字。lemma 行只做结构处理。check 行做完整分类。形状编号从 0 开始。
- [计数](counts16.tsv) 每行是形状编号、稳定子阶、该固定标号形状的表数和同构类数。临时 C++ 标准输出为编号、活跃数、表数和搜索节点数，线程完成次序可变。固定形状的所有合法填法暂存 tmp/all/，核验器无需这些文件。
- [证书](cert16.tsv) 每行是形状编号、活跃数 $m$、旧表严格上三角行序编码和若干编辑。标签 $0,\ldots,m-1$ 活跃，$m$ 为单位，$m+1$ 为零。每个编辑前三字符为两端和新值，改零时再附两字符标出原零见证。例如编号 948 下的 04701 表示改 04 到零 7，旧零见证为 01。所有编辑同时施行，在原表上测试合法性。
- copy16、copy20 文件名的数字指缺陷。witness69 指阶数。table、fixed、failures 分别给原表、同域半格、全体有序失败及两括号值。首行和首列是标签。$u$ 的活跃副本写作 u_1，核点额外副本在标签后接数字。
- SAT 采用 PySAT 的 CaDiCaL 1.9.5 接口。一个反例模型足以否定覆盖。所有未覆盖模型排除的证据仍需运行该编码，未生成独立可检查的证明轨迹。生成、直接布尔求值和排漏由同一轮 AI 撰写的不同程序完成，属于实现层面的交叉核验。

## 输入保全与贡献

只读核对研究指引、八页 PDF 和对应 TeX。原件保持在原位置，不随本轮提交重发。原始 SHA-256 如下。

| 文件 | SHA-256 |
|---|---|
| repair-growth.tex | 2b951e0d9a8dbbf96442feda8cf354a6fe58b3fc9709488a24144b90120c5882 |
| repair-growth.pdf | bf8d54382bad93b0159d513d9cc4ca6d3bb8ff7827eddd187ece4273b5e26975 |
| work5-review.md | ce5878ee0d10112f71a68cb792cfea2997408ad4a5f651cf822687da99169fb5 |

用户提出问题、提供起始材料、指定审查重点并决定研究范围。根据用户确认，早期保核笔记与十二缺陷补稿由 ChatGPT 推导和撰写，早期程序的具体执行者未单独核实。此次增长笔记也为用户提供的 ChatGPT 草稿。共享核构造、射影拟群的行估计、复制与条件归约的基本思路来自该稿。它们均为项目内研究材料。

本轮 AI 另作数学审查、反例搜索、文献检索、计费不等式重写、一般群子集行引理、复制表普通距离证明、孤立集消元、十六缺陷残余分类、见证与论文编写。程序执行了本轮有限核验和重建。独立重建指另写论证或实现，不能等同于另一个研究团队的同行评审。没有向外部人员发送稿件。
