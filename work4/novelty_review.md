# 文献查新与可主张范围

检索日按工作站本地时间为 2026-12-20。首轮对象为英文稿第 1–8 节及附录 A、B，第五阶段后另补查第 9 节及附录 C。以下为可复核的近邻比较，无法由数据库未命中推出首创性。

## 检索设计与限制

内置网页检索接口多次连接失败。改用可访问的 OpenAlex works、Crossref bibliographic / DOI 查询、DML-CZ 的全文与参考文献链接、期刊和 arXiv 原文。对标题、摘要、部分索引全文和全文内引文检索，以作者、题名、DOI 交叉去重。OpenAlex 一般按相关性看前 25 条，补充查询取 30–40 条，追引取前 50–80 条。对下面点名的关键结果直接读原文，显式标记只核到书目或摘要的条目。没有访问收费 MathSciNet、Scopus 或全部语言期刊，个别 Crossref 关键词请求限流，全文库对老文献引用关系不全。没有将自动生成的摘要、未打开的猜测书目或本项目未公开材料充作独立发表证据。

| 方向 | 实际检索式或关键词组合 | 补查 |
|---|---|---|
| 计数 | “index of nonassociativity”, “associativity defect” finite groupoids, “nonassociative triples” commutative idempotent, associative triples commutative groupoids Kepka | as、ns、non-associativity、associativity triples、按作者追引 |
| 距离 | “semigroup distance” groupoids, “distance to semilattices”, “almost associative” groupoids, nearest associative operation multiplication table repair | sdist、SH-groupoids、primitive extensions、groupoids and the associative law |
| 运算类别 | “commutative idempotent” magmas associativity semilattices, commutative idempotent groupoids number of associative triples Drápal Ježek Kepka | 比较有无分配律、内中律、拟平凡性、消去律 |
| 核、表示和算法 | “nucleus-preserving” repair algebra, finite magma nucleus associativity nucleus-preserving semilattice repairs, finite partial semilattice extension semilattice congruence Boolean embedding, semigroup repair multiplication table associative completion NP-complete partial groupoid | 区分补表、压缩、泛代数表示、固定行和有限判定 |
| 稳定性 | “stability of finite algebraic structures”, “Hamming distance” binary operations Drapal groups tables, “testing associativity” property testing, “almost semigroups” associativity stability, “semilattice” “property testing” algebraic structures | 缺陷比例、查询模型、给定错误率的恢复，与固定绝对失败数区分 |

