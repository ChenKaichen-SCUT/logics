# 第七轮文献核查与贡献边界

核查时间为 2026 年 12 月 20 日。优先查看论文正文、作者公开稿、期刊入口和 ETP 固定版本。以下区分文献中已经明说的内容、可以立即推出的观察、本轮相对两份补稿的增量。这里没有证明任何优先权。

## 对照问题

1. 只检验一个二元运算的一条恒等式，所有变量独立均匀，保留重复取值。是否有与阶数无关、在零处消失的修改率上界？
2. 若存在，最优幂与树形、叶数怎样相关？在失败预算极小时是否还有一致估计？
3. 允许单射嵌入并给所有新格零费用，旧点及分母均保留，结论是否改变？
4. 比较式子本身的测试分布。相同精确模型类会否对应不同答案？

以这些具体问题筛选检索结果，不能只凭题名中含有 stability 或 almost associative 就认定为先例。

## 核实到的文献

| 原始来源及位置 | 已有内容 | 本轮与之相接的部分 |
|---|---|---|
| [Bolan 等，ETP，v2，第 65 页，§14(7)–(8)](https://arxiv.org/pdf/2512.07087v2#page=65) | (7) 询问前提近乎成立时蕴含结论的满足比例。(8) 询问把高满足率的单式修为精确式，并另问精确式内的变动性。该页没有选定这里的两种费用。 | 本轮给出 (8) 第一问的一种具体化。E12 推 E4 的例子也是 (7) 中高概率传递失效的实例。精确模型内部的变动性没有解决。 |
| [ETP 官方公式表，固定提交](https://github.com/teorth/equational_theories/blob/c680a76783d26778c910823416cc40a48df7518d/data/equations.txt) 及 [数据说明](https://github.com/teorth/equational_theories/blob/c680a76783d26778c910823416cc40a48df7518d/data/README.md) | 公式编号及公式间的精确蕴含属于既有工程。 | 4,694 行和原式沿用该数据。按每侧不重复筛出的 338 行、16 与 322 的分拆可由补稿及本轮程序分别复算。BF 链用来审计精确推论，不主张发现了新的逻辑蕴含。 |
| [Bojańczyk、Szawiel、Zawadowski，Rigidity is undecidable，第 2 页](https://arxiv.org/pdf/1204.4906#page=2) | 在固定变量上下文中，linear-regular 指每个变量恰好出现一次。文章研究等式理论刚性及其不可判定性。 | 借用标准术语。本轮判据仅针对一个二元符号及一条式子的两种修改率，不能推及理论刚性。 |
| [Araújo、Ferreira、Kinyon，Varieties of Lazy Magmas Characterized by Forbidden Substructure Theorems](https://arxiv.org/pdf/2205.14343) 第 1 节及定理 2.11–2.13 | 用禁子结构刻画若干惰性运算簇之间的包含情形，出现诸如 $xy=xz$、$(xy)z=xy$、$x(yz)=xy$ 等精确限制及其组合。 | U、B 组的一元退化和吸收律与这些精确约束有关。本轮对单条公式分别求误差和费用，没有把多公理刻画当作单式稳定性证明。 |
| [Kepka 与 Trch，Groupoids and the associative law II，1993，67–83 页](https://dml.cz/handle/10338.dmlcz/142652) 及 [Kátai-Urbán、Waldhauser，作者稿 §2.1、定理 2.9](https://www.math.u-szeged.hu/~katai/publi/assoc_honlap.pdf) | 在同一集合上，以表格汉明距离定义到半群的最少改格数。后文定理 2.9 明列归于前文的不等式 $\mathrm{ns}(A)\le(2n^2+2n)\operatorname{sdist}(A)$。 | E4512 的固定载体费用沿用这一概念。该不等式从费用控制失败数，本轮问题要求从小失败率控制费用。图代数论文后半另限修复目标为图代数，尤其猜想 5.3 的距离带有 gr 下标。 |
| [Gowers 与 Long，Partial associativity and rough approximate groups，摘要及引言](https://arxiv.org/pdf/1904.08732) | 对每个坐标分别单射的运算，由正比例结合三元组导出在一部分表上与度量群结构的近似一致。 | 输入条件、结论中的部分表和近似相等都比此处专门。本轮衡量全部旧格的离散相等，不假定消去律。 |
| [Green，On a conjecture of Gowers and Long，定理 1.1](https://arxiv.org/pdf/1911.11866#page=2) | 将旋转群离散化并舍入，保有正比例的结合三元组，同时任意单射进入群能保留的乘法格比例趋零。 | 这是最值得比较的单射费用先例。该构造的假设给出正比例满足，这里要求失败率趋零。对结合律这里容许任意有限半群为目标，只证明改动比例有正常数下界。不能把两条定理简单互推。 |
| [Le Gall 与 Yoshida，Property Testing for Cyclic Groups and Beyond，定义 1 及后续编辑费用](https://arxiv.org/pdf/1105.1842#page=4) | 比较同载体乘法表的汉明距离，也讨论异阶表的插行列、删行列和改单格，研究指定群类的查询测试。 | 同载体费用有明确先例。插删收费与这里仅按旧输入格比对的单射距离有实质差别。这里研究固定随机等式测试的可靠性，未给任意自适应测试器的查询下界。 |

对照时还检查了 ETP 原文定义及官方编号。E4 与 E12 在精确模型上的等价有一行满射证明，E43 每个不交换无序对只要改一个方向，故 $d^+=d=\varepsilon/2$。这些基础观察均不作为优先权主张。第六轮同一载体的结合律例子已涉及 E4512 的固定修复障碍，不能把它算成本轮首次给出的结论。

## 检索路径和局限

组合检索 `equational theories project`、`high proportion`、`perturb`、`magma laws`、`linear-regular`、`stability`、`root swap`、`E4531`、`almost associative`、`semigroup distance`、`Hamming distance`、`property testing`、`partial associativity`、`almost commuting permutations`。另以 arXiv 全文检索尝试捕捉仅出现在正文中的命题。沿 ETP 第 14 节、Kátai-Urbán 与 Waldhauser 的定理 2.9、Gowers–Long 与 Green 的互引追到具体版本。只用能够核对的原文作数学对照，未由搜索摘要推出任何定理。

在已核实的范围内，没有定位到同时给出本问题两个距离下任意叶数线性正则判据、根交换最优指数、或两个等价投影写法间该定量分离的论文。大量文献以代数簇名、另一种公式编号或专门距离记号编排。这里没有完整的 MathSciNet、zbMATH、Scopus 或全部未发表讨论的反向引文库，特别是 338 式中每条孤立恒等式的局部先例仍可能漏检。因此不写“首次解决 ETP 稳定性问题”。

## 相对补稿的增量

- 线性正则分类、稀有输出修复、向量标记反例、等价投影分离来自两份补稿，本轮重建了证明。E4531 的常数 1 和左结合族 $1/12$ 预算界也来自补稿。
- [英文短文第 3 节](paper.tex) 的任意树形块构造把最优幂推广到所有根交换。单失败有序形状例外及全预算常数是本轮进一步推导。负向构造的精确排列计数是对原证明的细化。
- [扩展笔记](extension.md) 的额外分类、修复界、颜色编码及立方体反例是本轮相对两稿的新增工作。它们只按这里的数学证明或明列的有限证书报告。没有为未决编号补填状态。
