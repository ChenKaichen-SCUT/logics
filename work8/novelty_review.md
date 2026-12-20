# 第八轮查新及第七轮引文勘误

检索截至 2026 年 12 月 20 日。以下按问题假设和定理结论比对，检索空白不能证明优先权。未联系作者。第七轮文件原样保留。

## 先纠正问题编号

逐页查看 [ETP v2 第 64 页](https://arxiv.org/pdf/2512.07087v2#page=64) 及 [第 65 页](https://arxiv.org/pdf/2512.07087v2#page=65)。第 14 节第 (7) 问讨论特定弱中心代数的可能阶数，继而问模型谱及细谱。第 (8) 问才谈高比例满足时的微扰修复，以及已满足时是否能添点或小改仍满足。第 (4) 问以有限非蕴含为前提。**第七轮查新表第一行把 (7) 解释成近似蕴含的说法有误**，E12 推 E4 的失败率分离不能记作对 (7) 的回答，也不满足 (4) 的前提。第七轮英文稿引用 (8) 的位置正确。

ETP 的问题没有规定本项目的距离、可见信息或算法查询次数。把本轮的查询分类称为第 (8) 问的一个相关算法问题比较准确。不能把它直接列作 ETP 已提出的完整性质测试猜想。

## 检索和判读标准

用英文精确题名、相近词以及作者追踪交叉查询。主要词组有 testing semigroups、testing associativity、verification of identities、property testing binary operations、multiplication table oracle、linear-regular magma identities、adaptive two-sided lower bound、nonadaptive query separation、testing finite groups、semigroup distance、testing group properties 和 E4531。查看 ECCC 报告及修订、arXiv 正文、出版社及作者论文页和官方 ETP 资料。从 Goldreich–Tauber 的 future directions、定理 5.1 追到后续群测试报告，再分开检索精确判定、半群距离、代数性质测试及一般适应性层级。以下仅使用可核实的原始来源。

筛选时逐项记目标类、是否有距离承诺、是否允许变阶及如何收费、是否知道 $n$、经典或量子、查询是否可依赖答案、是所有充分大阶还是无穷多个阶。仅仅有同一个 $\log n$ 或 $\sqrt n$ 量级不表示定理相同。

## 最接近的算法先例

### 任意群与半群

[Goldreich 与 Tauber，On Testing Group Properties，作者版 2024-12-19，§1.2](https://www.wisdom.weizmann.ac.il/~oded/COL3/group.pdf#page=4) 确实在未来方向提到半群、拟群及其他 magma。定理 1.6、5.1 对包含所有素数阶循环群且同构封闭的**有限群类**给出对数下界。第 5 节比较两个素数阶的随机标号循环群，其中较小者填到同样大的表上，借助按需揭示论证短查询难以分辨。这个出处可用于介绍问题与技术背景，不能读成已经证明了任意半群的同一下界。

有一个直接的逻辑障碍。设 $S$ 上是群，其余格全部填某个常值。若常值在 $S$ 外，所得表已经是半群。若常值在 $S$ 内，可以另取一个外点做零，并将所有 $S^2$ 外的格改为零，得到半群。两阶接近时后者改动比例至多 $1-(|S|/n)^2$。所以“远离所有群”绝不自动推出“远离所有半群”。本轮的 NO 表用固定表上的失败见证分布证明对所有精确目标远，连添点也允许。

[Bshouty，On Testing Finite Groups，ECCC TR26-264，2026-10-20](https://eccc.weizmann.ac.il/report/2026/264/) 的报告摘要也采用已知 $n$、有序表格预言机、同载体汉明距离以及自适应双侧错误。摘要报告无穷多个阶上的 $\Omega(n^{1/5}+1/\epsilon)$ 群测试下界，方法为相近阶阿贝尔群的随机重标号和自适应记录耦合。此处只据可核实的报告摘要记载，未把它作为经复核的引理。它与本轮隐藏平移、独立副本置换、在任意阶上补惰性点的构造有方法上的联系。其目标仍为群。

### 其他代数测试模型

- [Bshouty，Sublinear Time Algorithms for Abelian Group Property Testing，MFCS 2026，定理 1、3、4](https://drops.dagstuhl.de/storage/00lipics/lipics-vol386-mfcs2026/html/LIPIcs.MFCS.2026.89/LIPIcs.MFCS.2026.89.html) 区分知道全部名字和只能获得随机元素的模型。在部分指定模型给出阿贝尔群测试上界，在两个模型对某些阿贝尔群子类给出不同的多项式查询下界。和 E4531 的差异在于后者两种算法都知道所有名字，区别只在能否根据回答确定下一问。
- [Le Gall 与 Yoshida，Property Testing for Cyclic Groups and Beyond，定义 1、2](https://arxiv.org/pdf/1105.1842#page=4) 比较有限运算表的汉明距离及带行列插删费的异阶距离，研究循环群等群类。单射修复只对旧输入比较，外部行列免费，不能用带插删费测试器的远离条件替代。
- [Canonne 与 Gur，An Adaptivity Hierarchy Theorem for Property Testing](https://arxiv.org/abs/1702.05678) 构造性质并区分多轮适应性。一般适应性的价值有充分先例。这里的特定问题是一个固定三变量恒等式。允许自适应时按所有阶取上确界，非自适应时则固定小正距离比较阶数增长。

### 精确判定与距离承诺

[Rajagopalan 与 Schulman 的 Verification of Identities，SIAM 原文摘要](https://epubs.siam.org/doi/abs/10.1137/S0097539797325387) 给出 $O(n^2\log(1/\delta))$ 的结合律随机精确判定时间及常错误率下的最优性。这里 $\delta$ 为算法出错概率。要求检出仅有少量坏格的输入与只拒绝远输入是两种不同承诺。[Dörn 与 Thierauf，The Quantum Query Complexity of Algebraic Properties](https://arxiv.org/abs/0705.1446) 的半群问题是量子查询下的精确判定，同样不能把该文下界直接移植给本轮的经典承诺测试。

### 修复与部分结合

[Kepka 与 Trch，Groupoids and the associative law II](https://dml.cz/handle/10338.dmlcz/142652) 和 [Kátai-Urbán 与 Waldhauser，§2.1、定理 2.9](https://www.math.u-szeged.hu/~katai/publi/assoc_honlap.pdf) 的同载体半群距离，是结合律情形固定距离的先例。控制失败三元组数与最少改格数的关系，并没有直接给出允许任意自适应查询时的不可区分性。

[Gowers 与 Long](https://arxiv.org/pdf/1904.08732) 的输入分别消去，假设正比例三元组结合，结论关乎部分表和度量群。[Green 定理 1.1](https://arxiv.org/pdf/1911.11866#page=2) 讨论离散化旋转群后单射到群可保留多少乘积。本轮不假设消去，要求 NO 表对任意满足指定单式的目标远，并要控制算法的全部交互记录。第七轮针对这些来源的方向区分可保留。

## 优先权边界

在上述可核实文献中尚未定位到完全对应的线性正则单式测试判据、任意有限半群目标下对所有充分大阶的本轮下界、或 E4531 的具体非自适应分离。按需揭示、随机重标号、双侧错误下界的记录耦合、生日碰撞及一般自适应分离均有既有背景。本轮两份补稿是待审来源，后续推导的增量在目录说明中单列。未全面覆盖付费引文库、尚未索引的会议和刚公开的预印本，更没有核验全部个人网站及不同术语下的未发表证明。不能据此使用“首个”“首次”或“解决全部半群测试复杂度”等表述。

## 平衡树补充检索

另以 Bernoulli race、sampling with unknown weights、root interchange、testing semigroups、adaptive testing of magma identities 交叉检索。[Dughmi、Hartline、Kleinberg、Niazadeh，Bernoulli Factories and Black-Box Reductions in Mechanism Design，§3.1 算法 1](https://www.cs.cornell.edu/~rdk/papers/stoc17-rad.pdf#page=6) 已给出按成功率比例选币的方法。这里恰用两币情形，选择一币均匀试投直至首个成功，胜率为 $b/(a+b)$，平均投数 $2/(a+b)$。这一步属于既有技术。本轮推导使用一次有方向的预检来支付随机运行时间，反向预检把两个胜率相加，再用子项高频集合给出必需的非交换格质量。该来源没有给出这里的表格测试界。检索后仍只把该界称为相对补稿的增量。

## 交叉检索及排除项

- 追踪 [Le Gall 与 Yoshida，定理 1](https://arxiv.org/pdf/1105.1842#page=5) 的前提，循环群下界假设不知道阶，证明从 Yao 分布和随机编码入手。[同文定理 2](https://arxiv.org/pdf/1105.1842#page=8) 对固定 $k\ge2$ 的 $k$ 生成阿贝尔群则可让算法知道阶。不能把两个结论都归为隐阶模型。两者都没有处理所有半群。
- 由该文引言回溯 [Ivanyos，学位论文第 10 章](https://real-d.mtak.hu/260/1/Ivanyos_Gabor-dr.pdf#page=98)，该章注明依据与 Friedl、Santha 的共同工作。其阿贝尔群测试使用类似串编辑的距离，涉及从群到 magma 的近似同态。所选距离及目标类均与本轮有别。
- [Evra、Gadot、Klein、Komargodski，Verifying Groups in Linear Time，ECCC TR23-195](https://eccc.weizmann.ac.il/report/2023/195/download/#page=1) 的线性指相对 $n^2$ 格输入的确定性时间。其分解工具寻找大小 $O(\sqrt n)$ 且两两乘积覆盖全群的集合，不能把这个平方根直接解释为有距离承诺的非自适应查询上界。
- Goldreich–Tauber 作者站若维护，可另查 [ECCC TR23-214 及修订记录](https://eccc.weizmann.ac.il/report/2023/214/)。具体定理号以上述 2024 年作者版为准。仅在搜索摘要出现、未能定位原文的非正式说法未作定理引用。
