## T1. F1, disjoint positive clauses: construction and representation (MODEL-UNIT unless named)

| m | n | models | A-COMP cubes | A-COMP calls | A-COMP construct | A-COMP rep bits | O-CE1 cubes | O-CE1 construct+count | O-BDD final nodes | O-BDD peak nodes | O-BDD construct | O-DPLL search (all) | O-CNT count | O-SAT decisions |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 3 | 7 | 3 | 6 | 81 | 384 | 3 | NOT_APPLICABLE | 5 | 5 | 10 | 142 | 23 | 0 |
| 2 | 6 | 49 | 21 | 49 | 1,048 | 2,688 | 9 | NOT_APPLICABLE | 8 | 11 | 44 | 1,360 | 128 | 0 |
| 3 | 9 | 343 | 147 | 350 | 10,078 | 18,816 | 27 | NOT_APPLICABLE | 11 | 20 | 104 | 11,755 | 542 | 0 |
| 4 | 12 | 2,401 | 1,029 | 2,457 | 89,115 | 131,712 | 81 | NOT_APPLICABLE | 14 | 32 | 190 | 97,855 | 2,063 | 0 |
| 5 | 15 | 16,807 | 7,203 | 17,206 | 753,163 | 921,984 | 243 | NOT_APPLICABLE | 17 | 47 | 302 | 794,152 | 7,445 | 0 |
| 6 | 18 | 117,649 | 50,421 | 120,449 | 6,177,022 | 6,453,888 | 729 | NOT_APPLICABLE | 20 | 65 | 440 | 6,323,662 | 26,030 | 0 |
| 7 | 21 | 823,543 | 352,947 | 843,150 | 49,572,696 | 45,177,216 | 2,187 | NOT_APPLICABLE | 23 | 86 | 604 | 49,618,501 | 89,084 | 0 |
| 8 | 24 | 5,764,801 | 2,470,629 | 5,902,057 | 391,343,041 | 316,240,512 | 6,561 | NOT_APPLICABLE | 26 | 110 | 794 | 384,800,509 | 300,125 | 0 |
| 9 | 27 | 40,353,607 | BOUNDED | BOUNDED | BOUNDED | BOUNDED | 19,683 | NOT_APPLICABLE | 29 | 137 | 1,010 | 2,955,901,762 | 998,867 | 0 |
| 10 | 30 | 282,475,249 | BOUNDED | BOUNDED | BOUNDED | BOUNDED | 59,049 | NOT_APPLICABLE | 32 | 167 | 1,252 | NOT_RUN_PREDICTED | 3,291,932 | 0 |
| 11 | 33 | 1,977,326,743 | BOUNDED | BOUNDED | BOUNDED | BOUNDED | 177,147 | NOT_APPLICABLE | 35 | 200 | 1,520 | NOT_RUN_PREDICTED | 10,761,626 | 0 |
| 12 | 36 | 13,841,287,201 | BOUNDED | BOUNDED | BOUNDED | BOUNDED | 531,441 | NOT_APPLICABLE | 38 | 236 | 1,814 | NOT_RUN_PREDICTED | 34,942,187 | 0 |
| 16 | 48 | 33,232,930,569,601 | BOUNDED | BOUNDED | BOUNDED | BOUNDED | 43,046,721 | NOT_APPLICABLE | 50 | 410 | 3,250 | NOT_RUN_PREDICTED | 3,691,256,249 | 0 |
| 24 | 72 | TIMEOUT | BOUNDED | BOUNDED | BOUNDED | BOUNDED | TIMEOUT | TIMEOUT | 74 | 902 | 7,370 | NOT_RUN_PREDICTED | TIMEOUT | 0 |
| 32 | 96 | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | 98 | 1,586 | 13,155 | NOT_RUN_PREDICTED | BOUNDED | 0 |
| 48 | 144 | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | 146 | 3,530 | 29,722 | NOT_RUN_PREDICTED | BOUNDED | 0 |
| 64 | 192 | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | 194 | 6,242 | 52,945 | NOT_RUN_PREDICTED | BOUNDED | 0 |

## T2. F1: reading tasks, from the constructed object (MODEL-UNIT; MODEL-LOG in brackets)

