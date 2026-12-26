"""Radau collocation used by the models that pyomo.dae discretises upstream."""

import numpy as np
from numpy.polynomial import Polynomial, legendre


def radau(ncp):
    """Return the points 0 = tau_0 < ... < tau_ncp = 1 and the matrix adot[k, c] = l_k'(tau_c).

    l_k is the Lagrange polynomial through all points that is 1 at tau_k. The points after 0 are the
    Radau points, the roots of P_ncp(2 tau - 1) - P_{ncp-1}(2 tau - 1).
    """
    roots = np.sort(legendre.legroots([0] * (ncp - 1) + [-1, 1]).real)
    tau = np.concatenate([[0], (roots + 1) / 2])
    tau[-1] = 1
    adot = np.empty((ncp + 1, ncp + 1))
    for k in range(ncp + 1):
        others = np.delete(tau, k)
        lagrange = Polynomial.fromroots(others) / np.prod(tau[k] - others)
        adot[k] = lagrange.deriv()(tau)
    return tau, adot


def grid(breaks, ncp):
    """Lengths of the finite elements and the time of every point (element, collocation point)."""
    tau, _ = radau(ncp)
    lengths = np.diff(breaks)
    return lengths, np.asarray(breaks[:-1])[:, None] + lengths[:, None] * tau[None, :]