追引入口包括 [Drápal–Kepka 1985](https://doi.org/10.1016/S0195-6698(85)80032-9)、[Waldhauser 2006](https://doi.org/10.7151/dmgaa.1104)、Trch 2007/2009、Batíková 等 2014 和 Kátai-Urbán–Waldhauser 2024。用于复查的 OpenAlex 标识依次为 W2008011518、W2015697715、W2599698849、W2600341107、W2182666734、W4396644510，可在 works 接口用 filter=cites: 加标识，或直接查论文引文。个别老文献页码在后来的引用中互相冲突，以下采用期刊原文或 DOI 元数据。

## 最接近的数学结果

**先对齐定义。** 文献 $ns=D$ 计有序失败。Kepka–Trch 的 $sdist$ 逐格计费，目标为同集上的任意半群。本文若把同集上的半格目标也按格计费，最小值恰为 $2\delta$。因此 $sdist\le2\delta\le2\delta_{\mathcal N}$。第一个不等式没有给出 $\delta$ 的上界，SH 表也不属于本文源类。单个有序失败在交换运算中已不可能。

1. **一般计数与失败集合。** [Kepka 1981，§1](https://dml.cz/handle/10338.dmlcz/142472) 用交换性给出回文三元组总成功、失败逆序配对等约束。[Kepka–Trch I，定理 7.2](https://dml.cz/handle/10338.dmlcz/142647) 对任意 $n\ge3$ 的无公理限制运算，通过小阶起点和扩张实现从 0 到 $n^3$ 的所有结合三元组数。[Grošek–Kňazovický 2026，定理 2.7、§2.1](https://doi.org/10.2478/tmmp-2026-0017) 基于 Climescu 的构造给生成算法。Climescu 的原作只核到后文引述，不对其细节作直接归属。本文第 2 节只在交换且幂等下给跨阶可实现值及活跃点界，未给每个 $n$ 的完整谱。
2. **同类运算的历史问题。** [Drápal、Ježek、Kepka 1997，Part IX，§§1、3、4、11](https://dml.cz/handle/10338.dmlcz/142684) 在非结合表中比较固定阶的成功三元组极值。定理 3.5 给交换类 $n\ge3$ 的最大成功数 $n^3-2$，证明用三阶例和添零。定理 4.7、注 4.8 在交换分配类及相应交换幂等内中类给出最大成功数 $n^3-18$，用结构约化和拟群计数。问题 11.2(ii) 专门问交换幂等类的两端。本文引理 2.1 排除 2，三阶 $012$ 加单点有序和保持四个失败，故 $n\ge3$ 时 **maxas 为 $n^3-4$**。这一推论只触及该问题一端，未确认是否已被后人单独解决。不能把同页的分配性假设漏掉。DML 的网页条目和卷页为 142684、38(1)、39–52，扫描件封面所印旧编号与网页有出入，以题名和正文核对。
3. **固定失败形状的结构分类。** [Drápal 1993，定理 1](https://dml.cz/handle/10338.dmlcz/118571) 假设交换且失败集合恰为所有 $a=b\ne c$ 或 $a\ne b=c$，用初等阿贝尔 2 群的变形描述，有限阶为 2 的幂。同样研究由失败集合限制表，但没有允许其余坏三集，也没有以改变最少对为目标。[Drápal–Kepka 1985](https://doi.org/10.1016/S0195-6698(85)80032-9) 的题名、作者及 6 卷 227–231 页由 Crossref 和后文参考文献核对，原刊正文未能打开，未把具体定理归给它。
4. **小距离反推缺陷。** [Kepka–Trch II，§1、定理 12.2](https://dml.cz/handle/10338.dmlcz/142652) 对任意有限 groupoid 规定 $sdist=1$，按修改一个有序格的位置、输出及已有乘法关系分情形，得 $1\le ns\le2n(n-1)$，并描述上端等号。本文固定 $ns$，要求目标交换且幂等，是相反方向的极值问题。
5. **固定缺陷而距离无界的最接近前例。** [Trch VII，构造 2.3、命题 2.4.10](https://dml.cz/handle/10338.dmlcz/142753) 在只有 $(a,a,a)$ 失败的表中加入按指标集分组的元素，迫使距离 $1+|I|$，该构造含无限整数部分。[Trch VIIA，§4、定理 4.7](https://dml.cz/handle/10338.dmlcz/142761) 同样按指标形成独立代价，唯一失败为 $(a,b,a)$，构造 2.1 的底中也有无限幂列。不能仅由这些定理取有限指标就断定载体有限。[Trch IIIA，定理 3.11、推论 3.12](https://dml.cz/handle/10338.dmlcz/142781) 明确经截断／商得到每个正整数距离的**有限** SH 表。最便于直接比较的全文是 [Batíková、Dvořáková、Trch 2014，§§4–5](https://ijpam.uniud.it/online_issue/201432/51-BatikovaDvorakovaTrch.pdf)，对两生成元、仅 $(a,a,a)$ 失败的有限构造，按奇偶和幂分解分别证精确距离，见命题 5.2、5.3 及定理 5.4。固定一个失败而距离任意大的思想已有明确前例。本文第 3–6 节的区别在于对**整个交换幂等类**用保核代价刻画、固定 $k$ 的增长二分、首次无界点 24 和例外 26。按许多互不相交的位置迫使修改，与 Trch 的扩张方法在思路上接近，不宜宣称这种放大思想本身首次出现。
6. **图代数。** [Kátai-Urbán、Waldhauser 2024，§§2.1–2.2、定理 5.2](https://doi.org/10.1007/s00012-024-00854-8) 区分有序格距离、失败指标、结合谱。对 $n$ 顶点无向图，用有边时返回左端、否则返回外加零的运算，比较图边、环与坏局部配置，得到 $ns(A(G))\le2(n-1)sdist_{gr}(A(G))$。图中有一条不同端点的边时对应运算就不交换。目标还要求是结合的图代数。该式约束方向、源和目标三方面均与本文有别。[Waldhauser 2006](https://doi.org/10.7151/dmgaa.1104) 这里只核到作者摘要和书目，要求生成极小克隆，涉及结合谱及失败指标两个“几乎结合”概念，未用作距离定理。
7. **表示与修复算法。** [Martin-Maroto、de Polavieja，Finite Atomized Semilattices](https://arxiv.org/abs/2102.08050) 以原子和上方常元集表示有限半格，也处理正关系的自由模型。以布尔坐标分离半格、交刻画乘法本身是标准方法。本文定理 7.1 额外规定旧零对见证、固定下层、同域编辑，通过双份全一向量和单点行保证最坏成本精确取得。[Sirikonda、van de Kreeke 2025，§§4–8](https://arxiv.org/abs/2509.01763) 在损坏的有限半群表上把确定性方法与随机森林组合，研究样本恢复率。缺陷数不同于输入时损坏格数，成功恢复率也不能认证全体表的最短距离。
8. **稳定性及理论计算机科学。** [Equational Theories Project，§14 问题 8](https://arxiv.org/pdf/2512.07087) 询问高满足比例的恒等式能否小扰动成真。本文固定 $k$ 时违反比例为 $k/n^3$，即使 $\delta=\Theta_k(n)$，有序格修改比例也仅为 $\Theta_k(1/n)$。既未否证归一化稳定性，也没有覆盖 $k=o(n^3)$ 的全部序列。[Le Gall–Yoshida，Property Testing for Cyclic Groups and Beyond](https://arxiv.org/abs/1105.1842) 在大小未知的预言机模型给出测试接近循环群的 $\Omega(n^{1/6})$ 查询下界。[Bshouty，MFCS 2026](https://doi.org/10.4230/LIPIcs.MFCS.2026.89) 对阿贝尔群在指定模型里给出次线性时间测试。二者比较精确成员与相对远离的承诺情形。本文第 8 节给数值参数 $k$ 的有限模型归约及整张输入表的参数算法。不能把这些查询下界转成这里的时间下界。[Drápal 的 Hamming distances of groups and quasi-groups](https://doi.org/10.1016/S0012-365X(00)00272-7) 已核题名和作者，未取得正文，故不引用具体界。

## 引文链与论文定位

- Kepka–Trch I 的文献表列 Drápal–Kepka 1985，II 自述承接 I。Part IX 将早期对一般交换和分配子类的计数放在同一框架，并另提交换幂等类。Part IX 的第三作者是 Kepka，作者表不含 Trch。
- Trch VII 引 I–VI 与 Drápal–Kepka，VIIA 和 IIIA 继续该计划。2014 年原文引 VII、VIIA、IIIA、VIIB。2024 年图代数论文引 2014 和 Kepka–Trch 系列，在 §2.2 讨论单失败的大距离现象。2006 年 Waldhauser 的极小克隆论文也列 Drápal–Kepka 与 I–VI。这里是书目关系，不能据此推断每个后文都证明了相同命题。
- 对第 2 节，不主张逆序配对、指数概念或半格表示的新颖性。对第 3 节的放大等式、最终常数或线性、超可加性，第 4–6 节的阈值、26 与保核障碍，第 7 节的 767 类、五对界、单层最坏成本及第 8 节的显式有限归约，核过的近邻中没有发现假设和结论均相同的定理。第 8 节的有限语言正则性由分类立即推出，单独作为复杂性创新缺乏依据。
- 本项目 5248f73、旧计算证书、用户提供的保核笔记与 g12 补稿是直接来源。项目内来源优先披露，独立核验和论文整合不应表述为独立首创。正式提交前仍需由人核实作者、贡献归属、授权及未取到的老文献。没有联系作者或投稿。

## 第五阶段后的补查

用 OpenAlex 再查 “semigroup distance” + “idempotent” + groupoids semilattice、“nucleus-preserving” + semilattice magma associativity、“distance to semilattices” + associativity groupoids、“nonassociative triples” + commutative idempotent small semigroup distance、“index of nonassociativity” + semilattice table Hamming repair，以及 “associativity defects” + “semilattices” + magma。返回的直接相关候选仍是上述 Waldhauser 2006 极小克隆论文。精确短语容易漏掉不同语种和记号，故也对照了前面逆向及正向引文链中的定理。

定理 9.1 固定的失败数从 12 增到 14 时最大距离反而下降。Kepka–Trch II 的定理 12.2 固定的是距离一，不能给出此比较。定理 9.2、9.3 的最小阶分别额外固定普通距离和保核不可修复性。2014 年论文 §5.7 也询问小阶实现，但那里要求半群距离二，源与目标均不同。命题 9.4 把上层核投影作为固定数据，结论涉及费用及其取得，超出仅作半格坐标表示的断言。未在已核原文中找到这些同条件结论，仍不作优先权声称。