| m | A-COMP decide | A-COMP count | A-COMP nth-canon ×3 | A-COMP enum | O-BDD decide | O-BDD count | O-BDD nth-canon ×3 | O-BDD enum | enum symbols |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 4 [6] | 3 [13] | 33 [75] | 38 [48] | 5 [4] | 9 [65] | 20 [64] | 35 [47] | 21 |
| 2 | 7 [12] | 21 [142] | 94 [415] | 413 [483] | 9 [13] | 18 [152] | 39 [207] | 406 [763] | 294 |
| 3 | 10 [18] | 147 [1,399] | 373 [2,156] | 3,920 [4,410] | 13 [28] | 27 [269] | 58 [446] | 3,885 [8,715] | 3,087 |
| 4 | 13 [24] | 1,029 [12,652] | 2,164 [14,803] | 34,643 [38,073] | 17 [49] | 36 [416] | 77 [781] | 34,412 [84,959] | 28,812 |
| 5 | 16 [29] | 7,203 [108,409] | 14,535 [117,301] | 292,922 [316,932] | 21 [76] | 45 [591] | 96 [1,207] | 291,319 [762,727] | 252,105 |
| 6 | 19 [35] | 50,421 [901,826] | 100,998 [954,683] | 2,403,401 [2,571,471] | 25 [109] | 54 [796] | 115 [1,724] | 2,392,194 [6,515,523] | 2,117,682 |
| 7 | 22 [41] | 352,947 [7,315,445] | 706,075 [7,671,717] | 19,294,436 [20,470,926] | 29 [148] | 63 [1,023] | 134 [2,325] | 19,216,001 [53,844,035] | 17,294,403 |
| 8 | 25 [47] | 2,470,629 [58,170,608] | 4,941,466 [60,645,675] | 152,355,455 [160,590,885] | 33 [193] | 72 [1,280] | 153 [3,022] | 151,806,424 [434,556,199] | 138,355,224 |
| 9 | BOUNDED | BOUNDED | BOUNDED | BOUNDED | 37 [244] | 81 [1,567] | 172 [3,815] | 1,183,705,803 [3,445,429,407] | 1,089,547,389 |
| 10 | BOUNDED | BOUNDED | BOUNDED | BOUNDED | 41 [301] | 90 [1,882] | 191 [4,699] | NOT_APPLICABLE | NOT_APPLICABLE |
| 11 | BOUNDED | BOUNDED | BOUNDED | BOUNDED | 45 [364] | 99 [2,227] | 210 [5,674] | NOT_APPLICABLE | NOT_APPLICABLE |
| 12 | BOUNDED | BOUNDED | BOUNDED | BOUNDED | 49 [433] | 108 [2,594] | 229 [6,733] | NOT_APPLICABLE | NOT_APPLICABLE |

## T3. F1: M-PY phase CPU seconds (MEASURED), unmodified upstream code

| m | compose construct | compose count | compose enum (with hash) | produce_first | produce_count | produce enum (with hash) | enumerate_all | Davis–Putnam | DPLL-JW | CDCL |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 3.6e-05 | 7e-06 | 3.1e-05 | 9.2e-05 | 3.5e-05 | 4.9e-05 | 2.7e-05 | 4e-05 | 5.5e-05 | 6.1e-05 |
| 2 | 0.000108 | 1e-05 | 9.8e-05 | 6e-05 | 0.000105 | 0.000165 | 7.2e-05 | 0.000284 | 0.000221 | 0.000213 |
| 3 | 0.000439 | 2.3e-05 | 0.000337 | 5.4e-05 | 0.000446 | 0.000699 | 0.000629 | 0.00187 | 0.000756 | 0.00156 |
| 4 | 0.00469 | 0.000293 | 0.00402 | 6.5e-05 | 0.00336 | 0.00584 | 0.00761 | 0.0154 | 0.00704 | 0.0201 |
| 5 | 0.0372 | 0.002 | 0.0281 | 8.8e-05 | 0.033 | 0.0512 | 0.0736 | 0.121 | 0.0471 | 0.154 |
| 6 | 0.219 | 0.00971 | 0.137 | 7.5e-05 | 0.154 | 0.255 | 0.416 | 0.933 | 0.393 | 1.01 |
| 7 | 2.03 | 0.159 | 1.7 | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED | 5.23 | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED |
| 8 | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED | NOT_RUN_PREDICTED |

## T4. Orders: A-COMP cubes (M-C), F1 and F12

