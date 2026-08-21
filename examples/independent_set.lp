% Independent set: pick at least 4 vertices from a 10-vertex graph such
% that no two picked vertices are connected by an edge. 20 such sets
% exist on this graph, differing in which vertices they include.

node(1..10).
edge(1,2). edge(2,3). edge(3,4). edge(4,5). edge(5,6). edge(6,7). edge(7,8). edge(8,9). edge(9,10). edge(10,1).
edge(1,6). edge(3,8).
edge(Y,X) :- edge(X,Y).

{ in_set(N) : node(N) }.
:- edge(N,M), in_set(N), in_set(M).
:- #count { N : in_set(N) } < 4.

#show in_set/1.
