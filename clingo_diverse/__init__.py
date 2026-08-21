#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""clingo-diverse: a clingo application that samples a diverse set of
answer sets from an ASP program by restricting the search with random
XOR/parity constraints (see clingo_diverse.propagator.XORPropagator)."""

import sys

import clingo
from clingo.application import Application, clingo_main

from .propagator import XOR, XORPropagator

__all__ = ["XOR", "XORPropagator", "ClingoDiverseApp", "main"]


class ClingoDiverseApp(Application):

    program_name = "clingo-diverse"
    version = "0.1.0"

    def __init__(self):
        self.__plain = clingo.Flag(False)
        self.__xors = 0

    def __parse_xors(self, value):
        try:
            self.__xors = int(value)
        except ValueError:
            return False
        return self.__xors >= 0

    def register_options(self, options):
        options.add_flag(
            "Diverse Solving Options",
            "plain",
            "Run plain ASP solving without the XOR propagator, "
            "for comparison against diverse solving.",
            self.__plain,
        )

        options.add(
            "Diverse Solving Options",
            "xors",
            "Fix the number of random XOR/parity constraints to generate "
            "per solving thread. 0 (default) auto-estimates a value from "
            "the number of eligible atoms.",
            self.__parse_xors,
        )

    def main(self, ctl, files):
        if files:
            for f in files:
                ctl.load(f)
        else:
            ctl.load("-")

        ctl.ground([("base", [])])

        if not self.__plain:
            # Defaults: every atom in the grounded program is eligible for
            # the XOR constraints, and the number of constraints is
            # auto-estimated from how many eligible atoms there are unless
            # --xors overrides it -- no extra setup needed to get a diverse
            # sample of answer sets.
            ctl.register_propagator(XORPropagator(xor_constraints=self.__xors))

        # clingo's own text output (per-model printing, SAT/UNSAT footer,
        # stats) is already wired into the Control and fires on this solve
        # call, so there is nothing further to print here.
        ctl.solve()


def main():
    sys.exit(int(clingo_main(ClingoDiverseApp(), sys.argv[1:])))