| instance | natural | closing | reversed | random1 | random2 | random3 | clause-interleaved | ⌈(7/4)^m⌉ | O-CE1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F1-m1 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 2 | 3 |
| F1-m2 | 21 | 21 | 21 | 15 | 15 | 16 | 21 | 4 | 9 |
| F1-m3 | 147 | 147 | 147 | 126 | 126 | 93 | 147 | 6 | 27 |
| F1-m4 | 1,029 | 1,029 | 1,029 | 690 | 819 | 634 | 1,029 | 10 | 81 |
| F1-m5 | 7,203 | 7,203 | 7,203 | 4,462 | 5,621 | 4,321 | 7,203 | 17 | 243 |
| F1-m6 | 50,421 | 50,421 | 50,421 | 31,591 | 38,094 | 30,499 | 50,421 | 29 | 729 |
| F1-m7 | 352,947 | 352,947 | 352,947 | 210,955 | 267,099 | 209,524 | 352,947 | 51 | 2,187 |
| F1-m8 | 2,470,629 | 2,470,629 | 2,470,629 | 1,474,900 | 1,866,165 | 1,457,493 | 2,470,629 | 88 | 6,561 |
| F12-m1 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 2 | 3 |
| F12-m2 | 15 | 17 | 15 | 15 | 15 | 16 | 21 | 4 | 9 |
| F12-m3 | 93 | 115 | 93 | 99 | 94 | 93 | 147 | 6 | 27 |
| F12-m4 | 621 | 801 | 621 | 691 | 651 | 621 | 1,029 | 10 | 81 |
| F12-m5 | 4,263 | 5,603 | 4,263 | 4,851 | 4,335 | 4,858 | 7,203 | 17 | 243 |
| F12-m6 | 29,595 | 39,217 | 29,595 | 33,859 | 30,247 | 29,869 | 50,421 | 29 | 729 |
| F12-m7 | 206,433 | 274,515 | 206,433 | 266,319 | 212,757 | 232,897 | 352,947 | 51 | 2,187 |
| F12-m8 | 1,442,841 | 1,921,601 | 1,442,841 | 1,620,640 | 1,457,785 | 1,460,179 | 2,470,629 | 88 | 6,561 |

## T5. F10: selector position (A-COMP, M-C)

| instance | n | core vars | aux | models (full) | models (projected) | sel-first cubes | sel-first calls | sel-last cubes | sel-last calls | closing cubes | closing calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F10a-k4 | 5 | 4 | 0 | 16 | 16 | 1 | 12 | 16 | 47 | 1 | 7 |
| F10a-k6 | 7 | 6 | 0 | 64 | 64 | 1 | 23 | 64 | 191 | 1 | 9 |
| F10a-k8 | 9 | 8 | 0 | 256 | 256 | 1 | 38 | 256 | 767 | 1 | 11 |
| F10a-k10 | 11 | 10 | 0 | 1,024 | 1,024 | 1 | 57 | 1,024 | 3,071 | 1 | 13 |
| F10a-k12 | 13 | 12 | 0 | 4,096 | 4,096 | 1 | 80 | 4,096 | 12,287 | 1 | 15 |
| F10a-k14 | 15 | 14 | 0 | 16,384 | 16,384 | 1 | 107 | 16,384 | 49,151 | 1 | 17 |
| F10a-k16 | 17 | 16 | 0 | 65,536 | 65,536 | 1 | 138 | 65,536 | 196,607 | 1 | 19 |
| F10a-k18 | 19 | 18 | 0 | 262,144 | 262,144 | 1 | 173 | 262,144 | 786,431 | 1 | 21 |
| F10a-k20 | 21 | 20 | 0 | 1,048,576 | 1,048,576 | 1 | 212 | 1,048,576 | 3,145,727 | 1 | 23 |
| F10b-coretseitin6 | 34 | 9 | 24 | — | — | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED |
| F10b-coretseitin8 | 45 | 12 | 32 | — | — | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED |
| F10b-corerand10s1 | 111 | 10 | 100 | — | — | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED |
| F10b-corerand12s1 | 133 | 12 | 120 | — | — | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED | BOUNDED |

## T6. Unsatisfiable families: construction cost of an empty answer

