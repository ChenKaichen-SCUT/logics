# 结合律稳定性研究记录

**结论**　对任意有限交换幂等二元运算，设 $D$ 为失败的有序三元组数，$\delta$ 为恢复结合律所需改动的最少非对角无序对数。得到如下带有限计算引理的证明。

$$
\boxed{D\le8\ \Longrightarrow\ \delta\le\lfloor D/4\rfloor}
$$

所以题设 **恰好 $D=8$ 时至多改两对**，且上界最优。五元 `0000001234` 必须改两对。把 $24$ 改为 2、$34$ 改为 3 后，新表就是两条链 $0<1<4$ 和 $0<2<3<4$ 组成的偏序上的交。

## 阅读顺序

1. [原表实验、手算与反例](experiments.md) 给出三、四、五元独立复现和六元补充枚举，区分带标号表与同构类。五元数据的 120 张表恰为一个轨道，代表 `0000001234`，自同构群大小为 1。
2. [一般证明](proof.md) 从 $D=2R+4T+6U$ 推出参与失败的输入元素至多六个。证明中用其他元素诱导的投影分层，给出小表修复放回大表的充分条件，并处理投影合并活跃元素的例外。
3. [有限引理](finite.md) 列出小规模手算分类及更大情形的穷尽方法。[47 份修复证书](certificates.tsv) 涵盖 5199 张带标号小表。小表另有单位和吸收零，其规模不能当作原表规模。
4. [构造程序](construct.py) 可给定一张 $D\le8$ 的表，计算符合证明的改法并验证输出。见[四个运行实例](construct_output.txt)。

## 结果的证据层次

| 类别 | 本次结论及范围 |
|---|---|
| 项目数据复现 | 独立算完 3、4、5 元全部原表的 $D$。恰好 $D=8$ 分别有 0、48、2850 张。五元的 120 行与原文件逐行相符。 |
| 补充实验 | 六元 $D=8$ 共 101520 张、169 类。恰需两对的有 6480 张、12 类。详见[各阶统计](experiments.md)和[反例原表](counterexamples.txt)。 |
| 可手验结论 | $D=2$ 不可能。$D=4,6$ 时恰需一对。$D=8$ 且所有失败输入合起来至多涉及三个元素时也只需一对。小表部分可用三活跃元素的 30 个轨道手验。 |
| 计算机辅助证明 | 任意有限阶的 $D\le8$ 修复上界。理论归约后由完备枚举提供证书，再由独立程序检查证书和 SAT 覆盖性。没有用 Lean 等证明助理形式化。 |
| 潜在新结果 | 将核投影、分层和保留投影的赋值条件用于这里的两对界，是本次独立推导中值得进一步核查的部分。未作首创性认定。 |

## 在项目根目录复核

本次环境为 Python 3.13.12。`python` 可按安装方式替成 `python3` 或 `py -3`。保留前导零，运行时不要用 `-O` 关闭断言。

**只核查一般证明的计算部分和五元主例**，以下命令只需标准库。

```sh
python -B work/blocks.py
python -B work/verify.py
python -B work/construct.py 5 0000001234
```

`blocks.py` 重建全部证书。`verify.py` 独立验证每行和每个轨道，并直接全枚举 $m\le4$。要附加独立 SAT 覆盖检查，运行 `python -B work/verify.py --sat`，本次使用 `python-sat 1.9.dev2`。五个规模均返回 `uncovered block: UNSAT`。[搜索输出](blocks_output.txt)和[核验输出](verify_output.txt)已保存。

**复现实验与反例**，先运行上面的 `blocks.py` 或直接用随附证书。`census.py` 用到 NumPy，本次为 2.4.2。其余两条只用标准库和项目文件。

```sh
python -B work/census.py
python -B work/six.py
python -B work/stress.py
```

对应[独立计数](census_output.txt)、[六元补充](six_output.txt)、[反例与构造检查](stress_output.txt)。`small2.txt` 至 `small5.txt` 给出每个 $D\le8$ 的带标号编码及其 $D$。`classes2.tsv` 至 `classes6.tsv` 给出同构类代表、大小、自同构数、失败结构、最小代价及第一组最优修复。用电子表格查看时将编码列设为文本。

原项目基准命令如下，输出汇总于 [lab_output.txt](lab_output.txt)。

```sh
python -B lab.py
python -B lab.py show 5 0000001234
python -B lab.py scan 3
python -B lab.py scan 4
python -B lab.py check
```

## 已有文献与范围

- Bolan 等在第 14 节第 (8) 问讨论了有限运算在大比例赋值上满足等式时，能否经小改动使其处处成立。这里固定等式为结合律并另加交换、幂等约束，考察绝对失败数很小的情形。[The Equational Theories Project，第 65 页](https://teorth.github.io/equational_theories/paper.pdf#page=65)
- Kátai-Urbán 与 Waldhauser 在第 2.1 节定义非结合指数和到半群的距离。前者与这里的 $D$ 一致。文中一般距离按有序单元格计，目标可以是任意结合运算。本题保留对称性和幂等性，按无序对计费，故不能直接把文中的最优距离除以二。[Measuring associativity: graph algebras of undirected graphs，2024](https://link.springer.com/article/10.1007/s00012-024-00854-8#Sec2)

以上文献用于核对问题背景、定义与计费方式。本轮研究未读 `reference/`，没有对照其中的答案。原始实验程序 `lab.py` 和输入数据 `tables5.txt` 均保持不变。

## 留下一问

能否从两个失败三元子集的交叠方式直接构造满足投影条件的修复，省去四至六个活跃元素的计算分类？
