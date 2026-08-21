#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""XOR/parity propagator for diversifying clingo's answer sets.

This propagator does not interfere with clasp's own propagation. It only
checks -- once per candidate assignment -- whether the truth values of a
random parity ("XOR") constraint over a chosen set of literals match the
parity picked for that constraint. On mismatch it hands clasp a nogood and
lets clasp propagate/backtrack from there.

Restricting the search to assignments that satisfy a handful of random
parity constraints is a standard way to steer the solver away from
whatever region of the solution space it would otherwise settle into
first, so that repeated solves/models sample a more diverse set of answer
sets than plain enumeration would.
"""

import math
import random


class XOR:
    """One random parity constraint: `literals` must sum to `parity` mod 2."""

    def __init__(self, literals, parity):
        assert len(literals) > 0
        self.literals = literals
        self.parity = parity


class XORPropagator:
    def __init__(self, xor_constraints=0, seed=None, signatures=None, ratio=0.5):
        """
        xor_constraints: number of random parity constraints to generate
            per solving thread. 0 (default) auto-estimates a value as
            log2(#eligible literals + 1).
        seed: seed for reproducible constraint generation. None (default)
            uses the shared module-level `random` generator, i.e. unseeded,
            matching plain unseeded behavior.
        signatures: iterable of (name, arity) pairs identifying which
            predicates' atoms are eligible to appear in the generated
            constraints. None (default) considers every symbolic atom in
            the grounded program.
        ratio: fraction (0, 1] of the eligible literals to include in each
            generated constraint. Defaults to 1/2.
        """
        self.__states = []
        self.__default_s = xor_constraints
        self.__signatures = list(signatures) if signatures else None
        self.__ratio = ratio
        # Own Random instance, not the `random` module's global state --
        # init() can run per-thread, and mutating global state here would
        # also affect any other code in the process using `random`.
        # seed=None still falls back to the module-global generator,
        # identical to plain unseeded behavior.
        self.__rng = random.Random(seed) if seed is not None else random

    def __collect_literals(self, init):
        if self.__signatures:
            atoms = (
                atom
                for name, arity in self.__signatures
                for atom in init.symbolic_atoms.by_signature(name, arity)
            )
        else:
            atoms = iter(init.symbolic_atoms)

        return [
            init.solver_literal(atom.literal)
            for atom in atoms
            if abs(init.solver_literal(atom.literal)) != 1
        ]

    def init(self, init):
        literals = self.__collect_literals(init)

        if not literals:
            raise ValueError(
                "XORPropagator: no eligible atoms found to build XOR "
                "constraints (check the --diverse-on predicates, if given)"
            )

        if self.__default_s > 0:
            num_constraints = self.__default_s
        else:
            num_constraints = int(math.log(len(literals) + 1, 2))

        print("XOR Constraints: %s"%num_constraints)

        size = max(1, int(len(literals) * self.__ratio))

        self.__states = [[] for _ in range(init.number_of_threads)]

        for thread_id in range(init.number_of_threads):
            for _ in range(num_constraints):
                lits = self.__rng.sample(literals, size)
                parity = self.__rng.randint(0, 1)
                self.__states[thread_id].append(XOR(lits, parity))

    def check(self, control):
        for xor in self.__states[control.thread_id]:
            nogood = []
            count = 0

            for literal in xor.literals:
                if control.assignment.is_true(literal):
                    nogood.append(literal)
                    count += 1
                else:
                    nogood.append(-literal)

            if count % 2 != xor.parity:
                if not control.add_nogood(nogood):
                    return
