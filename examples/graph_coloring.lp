% Small 3-coloring instance with many valid colorings -- a good sanity
% check for XOR-diversified solving: plain enumeration tends to cluster
% around similar colorings first, diverse solving should spread them out.

node(1..6).
edge(1,2). edge(1,3). edge(2,3). edge(3,4). edge(4,5). edge(5,6). edge(4,6). edge(2,5).
edge(X,Y) :- edge(Y,X).

color(red;green;blue).

1 { assign(N,C) : color(C) } 1 :- node(N).
:- edge(N,M), assign(N,C), assign(M,C).

#show assign/2.
