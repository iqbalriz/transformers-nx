// renut-ultimate (2026-12-16, port 800): Beautiful Katamari's hot roots that its job threads run (the miss traces 3, 8 and 12:
// 267 roots, 88 % of the job threads' hot visits, 2.5 % of the main thread's), compiled -O2 -fno-tree-pre (exact: the same
// floating-point rules as -O3) by a declaration with the attribute before each definition. Console (ABBA against the same
// build without the list): main -0.75 %, job pool -1.0 %, render -4.3 %, all threads -2.5 % of CPU. A game's own list: another
// game leaves this file out or makes its own. Checked by tools/tests/hot_opt_list_test.py.
// transformers-nx (2026-12-17): Katamari's 267 roots taken out (its guest addresses); this game has no list of its own yet.
