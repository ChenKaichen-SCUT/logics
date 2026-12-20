# 针对增长和稳定性两项结论的查新

检索日期为工作站本地 2026-12-20。只比较可追溯的原始命题。以下的“全文”表示核对了原文中所指段落，未承诺查遍论文的全部推论。没有把对话稿或本项目的其他版本作独立出版证据。

## 1. 问题的边界

Equational Theories Project 第 14 节第 (8) 问位于第 65 页。问题先问某条定律在大比例赋值下成立时，能否扰动成精确满足该律的运算。接着还问精确模型能否在添点或少量改动后仍保持定律。原文没有在这一问中固定唯一距离、量词或载体变更成本。[Bolan 等，原文第 65 页](https://arxiv.org/pdf/2512.07087#page=65)

本文选定的命题是，是否存在 $\eta(\epsilon)\to0$，使每个 $n$ 元表只要结合失败比例不超过 $\epsilon$，便能改动至多 $\eta(\epsilon)n^2$ 个有序格，在**同一集合**上得到某个半群。第 5 节用射影 Steiner 拟群给出否定，源类甚至可限为交换幂等拟群。允许增添一个元素并修对角时，这个例子就能回到群。本文没有处理一般定律分类、任意载体变更度量、精确模型的可变性或一般查询下界。

共享层反例回答另一个问题，要求目标也交换幂等，归一化代价为 $2\delta/n^2$。它只需线性多个失败。允许任意半群时，这些表有线性费用的修复，因而不能仅用它们回答单独的结合律问题。

## 2. 最接近的既有结论

### 2.1 同一张拟群表及其结合计数

**表的构造已有明确出处。** Donovan、Griggs、McCourt、Opršal、Stanovský 在第 3 节第 (i) 项直接写出二元向量空间删零、不同点相加、同点幂等的运算，并说明它来自射影 Steiner 三元系。原处讨论反分配性。这精确识别了本文的输入族。不能主张新构造了这张表。[全文，2016 年，第 46 页](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/106E422129090B2532AA84BB7234360E/S0008439500019603a.pdf/distributive_and_antidistributive_mendelsohn_triple_systems.pdf#page=11)

Kozlik 命题 3.1 把阶 $N$ 的 **Steiner loop** 的失败数写为 $(N-1)(N-2)(N-4)-24P$，$P$ 为 Pasch 构形数。那里有单位元 $e$ 且 $xx=e$。通过把一般位置的结合三元组与 Pasch 构形配对计数，剥离了单位、重复点及同一块上的特殊输入。对于这里的射影系，加回零并令平方为零给出结合群。删零、恢复幂等后，重复点与共线三点恰好带来 $2n(n-1)+n(n-1)$ 个失败。这是对两种约定的直接比较，本文也给了逐项计算。[全文，2020 年，§3](https://cmuc.karlin.mff.cuni.cz/pdf/cmuc2004/kozlikl.pdf)

Drápal 1993 的定理研究恰有两种相邻重复输入失败的交换表并得到特别的阶与结构。这里还有 $x+y=z$ 的三异点失败，不能套用其失败集假设。[全文，第 199 页](https://dml.cz/handle/10338.dmlcz/118571)

### 2.2 到群的距离、局部近似与完整半群

Drápal 1983 设 $t$ 为同集所有**群**表中的最小 Hamming 格数，$s$ 是拟群的非结合三元组数。其估计包括 $0<s<3n^2/32$ 时 $3tn<s$。这里 $s=3n(n-1)$，不在该小缺陷区间。即使某个表离所有群都远，也不能推出它离所有半群都远，因为目标集合变大。这里的行复合计数只要求目标结合，不要求可消去、存在单位或行是置换。该条数值阈值按出版方摘要核对，公开扫描版的公式识别不完整，未据其 OCR 转引其他细节。[出版方摘要，Discrete Mathematics 44 (1983)](https://www.sciencedirect.com/science/article/pii/0012365X83901899)

Le Gall 与 Yoshida 的定义 3 区分同集替换和允许插删行列的编辑距离，引理 1 给出非同构群之间至少 $\max(\lvert G\rvert^2,\lvert H\rvert^2)/23$ 的编辑距离。用它也能看出此例离同阶**群**远。从任意同阶群改成此拟群，再添一点、补群行列和对角，后段仅花 $O(n)$。两阶不同的群不可能同构。因此群目标的二次量级障碍已有直接推论。这一比较推论由本轮给出。它没有排除非群半群，也不给这里的 $1/4$ 下极限。[原文，定义 3、引理 1 及附录](https://arxiv.org/pdf/1105.1842)

Gowers 与 Long 从分别单射的部分运算及大量结合三元组出发，在正比例的部分表上获得对度量群的近似结构。Green 定理 1.1 对 $\mathrm{SO}(3)$ 的极大 $\delta$ 分离集取群积后舍入。当 $\delta\to0$ 时，以单射映入任意群能精确匹配的乘法对比例趋零。前者关心部分表匹配与度量容差，后者排除向群的高比例精确匹配。两者均不能据此直接判定固定 $Q$ 上所有半群与原表按完全相等逐格比较时的费用。[Gowers–Long 全文，导言与主定理](https://doi.org/10.1007/s00039-020-00553-1) [Green 全文，第 1 页](https://arxiv.org/pdf/1911.11866#page=1)

这里的行引理可写成一般形式。群 $G$ 中的真子集 $Q$ 若 $\lvert Q\rvert=n>\lvert G\rvert/2$，每个 $Q$ 上的结合表与环境群积在 $Q^2$ 上至少有 $n(2n-\lvert G\rvert)/4$ 个不同位置。它把每个群平移分配到一行，再利用两平移不能在任何一点相等。对既有结果的以上比较不构成该引理首次出现的证明。

### 2.3 半群距离与规定失败数

- Kepka–Trch 在第 1 节采用同载体、所有有序格、任意半群作为目标。定理 12.2 在半群距离为一时得 $1\le ns\le2n(n-1)$。它固定了距离并控制失败数，本文从失败数反向控制最坏修复代价。[原文，1993 年，§§1、12](https://dml.cz/handle/10338.dmlcz/142652)
- Trch 推论 3.12 以原始扩张及有限商得到每一给定正整数半群距离的有限 SH 表，仅有一个有序失败。Batíková、Dvořáková、Trch 的分层构造还给出两生成元的精确距离。任意大的绝对费用并不自动给出正比例费用，必须同时控制阶数。交换表的失败逆序配对，源类也不同。[Trch 全文，2009 年，§3](https://dml.cz/handle/10338.dmlcz/142781) [Batíková 等全文，2014 年，§§4–5，特别是定理 5.4](https://ijpam.uniud.it/online_issue/201432/51-BatikovaDvorakovaTrch.pdf)
- Kátai-Urbán 与 Waldhauser 的 §2.2 明确区分 index of nonassociativity 与 semigroup distance。命题 2.7 用完整行及列的抽屉原理证明 $ns=n^3$ 时半群距离至少 $n$。同文还指出固定 $ns=1$ 时已有构造的阶数增长问题。这里的半群下界处理 $ns/n^3\to0$，使用近似平移碰撞。共享层问题又改用半格目标。[作者全文，§2](https://www.math.u-szeged.hu/~katai/publi/assoc_honlap.pdf) [期刊记录](https://doi.org/10.1007/s00012-024-00854-8)
- Drápal、Ježek、Kepka 的问题 11.2(ii) 正是交换幂等类中结合三元组数的极值问题。这里只在规定缺陷窗口同时实现精确 $k$ 和大的编辑距离。没有声称给出该类的完整缺陷谱。[全文，1997 年，§11](https://dml.cz/handle/10338.dmlcz/142684)

共享核作用与早期扩张方法的共通处是用很多约束迫使修改。这里的实质核验是用 $O(m+r)$ 个点承载 $mr$ 个矩形，允许跨副本输出，再在同一阶上精确补齐。先前的固定缺陷稿在 $k$ 固定时给出依赖 $k$ 的线性下界。本轮对同时增长的两个参数给出统一常数。[项目基线，§§3–6、9.4](https://github.com/ChenKaichen-SCUT/logics/blob/fa77874ddd1047868c9fe6f213bb928173ec5d2a/work4/paper.pdf)

### 2.4 性质测试

Goldreich 与 Tauber 用抽样和自校正构造候选运算，并额外证明可消去和结合性。Bshouty 定理 1 在其部分指定模型中给出测试交换群的 $\widetilde O(\sqrt n+1/\epsilon)$ 时间算法，方法利用生成元和关系表示。这些测试可以访问特定表格位置，目标要求是群。一个表以高比例满足结合律同时远离半群，只说明抽取固定数目的均匀三元组、仅看是否出现失败的策略不够。它不能排除利用其他查询的算法。[Goldreich–Tauber 全文，§4](https://www.wisdom.weizmann.ac.il/~oded/R1/group.pdf) [Bshouty 全文，§§1–2](https://drops.dagstuhl.de/storage/00lipics/lipics-vol386-mfcs2026/html/LIPIcs.MFCS.2026.89/LIPIcs.MFCS.2026.89.html)

## 3. 检索记录与可主张范围

用网络检索、arXiv 全文检索、DML-CZ 期刊原件、作者稿和出版方页面互查。下表是关键词组合，近邻文献按定理位置回查。不把检索引擎的片段作为定理证据。

| 路径 | 关键词 |
|---|---|
| 删单位元的输入 | Steiner quasigroups, projective Steiner triple systems, nonzero vectors, Boolean group, deletion of identity, associative triples, Pasch |
| 稳定性 | Hamming stability, associativity, finite magma, equational theories, almost associative quasigroups, counterexample, far from associative |
| 半群修复 | semigroup distance, finite groupoids, SH-groupoids, quadratic, index of nonassociativity, distance to semilattices, commutative idempotent |
| 群和测试 | multiplication tables, property testing, testing associativity, testing semigroups, Hamming distance, deletion, partial associativity, rough approximate groups |

本轮没有查遍订阅库、未索引学位论文和所有语言版本。特别需要继续查证一般群真子集的行计数是否已有等价表述。可以报告上述数学界、比较条件与证明方法。不能据未检出同一定理认定首创，不能把已知 Steiner 输入作为新发现，也不能把固定载体下结合律的一项反例写成整个第 (8) 问的分类解答。