| instance | n | m | A-COMP calls (natural) | A-COMP construct | A-PROD closures (M-C) | A-PROD consultations | O-BDD peak nodes | O-SAT decisions | O-SAT conflicts | DRAT lines | DRAT |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F5-d10-seed1-n10 | 10 | 100 | 54 | 3,552 | 7 | 587 | 514 | 4 | 7 | 16 | VERIFIED |
| F5-d10-seed1-n16 | 16 | 160 | 174 | 9,796 | 7 | 858 | 2,364 | 6 | 7 | 20 | VERIFIED |
| F5-d10-seed1-n20 | 20 | 200 | 981 | 55,869 | 11 | 1,382 | 9,401 | 4 | 6 | 19 | VERIFIED |
| F5-d10-seed1-n24 | 24 | 240 | 872 | 48,592 | 8 | 1,317 | 26,390 | 5 | 7 | 22 | VERIFIED |
| F5-d10-seed1-n30 | 30 | 300 | 2,798 | 185,649 | 11 | 2,146 | 147,121 | 6 | 7 | 24 | VERIFIED |
| F5-d10-seed1-n40 | 40 | 400 | BOUNDED | BOUNDED | 14 | 3,180 | 2,245,787 | 10 | 11 | 30 | VERIFIED |
| F5-d10-seed2-n10 | 10 | 100 | 52 | 3,645 | 5 | 501 | 565 | 4 | 5 | 15 | VERIFIED |
| F5-d10-seed2-n16 | 16 | 160 | 282 | 18,468 | 5 | 652 | 3,435 | 3 | 5 | 23 | VERIFIED |
| F5-d10-seed2-n20 | 20 | 200 | 540 | 35,922 | 9 | 1,270 | 6,543 | 7 | 9 | 24 | VERIFIED |
| F5-d10-seed2-n24 | 24 | 240 | 1,006 | 67,609 | 9 | 1,599 | 18,400 | 3 | 6 | 30 | VERIFIED |
| F5-d10-seed2-n30 | 30 | 300 | 1,764 | 111,666 | 10 | 1,974 | 131,975 | 8 | 10 | 30 | VERIFIED |
| F5-d10-seed2-n40 | 40 | 400 | BOUNDED | BOUNDED | 6 | 1,716 | 2,416,061 | 6 | 7 | 27 | VERIFIED |
| F8-grapharchive-mobius-V6 | 9 | 24 | 175 | 10,680 | 16 | 308 | 258 | 15 | 16 | 29 | VERIFIED |
| F8-graphprism-V6 | 9 | 24 | 67 | 6,710 | 16 | 300 | 278 | 12 | 13 | 26 | VERIFIED |
| F8-graphrandom-V6 | 9 | 24 | 83 | 7,780 | 16 | 300 | 271 | 15 | 16 | 29 | VERIFIED |
| F8-grapharchive-mobius-V8 | 12 | 32 | 735 | 47,296 | 32 | 724 | 648 | 31 | 32 | 58 | VERIFIED |
| F8-graphprism-V8 | 12 | 32 | 171 | 21,986 | 32 | 708 | 684 | 25 | 26 | 57 | VERIFIED |
| F8-graphrandom-V8 | 12 | 32 | 195 | 23,996 | 32 | 708 | 641 | 25 | 26 | 57 | VERIFIED |
| F8-grapharchive-mobius-V10 | 15 | 40 | 3,007 | 199,568 | 64 | 1,644 | 1,614 | 63 | 64 | 118 | VERIFIED |
| F8-graphprism-V10 | 15 | 40 | 411 | 64,938 | 64 | 1,612 | 1,502 | 51 | 52 | 116 | VERIFIED |
| F8-graphrandom-V10 | 15 | 40 | 915 | 117,548 | 64 | 1,732 | 1,348 | 47 | 35 | 59 | VERIFIED |
| F8-grapharchive-mobius-V12 | 18 | 48 | 12,159 | 821,552 | 128 | 3,668 | 3,988 | 127 | 128 | 237 | VERIFIED |
| F8-graphprism-V12 | 18 | 48 | 955 | 179,482 | 128 | 3,604 | 3,120 | 103 | 104 | 230 | VERIFIED |
| F8-graphrandom-V12 | 18 | 48 | 1,755 | 296,322 | 128 | 3,124 | 1,678 | 73 | 66 | 148 | VERIFIED |
| F8-grapharchive-mobius-V16 | 24 | 64 | 196,095 | 13,464,816 | 512 | 17,700 | 23,584 | 511 | 512 | 1,002 | VERIFIED |
| F8-grapharchive-mobius-V20 | 30 | 80 | 3,143,679 | 216,962,032 | 2,048 | 82,996 | 133,164 | 1,123 | 1,105 | 2,181 | VERIFIED |
| F8-grapharchive-mobius-V30 | 45 | 120 | BOUNDED | BOUNDED | 65,536 | 3,637,340 | 8,519,754 | 1,205 | 1,132 | 2,297 | VERIFIED |
| F8-grapharchive-mobius-V40 | 60 | 160 | BOUNDED | BOUNDED | 2,097,152 | 147,849,348 | TIMEOUT | 1,275 | 1,172 | 2,417 | VERIFIED |
| F9-h2 | 6 | 9 | 14 | 461 | 2 | 33 | 39 | 1 | 2 | 7 | VERIFIED |
| F9-h3 | 12 | 22 | 98 | 4,021 | 9 | 187 | 217 | 6 | 7 | 15 | VERIFIED |
| F9-h4 | 25 | 50 | 8,131 | 377,331 | 52 | 1,525 | 5,055 | 37 | 35 | 61 | VERIFIED |
| F9-h5 | 42 | 93 | BOUNDED | BOUNDED | 375 | 14,335 | 759,394 | 170 | 127 | 183 | VERIFIED |
| F9-h6 | 63 | 154 | BOUNDED | BOUNDED | 3,246 | 150,563 | TIMEOUT | 746 | 471 | 670 | VERIFIED |
| F9-h7 | 88 | 236 | BOUNDED | BOUNDED | 32,781 | 1,788,028 | BOUNDED | 4,917 | 2,774 | 3,684 | VERIFIED |

