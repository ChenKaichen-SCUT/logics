# 第六轮研究目录

基线为 [623d347](https://github.com/ChenKaichen-SCUT/logics/tree/623d347af39775b196c949faeb63e69ad441d845)，本地核验日为 2026 年 12 月 20 日。按本轮 [研究指引](source/work6-review.md) 仅在 work6 中工作。未修改旧目录，未读取 reference，未复跑旧分类、旧 SAT 或旧实验，审查期间未推送、投稿或联系外部人员。审查结束后，按用户另行要求将 work6 同步至项目 GitHub 仓库。

## 阅读路线

- [一页中文摘要](summary.pdf) 与 [文字版](summary.md)
- [英文论文](paper.pdf) 和 [LaTeX 源](paper.tex)。正文给出可脱离大档案的极值、15 阶起的谱和全部阶的增长定理。第 7 节区分修复目标，附录 A 是有限证书，附录 B 是独立的大阶论证。
- [逐项审查](review.md)、[证明依赖表](dependencies.md)、[文献查新](novelty_review.md) 与 [检索记录](results/bibliography.json)
- [英文复核说明](REPRODUCE.md)。[本地读者包](reader.zip) 只收英文稿、复核代码、两份正例数据、核验输出和使用说明，解压可查。原补稿在本地 [source](source/) 完整保留。
- [原稿说明](source/README.md)、[原 PDF](source/dense-spectrum.pdf)、[原 TeX](source/dense-spectrum.tex)、[原正例](source/spectrum.tsv)。保留原稿中的旧链接，新文中的书目信息已纠正。

## 核验与编译

在 work6 目录运行。核验只需 Python 标准库，本次使用 Python 3.13.12。前 3 条不读原正例档案。第五条会按同一内容重写本目录的 even_control.txt。最后一条只用于重建短指令的发现过程。

~~~sh
python -B verify.py
python -B compact.py
python -B check_print.py
python -B verify.py archive
python -B stress.py
python -B derive_codes.py
~~~

| 输出 | 实际范围 |
|---|---|
| [seeds.txt](results/seeds.txt) | 1 至 4 阶全部带标号表、四阶锦标赛和正例、五张原显式表 |
| [compact.txt](results/compact.txt) | 双和集及端点核算、文内 96 条指令、5 至 16 阶的整数集合覆盖 |
| [print.txt](results/print.txt) | 从英文 TeX 提取实际排版数据，以有序三元组复核修改码、底表、成功清单和区间端点 |
| [archive.txt](results/archive.txt) | 独立导出目标集，逐一核验所给的 1,331 个键，拒绝重复、遗漏、非法输出 |
| [stress.txt](results/stress.txt) | 734 个拼接实例、17 阶样表、边界取整和稀疏区间检查。另存 [错误推广的六阶负对照](even_control.txt) |
| [discovery.txt](results/discovery.txt) | 从已选的八行底表重建短证书，与文内码表一致 |

编译使用 TeX Live 2026。英文稿两遍 pdflatex，中文摘要两遍 xelatex。英文稿无外置图或 BibTeX 依赖，中文摘要使用 ctexart 的 Fandol 字体。

~~~sh
pdflatex -halt-on-error paper.tex
pdflatex -halt-on-error paper.tex
xelatex -halt-on-error summary.tex
xelatex -halt-on-error summary.tex
~~~

## 原始性和贡献记录

1. 用户提供研究目标、旧项目基线、补稿压缩包和审查要求，指定本轮暂缓固定缺陷枚举。没有把提供材料等同于已经人工核证其证明。
2. 按本轮指引和原说明，收到的 dense-spectrum 补稿由 ChatGPT 在提供材料的对话中推导、编写并执行新核验。它在本轮一直作为待审稿处理。原稿关于生成器逐字节再生的叙述属于来稿记录，本轮未执行其生成器或检查器。
3. 本轮独立审查由当前 Codex 会话实际完成。工作包括重新推导、提出越界反例、编写并运行独立检查程序、提出重复类型推广与双和集证明、将正例压缩成纸上可列的修改码、检索文献、撰写并编译英文稿及中文材料。八张底表取自收到的档案，源码和算术核验独立，数据有共用部分。旧稿共享作用和半群反例在新论文中引明来源并重述。对更早且未确认的具体贡献者不推断。
4. 计算机承担有限逐项比较、整数集合运算、反驳测试和排版内容回读。正文给出可脱离程序的推导及公开小表，附录 A 标出计算机辅助正例。本轮没有人类同行审稿、形式化证明或优先权认证。

原包 dense-spectrum.zip 的 SHA-256 为 ade625b442460f10f701466734a586b1ee0122fe0be87c05029854da18cdbeb9。核对了八个解压项与源包逐字节相同，根目录 work6-review.md 与包内同名文件也相同。目录校验值见 [SHA256SUMS](SHA256SUMS)。
