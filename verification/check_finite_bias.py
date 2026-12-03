#!/usr/bin/env python3
"""Check the finite-bias current frontier and complex-root rate calibration."""

from __future__ import annotations

from dataclasses import dataclass
import json
import math

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import expit

from check_filters import require
from filters import chain_transmission
from frontier_filters import (
    _log_reflection_outside,
    _reflection_in_band,
    reflection_roots,
    synthesize_frontier_chain,
)


def gauss_grid(edges, order):
    nodes, weights = leggauss(order)
    left, right = edges[:-1, None], edges[1:, None]
    scale = (right - left) / 2
    return ((right + left) / 2 + scale * nodes).ravel(), (scale * weights).ravel()


@dataclass(frozen=True)
class FilterQuadrature:
    x_inside: np.ndarray
    power_inside: np.ndarray
    weights_inside: np.ndarray
    x_outside: np.ndarray
    inverse_power_outside: np.ndarray
    weights_outside: np.ndarray
    log_integral_inside: float

    @classmethod
    def prepare(cls, degree, amplitude, order=20, tail=64):
        theta_edges = np.linspace(0, math.pi / 2, degree // 2 + 2)
        theta, theta_weights = gauss_grid(theta_edges, order)
        x_inside = np.cos(theta)
        power = np.fromiter(
            (_reflection_in_band(degree, amplitude, angle)**2 for angle in theta),
            dtype=float, count=len(theta),
        )
        u, u_weights = gauss_grid(np.arange(0.0, tail + 0.5, 0.5), order)
        x_outside = np.cosh(u / degree)
        scaled_offset = 2 * (degree * np.sinh(u / (2 * degree)))**2
        inverse_power = np.fromiter(
            (math.exp(-2 * _log_reflection_outside(degree, amplitude, offset))
             for offset in scaled_offset),
            dtype=float, count=len(u),
        )
        roots = reflection_roots(degree, amplitude)
        root_potential = math.fsum(
            (1 + root) * math.log1p(root) + (1 - root) * math.log1p(-root) - 2
            for root in roots
        )
        log_integral_inside = (
            math.log(amplitude) + (degree - 1) * math.log(2) + root_potential / 2
        )
        return cls(
            x_inside, power, theta_weights * np.sin(theta), x_outside, inverse_power,
            u_weights * np.sinh(u / degree) / degree, log_integral_inside,
        )

    def powers(self, root):
        factor_inside = 1 + (self.x_inside / root)**2
        factor_outside = 1 + (self.x_outside / root)**2
        return (
            self.power_inside * factor_inside**2,
            self.inverse_power_outside / factor_outside**2,
            factor_inside,
        )

    def gamma_raw(self, root):
        power_inside, inverse_power_outside, factor_inside = self.powers(root)
        half_area = (
            self.weights_inside @ (np.log1p(power_inside) - 2 * np.log(factor_inside))
            + self.weights_outside @ np.log1p(inverse_power_outside)
            - 2 * self.log_integral_inside
        )
        return half_area / math.pi + 2 * root

    def physical_moments(self, root, affinity, beta, width):
        power_inside, inverse_power_outside, _ = self.powers(root)
        transmission_inside = 1 / (1 + power_inside)
        transmission_outside = inverse_power_outside / (1 + inverse_power_outside)

        def contributions(x, transmission, reflection):
            occupation, deficit = occupation_profile(affinity, beta * width * x)
            normalized_transmission = transmission * occupation
            normalized_deficit = reflection + transmission * deficit
            return normalized_transmission, normalized_transmission * normalized_deficit

        inside = contributions(self.x_inside, transmission_inside,
                               power_inside * transmission_inside)
        outside = contributions(self.x_outside, transmission_outside, 1 - transmission_outside)
        moment, deficit = (
            self.weights_inside @ inside[index] + self.weights_outside @ outside[index]
            for index in range(2)
        )
        return math.tanh(affinity / 2) * width * moment / math.pi, deficit / moment


def occupation_profile(affinity, offset):
    shift = np.maximum(affinity, offset)
    exp_affinity = np.exp(affinity - shift) + np.exp(-affinity - shift)
    exp_energy = np.exp(offset - shift) + np.exp(-offset - shift)
    denominator = exp_affinity + exp_energy
    occupation = (exp_affinity + 2 * np.exp(-shift)) / denominator
    deficit = np.exp(offset - shift) * np.expm1(-offset)**2 / denominator
    return occupation, deficit


def check_scaling(sites, temperature_ratio, *, order=20, tail=64):
    excess_ceiling = 64 / sites**2
    log_target = math.log(1 / excess_ceiling)
    beta = temperature_ratio * log_target**2
    affinity = 2 * log_target
    grid = FilterQuadrature.prepare(sites - 2, 0.1 * math.sqrt(excess_ceiling), order, tail)
    # Set a finite-size margin using the exact interval for thermal deficit <= f/4.
    pointwise_budget = excess_ceiling / 4
    thermal_cap = math.acosh(
        (1 + pointwise_budget * math.cosh(affinity)) / (1 - pointwise_budget)
    )
    minimum_raw_rate = grid.gamma_raw(1.0)
    target_raw_rate = beta / thermal_cap
    if target_raw_rate > minimum_raw_rate:
        root = brentq(
            lambda root: grid.gamma_raw(root) - target_raw_rate,
            1, 1 + target_raw_rate / 2,
        )
    else:
        root = 1.0
    width = 1 / grid.gamma_raw(root)
    current, excess = grid.physical_moments(root, affinity, beta, width)
    occupation_maximum = math.tanh(affinity / 2)
    contact_bound = occupation_maximum * (1 - excess_ceiling) / log_target
    thermal_threshold = excess_ceiling * math.exp(math.sqrt(log_target))
    thermal_bound = occupation_maximum / (math.pi * beta * (1 - excess_ceiling / thermal_threshold))
    thermal_bound *= math.acosh(
        (1 + thermal_threshold * math.cosh(affinity)) / (1 - thermal_threshold)
    )
    leading_frontier = min(1 / log_target, (affinity - log_target) / (math.pi * beta))
    label = f"N={sites}, beta/lambda²={temperature_ratio:.5f}"
    require(excess <= excess_ceiling, f"{label}: exceeded the Fano ceiling")
    require(current <= min(contact_bound, thermal_bound), f"{label}: violated a current bound")
    return {
        "N": sites, "beta_over_lambda_squared": temperature_ratio, "root": root,
        "current": current, "normalized_fano_excess": excess,
        "current_over_leading_frontier": current / leading_frontier,
        "excess_over_ceiling": excess / excess_ceiling,
    }


def check_small_chain(degree, root):
    amplitude = 1 / degree
    grid = FilterQuadrature.prepare(degree, amplitude)
    physical = synthesize_frontier_chain(degree, amplitude, imaginary_root=root)
    require(physical["H"].shape == (degree + 2, degree + 2), "incorrect augmented site count")
    require(np.all(physical["hoppings"] > 0), "augmented chain disconnected")
    raw_rate = grid.gamma_raw(root)
    contact_error = max(abs(physical[key] - raw_rate) for key in ("Gamma_L", "Gamma_R"))
    require(contact_error < 2e-11, "complex-root area and physical rate disagree")

    width = 1 / raw_rate
    affinity, beta = 4.0, 8.0
    current, excess = grid.physical_moments(root, affinity, beta, width)

    def green_counting_integrand(x, order):
        left = expit(affinity - beta * width * x)
        right = expit(-affinity - beta * width * x)
        transmission = chain_transmission(physical, x)
        forward = transmission * left * (1 - right)
        reverse = transmission * right * (1 - left)
        mean = forward - reverse
        return mean if order == 1 else forward + reverse - mean**2

    direct_current, direct_variance = (
        width * quad(green_counting_integrand, -np.inf, np.inf, args=(order,),
                     epsabs=1e-12, epsrel=1e-11, limit=300)[0] / (2 * math.pi)
        for order in (1, 2)
    )
    computed_fano = 1 / math.sinh(affinity) + math.tanh(affinity / 2) * excess
    current_error = abs(current - direct_current)
    fano_error = abs(computed_fano - direct_variance / direct_current)
    require(max(current_error, fano_error) < 2e-9, "finite-bias counting disagrees with Green calculation")
    return {
        "N": degree + 2, "root": root, "contact_error": contact_error,
        "current_error": current_error, "fano_error": fano_error,
    }


def run_checks():
    ratios = (0.12, 1 / math.pi, 0.65)
    scaling = [check_scaling(sites, ratio) for ratio in ratios
               for sites in (128, 512, 2048, 8192)]
    for row in scaling:
        refined = check_scaling(row["N"], row["beta_over_lambda_squared"], order=28, tail=80)
        for key in ("current", "normalized_fano_excess"):
            require(math.isclose(row[key], refined[key], rel_tol=2e-8, abs_tol=1e-11),
                    f"N={row['N']}: quadrature refinement changed {key}")
    for ratio in ratios:
        relatives = [r["current_over_leading_frontier"] for r in scaling
                     if r["beta_over_lambda_squared"] == ratio]
        require(all(a < b for a, b in zip(relatives, relatives[1:])),
                f"beta/lambda²={ratio}: current ratios did not increase")
    physical = [check_small_chain(8, 1.3), check_small_chain(9, 2.0)]
    return {"quadrature": scaling, "physical": physical}


if __name__ == "__main__":
    print(json.dumps(run_checks(), indent=2))