## T7. F4 random 3-SAT, independent generator, seed 1: M-C, natural order

| d | n | verdict | models | A-COMP cubes | A-COMP calls | A-COMP construct | O-DPLL closures | O-DPLL peak frame elements | n·m | O-BDD peak / final | O-SAT decisions |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 10 | SAT | 214 | 132 | 643 | 35,413 | 20 | 39 | 100 | 159 / 49 | 0 |
| 1 | 16 | SAT | 9,952 | 6,720 | 24,255 | 1,838,485 | 8 | 97 | 256 | 474 / 235 | 0 |
| 1 | 20 | SAT | 84,640 | 68,384 | 400,415 | 35,591,001 | 416 | 172 | 400 | 1,522 / 573 | 0 |
| 1 | 24 | SAT | 616,280 | 409,996 | 2,346,847 | 212,403,137 | 20,008 | 215 | 576 | 4,936 / 2,099 | 0 |
| 1 | 30 | SAT | 28,471,520 | 11,725,488 | 59,668,079 | 6,505,743,229 | 0 | 314 | 900 | 13,269 / 6,292 | 0 |
| 1 | 40 | SAT | 4,754,181,504 | BOUNDED | BOUNDED | BOUNDED | — | — | 1600 | 289,394 / 167,819 | 0 |
| 2 | 10 | SAT | 57 | 44 | 462 | 33,638 | 10 | 68 | 200 | 299 / 62 | 0 |
| 2 | 16 | SAT | 902 | 857 | 6,878 | 683,422 | 20 | 159 | 512 | 1,671 / 300 | 0 |
| 2 | 20 | SAT | 4,747 | 4,026 | 66,455 | 5,950,768 | 53 | 216 | 800 | 7,403 / 1,408 | 0 |
| 2 | 24 | SAT | 20,058 | 17,691 | 296,583 | 29,979,533 | 1,796 | 303 | 1152 | 22,242 / 2,442 | 0 |
| 2 | 30 | SAT | 411,656 | 379,226 | 4,056,726 | 612,042,394 | 1,375 | 441 | 1800 | 114,621 / 16,929 | 0 |
| 2 | 40 | SAT | 19,277,746 | BOUNDED | BOUNDED | BOUNDED | 19,036 | 758 | 3200 | 1,890,173 / 171,162 | 0 |
| 4 | 10 | SAT | 7 | 7 | 241 | 19,252 | 8 | 129 | 400 | 404 / 21 | 0 |
| 4 | 16 | SAT | 1 | 1 | 420 | 27,070 | 13 | 199 | 1024 | 2,200 / 18 | 0 |
| 4 | 20 | SAT | 6 | 6 | 9,845 | 612,813 | 46 | 309 | 1600 | 9,167 / 23 | 17 |
| 4 | 24 | SAT | 2 | 2 | 6,103 | 427,290 | 27 | 306 | 2304 | 26,120 / 25 | 0 |
| 4 | 30 | SAT | 152 | 152 | 105,045 | 9,622,194 | 108 | 565 | 3600 | 146,672 / 306 | 0 |
| 4 | 40 | SAT | 5,610 | BOUNDED | BOUNDED | BOUNDED | 755 | 1,196 | 6400 | 2,244,585 / 2,553 | 24 |
| 4.26 | 10 | SAT | 6 | 6 | 166 | 14,387 | 9 | 135 | 430 | 416 / 21 | 0 |
| 4.26 | 16 | UNSAT | 0 | 0 | 384 | 25,224 | 14 | 209 | 1088 | 2,207 / 1 | 9 |
| 4.26 | 20 | SAT | 2 | 2 | 9,318 | 567,869 | 48 | 328 | 1700 | 9,190 / 21 | 14 |
| 4.26 | 24 | UNSAT | 0 | 0 | 5,551 | 390,837 | 27 | 334 | 2448 | 26,145 / 1 | 16 |
| 4.26 | 30 | SAT | 112 | 112 | 74,903 | 6,506,217 | 101 | 608 | 3840 | 146,732 / 234 | 0 |
| 4.26 | 40 | UNSAT | 0 | BOUNDED | BOUNDED | BOUNDED | 395 | 1,172 | 6800 | 2,245,347 / 1 | 29 |
| 6 | 10 | UNSAT | 0 | 0 | 131 | 10,955 | 9 | 143 | 600 | 460 / 1 | 6 |
| 6 | 16 | UNSAT | 0 | 0 | 268 | 14,882 | 13 | 314 | 1536 | 2,261 / 1 | 9 |
| 6 | 20 | UNSAT | 0 | 0 | 4,114 | 240,797 | 21 | 474 | 2400 | 9,259 / 1 | 6 |
| 6 | 24 | UNSAT | 0 | 0 | 1,825 | 105,793 | 12 | 462 | 3456 | 26,228 / 1 | 11 |
| 6 | 30 | UNSAT | 0 | 0 | 11,799 | 805,190 | 30 | 717 | 5400 | 146,893 / 1 | 11 |
| 6 | 40 | UNSAT | 0 | BOUNDED | BOUNDED | BOUNDED | 63 | 1,310 | 9600 | 2,245,483 / 1 | 17 |
| 8 | 10 | UNSAT | 0 | 0 | 67 | 4,419 | 7 | 193 | 800 | 489 / 1 | 6 |
| 8 | 16 | UNSAT | 0 | 0 | 223 | 12,715 | 9 | 373 | 2048 | 2,315 / 1 | 7 |
| 8 | 20 | UNSAT | 0 | 0 | 2,375 | 148,811 | 16 | 547 | 3200 | 9,330 / 1 | 5 |
| 8 | 24 | UNSAT | 0 | 0 | 1,247 | 70,746 | 10 | 626 | 4608 | 26,315 / 1 | 7 |
| 8 | 30 | UNSAT | 0 | 0 | 4,258 | 271,682 | 18 | 856 | 7200 | 147,003 / 1 | 11 |
| 8 | 40 | UNSAT | 0 | BOUNDED | BOUNDED | BOUNDED | 18 | 1,388 | 12800 | 2,245,641 / 1 | 17 |

