Independent checks of the [12,12] and-net candidate.  Start with NOTES_CG.md.
cgtest.py       the independent terminal test: column_test(n, k, adj, flags='WUDAC')
controls.py     validation: cycle finder vs brute force, the 12-variable example and its mutations  (python3 -I controls.py)
gen.py          my own column generator + test:  python3 -I gen.py N M        (PART=0 PARTS=2 to split)
five.py         the five-variable premise as a SAT problem:  python3 -I five.py 5 3000 s
diff_driver.py  for Muse: push the candidate's own columns through cgtest and/or its scalar search. Untested by me.
Logs: g103.log, g113.log, g104_0.log, g104_1.log, five5.log.
Paths: scripts insert /home/claude/work/cg (and controls.py also /home/claude/work/andnet for core.py) on sys.path.
