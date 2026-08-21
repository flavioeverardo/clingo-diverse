% N-Queens: place N queens on an NxN board so none attack each other.
% 92 distinct solutions for n=8 -- a classic target for diverse solving,
% since plain enumeration tends to find visually similar solutions first.

#const n = 8.

row(1..n).
col(1..n).

1 { queen(R,C) : col(C) } 1 :- row(R).

:- queen(R1,C), queen(R2,C), R1 != R2.
:- queen(R1,C1), queen(R2,C2), R1 != R2, C1-C2 == R1-R2.
:- queen(R1,C1), queen(R2,C2), R1 != R2, C1-C2 == R2-R1.

#show queen/2.