## T8. Peak live and cumulative allocation, M-PY (tracemalloc and shim in separate runs) and M-C, F1

| m | compose: tracemalloc peak live, construct | compose: shim cumulative bytes, whole process | produce: tracemalloc peak live, enum | produce: shim cumulative | M-C compose peak live | M-C compose cumulative | runner maxrss compose (KiB) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 29,517 | 7,316,062 | 130,465 | 7,630,059 | 65,664 | 65,664 | 13,652 |
| 2 | 32,781 | 7,318,667 | 135,690 | 7,631,329 | 66,240 | 66,240 | 13,728 |
| 3 | 52,997 | 7,382,544 | 136,950 | 7,632,647 | 70,272 | 70,272 | 13,724 |
| 4 | 251,637 | 8,105,846 | 138,466 | 7,633,657 | 164,032 | 229,568 | 14,124 |
| 5 | 1,419,893 | 14,812,528 | 140,690 | 7,634,336 | 754,816 | 1,213,568 | 16,620 |
| 6 | 10,274,949 | 74,928,097 | 142,611 | 7,635,673 | 5,807,808 | 9,936,576 | 35,744 |
| 7 | BOUNDED | BOUNDED | — | — | 44,848,768 | 78,337,664 | 187,508 |
| 8 | — | — | — | — | 347,495,616 | 615,865,536 | — |

Shim baseline, empty interpreter: 2,622,692 bytes cumulative.

