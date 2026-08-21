% Subset selection: pick a subset of 10 weighted items whose total weight
% falls in [15, 20]. Many subsets satisfy the range, differing in which
% items they include -- a good target for sampling diverse feasible
% subsets rather than always landing on the same one.

item(1..10).
weight(1,3). weight(2,5). weight(3,2). weight(4,8). weight(5,4).
weight(6,6). weight(7,1). weight(8,7). weight(9,9). weight(10,2).

{ selected(I) : item(I) }.

:- #sum { W,I : selected(I), weight(I,W) } < 15.
:- #sum { W,I : selected(I), weight(I,W) } > 20.

#show selected/1.
