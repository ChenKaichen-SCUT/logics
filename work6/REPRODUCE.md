# Reader's guide to the finite checks

Read paper.pdf, in particular Sections 2–4 and Appendix A. All commands below run in this directory with standard Python 3.9 or newer. The scripts need no network access, solver, or compiled generator. Each failed check raises an exception. The tables encode strict upper triangles in row order on labels starting at zero.

## Check the manuscript without a witness archive

~~~sh
python -B verify.py
python -B compact.py
python -B check_print.py
~~~

The first command directly counts ordered triples, exhausts all labelled tables of orders 1–4 and checks five words. It does not classify any larger order. The second checks the integer sets in the proof from order 15 onwards. It also evaluates the 96 substitutions of Appendix A by comparing entries reflected across the diagonal for each fixed middle input. It needs no data file.

The third reads the displayed words, lists of successful triples, shifts and substitution codes from paper.tex itself. It checks the printed substitutions by ordered triples and builds the resulting spectra through order 14. It expects the current TeX table syntax. It also compares the codes with the data in compact.py. This guards against a transcription error when typesetting the manuscript.

## Alternative certificate and falsification tests

~~~sh
python -B verify.py archive
python -B stress.py
python -B derive_codes.py
~~~

Archive mode reads source/spectrum.tsv. Before opening it, the program derives all required keys from the induction and the two gluing intervals. It then checks 1,331 different targets and 2,203,331 ordered triples. The final two orders have a little redundancy because each second interval also yields one isolated point below it. Appendix A.1 can be used without this file.

The stress tests use seed 624190. They vary the internal tables and type assignments, reconstruct source/example17.tsv, and check the disjoint unordered pairs. They deliberately violate oddness in construction I at order six and write even_control.txt in this directory. That example is outside the lemma. Finite stress tests are diagnostic and do not establish universal claims.

The final, optional command reconstructs the short codes from eight selected rows in the large certificate using a few zero prefixes and one independent substitution at a time. It is a discovery procedure. Its coverage and search order are not premises of the theorem. Both certificates share some input words.

## Build

Run pdflatex twice on paper.tex. It has no external figures, bibliography files or nonstandard local packages. The mathematical results in the body are independent of the companion manuscripts, except for the background statement concerning the excluded counts. Appendix B explicitly takes one fixed-density theorem from the earlier manuscript as a separate route. No claim of independent formal certification or historical priority is made.
