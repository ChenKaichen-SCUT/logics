# 结合三元组极值、取值集合与修复费用的查新记录

检索日为 2026 年 12 月 20 日。结论分为原文已确认、本项目可逐项证明、尚无法判定优先权三层。本文献记录供审稿使用，并非正式的查新证明。

## 一、11.2(ii) 的实际内容及检索结论

**可以确认**，Drápal、Ježek、Kepka 在 1997 年提出了交换幂等原群的两个极值问题。本项目给出了符合其定义的答案。**本次查到的原文中，没有核实到一篇后续论文已给出此类的全部端点、四阶例外和全阶一般式。** 不能据此断言问题在本项目之前始终未解。偶数阶、最大成功数和中间谱的先后关系仍需保持开放。可在论文中写 “We give the values requested in Problem 11.2(ii)”，不宜写 “first solution” 或 “open since 1997”。

### 文献标识和口径

- 目标为 A. Drápal、J. Ježek、T. Kepka，*Groupoids and the associative law IX. (Associative triples in some classes of groupoids)*，Acta Univ. Carolin. Math. Phys. 38(1) (1997), 39–52。核对了 [馆藏 142684](https://dml.cz/handle/10338.dmlcz/142684)、[法国数学文献镜像](https://geodesic.mathdoc.fr/item/AUCMP_1997_38_1_a4/)、[Ježek 论文目录第 84 项](https://ka.karlin.mff.cuni.cz/jezek/) 和 [Drápal 的论文目录](https://zelenakancelar.cz/)。[142683 现行记录](https://dml.cz/handle/10338.dmlcz/142683) 属于 Drápal 与 Kepka 的第 VIII 篇，第 23–37 页。第 IX 篇扫描件的后加封面仍印有 142683，查阅时以题名、三位作者、刊页及现行记录共同识别。
- [原刊第 39 页 §1.1](https://dml.cz/bitstream/handle/10338.dmlcz/142684/ActaCarolinae_038-1997-1_5.pdf#page=2) 规定，先限制给定类和阶，再对非结合对象取成功数最大与最小。空类为 $-2$，非空而全结合为 $-1$。对交换幂等表，任意阶都有链，故前一约定没有实例。$n=1,2$ 必须报 $-1$，不能写成通常的 $n^3$。
- [第 I 篇 §1.1，第 69 页](https://dml.cz/bitstream/handle/10338.dmlcz/142647/ActaCarolinae_033-1992-1_7.pdf#page=2) 直接使用有序三元组。第 IX 篇引理 3.2 和 §4.2 的计数也保留重复输入。因此本项目 $D=\mathrm{ns}$，$n^3-D=\mathrm{as}$，$R=\mathrm{as}-n^2$。
- [第 IX 篇第 51 页 §11.2](https://dml.cz/bitstream/handle/10338.dmlcz/142684/ActaCarolinae_038-1997-1_5.pdf#page=14) 中第 (ii) 项只问交换幂等类的两个端点。第 (i)、(iii)、(iv) 项另有假设。完整取值集合、按失败数修复及稳定性均超出第 (ii) 项的字面范围。

### 后续引用追踪

| 路径 | 实际查到的内容 | 可据此作出的判断 |
|---|---|---|
| [zbMATH 第 IX 篇](https://zbmath.org/0889.20042) 与 [公开记录](https://api.zbmath.org/v1/document/1109760) | 编号 0889.20042。系列标题查询返回 13 条，目标记录给出作者、卷页、书评，结构化 references 为空 | 目标论文实际有 8 项参考文献。数据库空字段说明引文数据有缺漏 |
| [ci:0889.20042](https://api.zbmath.org/v1/document/_search?search_string=ci%3A0889.20042) | 返回一条 0904.20049，第 XII 篇。其书评指向第 IX 篇。核对 [第 XII 篇原刊](https://dml.cz/handle/10338.dmlcz/142677) 第 41、62 页，发表在 1996 年，结尾 15 条参考文献无第 IX 篇 | 这是书评中系列互见。第 XII 篇研究一个半群上的基数函数何时可由结合同余的纤维大小表示，不能算后续解答 |
| [第 I 篇反查](https://api.zbmath.org/v1/document/_search?search_string=ci%3A0791.20084) 与 [第 II 篇反查](https://api.zbmath.org/v1/document/_search?search_string=ci%3A0809.20056) | 各返回两条，均未检出确实把这两篇列为 [6]、[7] 的第 IX 篇 | 正对照直接证明该引文入口有漏检。不得把一条返回数当成总引用数 |
| [OpenAlex 系列题名](https://api.openalex.org/works?filter=title.search:%22groupoids%20and%20the%20associative%20law%22&per_page=100) 和 [副标题](https://api.openalex.org/works?filter=title.search:associative%20triples%20in%20some%20classes%20of%20groupoids) | 前者精确短语只匹配 IIIA、VIIA。后者未匹配到第 IX 篇。另从 [1981 年论文的被引项](https://api.openalex.org/works?filter=cites:W2736713716) 及 [Ježek–Kepka 相关记录](https://api.openalex.org/works?filter=cites:W2736855133) 回查，指向结合三元组集合及拟群结果 | 作者论文目录可以确认第 IX 篇存在，OpenAlex 缺少可用的目标引文链 |
| [Semantic Scholar](https://api.semanticscholar.org/graph/v1/paper/search/bulk?query=%22associative%20triples%20in%20some%20classes%20of%20groupoids%22&fields=title,year,citationCount) 和 [Crossref](https://api.crossref.org/works?query.bibliographic=Groupoids%20and%20the%20associative%20law%20IX%20Dr%C3%A1pal%20Je%C5%BEek%20Kepka%201997%20associative%20triples&select=DOI,title&rows=50) | 前者副标题没有返回项，另查系列和相关短语。后者按作者、题名、年筛读前 50 个题名，没有匹配该篇 | 无法用 DOI 或目标数据库 ID 完成完备反查 |
| 逐篇检查网页命中 | Kátai-Urbán 与 Waldhauser 的参考文献列有该系列 I 到 VII 的多篇及增补篇，1997 年 13–22 页的是 VI。Grošek 与 Kňazovický 引用 Drápal–Kepka 的 1985 年论文。俄文综述涉及 1981 年交换原群和多篇拟群论文 | 同系列、同作者、同年卷不等于引用 IX。未核实它们直接回答 11.2(ii) |

原文中第 IX 篇 §11.1 将部分结果追溯至 Drápal 1993、Kepka 1981 和 Kepka–Kratochvíl 1984。此次将可核实的旧结果按假设拆开，避免把一个较小子类的存在性也算作本项目的首创。

## 二、最接近的数学结果

### 极值与成功集合

1. **交换性已经强制 $n^2$ 个成功。** Kepka 在 1981 年 §1 以首尾相等、反序配对和三异点重排得到基本界，用吸收扩张延续两个失败的例子。§5 引理 5.5–5.9、定理 5.10、注 5.11 对交换分配类及相应交换幂等 medial 子类给出更强的结果。对于 $n\ge3$，奇数阶最小成功数是 $n^2$，偶数阶是 $n^2+2n$，最大是 $n^3-18$。其方法利用拟群、半格分解和单点扩张。早期论文在无非结合对象时的记号与 1997 年有区别。[Kepka 原文](https://dml.cz/bitstream/handle/10338.dmlcz/142472/ActaCarolinae_022-1981-2_6.pdf)
2. **1997 年第 IX 篇已足以推出本问题的一部分。** 引理 3.2、定理 3.5 处理所有交换表，$n\ge3$ 时成功数最小 $n^2$、最大 $n^3-2$。引理 4.4 和注 4.8 在奇数阶提供交换幂等 medial 拟群，故奇数阶端点直接夹出。偶数阶在该更小类的下界不能推给全部交换幂等表。定理 9.2(iv) 对交换保守表给 $n^3-6$ 的最大成功数。三环是典型原因。这里允许非保守对，能有四次失败。[原刊第 40–43、47–48 页](https://dml.cz/bitstream/handle/10338.dmlcz/142684/ActaCarolinae_038-1997-1_5.pdf#page=3)
3. **精确的失败位置与计数不同。** Drápal 1993 设交换表的失败集恰为首两项相同而异于末项、或末两项相同而异于首项的全部三元组，证明同构唯一性和有限阶的 2 幂约束。本文仅限制个数，极大缺陷还包括三异点失败。[Drápal 原文](https://dml.cz/bitstream/handle/10338.dmlcz/118571/CommentatMathUnivCarolRetro_34-1993-2_1.pdf#page=2)
4. **最大非结合拟群的目标不同。** Drápal–Wanless 用二次正交映射研究只有全相等输入才能成功的拟群。非平凡交换表早已排除这一现象。另一条 antiassociative magma 文献要求所有输入失败，也不适用。[Drápal–Wanless 原文](https://www.numdam.org/item/10.5802/alco.165.pdf) [Antiassociative magmas 的出版方摘要](https://link.springer.com/article/10.1007/s10231-024-01512-5)
5. **俄文检索的补充。** K. D. Tsaregorodtsev 讨论一般及特殊拟群的结合指数并列出相关旧文。拟群要求每个平移可逆。偶阶交换幂等表不可能是拟群，因为每个符号在拉丁表中出现偶数次，在对称幂等表中却出现奇数次。偶阶下界问题须离开该类。[原文及英文摘要](https://intsysmagazine.ru/pdfs/28-3/28-3-tsaregorodsev.pdf)

**目前可以划出的增量。** 交换性基本界和奇数阶最小值已有出处。最大值 $n^3-4$ 只需在旧反序论证上增加幂等性的一步吸收分析和三元例。四阶的 22 及所有偶数 $n\ge6$ 的 $n^2$ 需另论。上述文献不直接给出这些结论。本项目的独立推导见论文 §§2–3。该比较不能给出最早发表时间。

### 完整取值集合

- Kepka–Trch 第 I 篇 §7.2 在不加运算恒等式时，对 $n\ge3$ 得到全部 $0$ 到 $n^3$ 的成功数。他们从 3、4、5 阶出发，用两点和三点上的变换扩张来平移区间。第 10.1 节把相应结果追溯到 Climescu 的论文。本轮只按这两份后续原文转述该溯源，未声称直接核过 1947、1955 的证明。[第 I 篇 §§7、10](https://dml.cz/bitstream/handle/10338.dmlcz/142647/ActaCarolinae_033-1992-1_7.pdf#page=14)
- [第 I 篇第 86 页 §10.4](https://dml.cz/bitstream/handle/10338.dmlcz/142647/ActaCarolinae_033-1992-1_7.pdf#page=19) 确有对若干受限类求 specass 的问题。逐页核对扫描图像可见英文清单中 “commutative groupoids” 重复出现，另列了幂等类，没有明确拼出交换幂等交类。不能代作者改字，也不能声称解决了 §10.4 全部问题。
- Grošek、Kňazovický 2026 第 2 节的定理 2.7 与 Algorithm 1 给一般原群的失败数范围和递归构造，以低阶底表加扩张为起点。第 4 节涉及一次移动一个有序格的设想。对称、幂等、失败数必须为偶数的条件都没有作为该定理的假设。故“底表加区间递归”本身有先例，本稿要说明的是如何维持两条恒等式及强制修复代价。[全文](https://reference-global.com/download/article/10.2478/tmmp-2026-0017.pdf) [DOI](https://doi.org/10.2478/tmmp-2026-0017)
- Csákány–Waldhauser 的 associative spectrum 记录固定运算在各个元数上由括号化得到多少个不同的正则运算。本文固定阶、变动二元表、计数三元赋值，两种“谱”不等价。[原文定义](https://arxiv.org/pdf/1102.2124)

**可复核增量。** 对交换幂等类，$n\ge5$ 时排除正数 2 及奇数，其他不超过 $n^2(n-1)$ 的偶数全部可达。三块拼接的额外成功计数、两段覆盖与修复地址可同时使用。本轮增加了重复类型和双和集方法，使 $n\ge15$ 的证明不需要 5–14 阶的完整性，也不需要原始大文件。

### 给定缺陷下的距离与稳定性

| 文献与定位 | 已核实的结论及方法 | 与本文的差别 |
|---|---|---|
| [Kepka–Trch II，1993，§§1.1、12.2](https://dml.cz/bitstream/handle/10338.dmlcz/142652/ActaCarolinae_034-1993-1_3.pdf) | 同载体、所有有序格、任意结合目标。通过分类单格改动，距离 1 给 $1\le\mathrm{ns}\le2n(n-1)$ | 从小距离界定失败数。本文固定 $D=k$，求交换幂等输入到半格的最坏无序对距离 |
| [Trch IIIA，2009，推论 3.12](https://dml.cz/bitstream/handle/10338.dmlcz/142781/ActaCarolinae_050-2009-1_6.pdf) 与 [Batíková、Dvořáková、Trch，2014](https://ijpam.uniud.it/online_issue/201432/51-BatikovaDvorakovaTrch.pdf) | 用 SH 原群的扩张、有限化或分层构造，给出指定正整数半群距离的例子。前者只有一次有序失败 | 一次失败在交换表中不可能。任意大绝对费用也未控制同时变化的阶与失败数 |
| [Kátai-Urbán、Waldhauser，2024，§2.2](https://www.math.u-szeged.hu/~katai/publi/assoc_honlap.pdf) 及 [正式版本](https://doi.org/10.1007/s00012-024-00854-8) | 定义 2.2 与命题 2.7 区分两种指标，以一整行和一整列完全保留导出 $\mathrm{ns}=n^3$ 时 $\mathrm{sdist}\ge n$。另研究图代数特有距离 | 本文 $D\le n^3-n^2$，约束来自指定无序对及外部输出计费，覆盖每个适用的精确缺陷 |
| [Donovan 等，2016，§3(i)](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/106E422129090B2532AA84BB7234360E/S0008439500019603a.pdf/distributive_and_antidistributive_mendelsohn_triple_systems.pdf#page=11) | 明写射影 Steiner 拟群的二元向量删零表，异元相加、平方幂等，讨论反分配性 | 同载体任意半群的距离估计是第五轮的另一个论证。表本身有明确来源，加回零后给出廉价群扩张 |

**项目内部的先后关系。** [固定缺陷稿](../work4/paper.tex) 已有 24 阈值、26 例外和固定缺陷结论。[第五轮稿](../work5/paper.tex) 已有共享核作用、任意外部输出的计费、固定 $\lambda<1$ 的统一增长及另一个同载体半群反例。第六轮补稿处理 $k/n^3$ 可趋近 1 的区间，给全部阶数和精确谱。本轮审查另给可重复的类型计数、双和集证明和 96 条短指令。以上描述项目稿间的增量，不是相对于全球文献的优先权声明。

## 三、覆盖范围与可复查性

检索采用英文及变音拼写、俄文关键词、题名精确查询、原文参考文献和作者目录双向扩展。主题包括 associative triples、index of nonassociativity、associativity index、specass、maxas、minas、commutative idempotent groupoids/magmas、semigroup distance、distance to semilattices、almost associative operations、associativity defect、Hamming distance、stability、repair、prescribed number of associative triples。另查 11.2(ii)、系列号及第 IX 篇副标题的不同写法。参见 [查询快照](results/bibliography.json)。其中只留元数据及计数，不保存文献全文。

主要缺口为没有可完整导出的 MathSciNet、Web of Science、Scopus 和 Google Scholar 全量被引集合，早期论文 OCR 对连字符、重音、公式和章号识别不稳定，跨语种学位论文、会议资料、非正式解答以及刚上线的稿件可能漏检。对只找到索引、没有可靠数学原文的候选，不从标题反推定理。没有联系作者、投稿或上传本项目材料。
