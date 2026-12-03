# Finite-bias current at fixed contacts

## Claim and model

Take an exactly `N`-site connected noninteracting serial chain with equal energy-independent physical endpoint rates $`\Gamma_L=\Gamma_R=\Gamma>0`$. The symbols denote the full rates, with half rates in the retarded Green function. Two independent free-fermion reservoirs at equal inverse temperature $`\beta`$ have midpoint chemical potential $`\mu`$ and positive bias $`\Delta\mu`$. Use steady-state signed particle counts, with the long-time limit taken at each finite $`N`$. Units are $`\hbar=k_B=1`$. Let

```math
a=\beta\Delta\mu/2,\qquad d_0=\tanh(a/2),\qquad f=f_N,\qquad \lambda=\log(1/f).
```

Maximize average current $`J`$ subject to the absolute Fano ceiling $`F\le \mathrm{csch}(a)+d_0 f`$. Let $`f_N\to0`$ with $`f_N\ge C/N^2`$ for a sufficiently large absolute $`C`$, $`a_N/\lambda_N\to A\in(1,\infty)`$, and $`\beta_N\Gamma/\lambda_N^2\to B\in(0,\infty)`$. The leading current is

```math
J_N^*\sim \min\left\{\frac{\Gamma}{\lambda},\frac{a-\lambda}{\pi\beta}\right\}.
```

The theorem includes the crossover between the two branches. The first term is set by the contacts. The second is set by the energy range over which the reservoir occupations support low-noise transmission. The thermal branch applies even when the thermodynamic floor is already much smaller than the Fano ceiling.

## Exact normalized noise and two upper bounds

For physical transmission $`T(E)`$, put $`z=\beta(E-\mu)`$,

```math
d(E)=f_L(E)-f_R(E)=\frac{\sinh a}{\cosh a+\cosh z},\qquad
h(E)=\frac{d(E)}{d_0}=\frac{\cosh a+1}{\cosh a+\cosh z},\qquad q(E)=T(E)h(E).
```

The Landauer signed-count formulas are $`2\pi J=\int Td`$ and $`2\pi V=\int[T g-T^2d^2]`$, where $`g=f_L(1-f_R)+f_R(1-f_L)=d\coth a`$ and $`V`$ is the count-variance rate. Therefore

```math
J=\frac{d_0}{2\pi}\int q,\qquad
F=\mathrm{csch}(a)+d_0\frac{\int q(1-q)}{\int q}.
```

This uses $`\coth a-d_0=\mathrm{csch}(a)`$. The [reflection sum rule](contact_rate.md#exact-reflection-integral-and-the-asymmetric-bound) gives $`\int-\log(1-T)\le2\pi\Gamma`$. Since $`0\lt q\le T`$, the same upper bound holds for $`\int-\log(1-q)`$. Jensen for the decreasing convex function $`x\mapsto-\log(x)/(1-x)`$ with measure $`q\,dE/\int q`$ gives $`J\le d_0\Gamma(1-f)/\log(1/f)`$.

For the thermal bound, use $`1-q\ge 1-h=(\cosh z-1)/(\cosh a+\cosh z)`$. Set $`t=f\exp(\sqrt\lambda)`$. The region $`1-h>t`$ contributes at most $`f/t=\exp(-\sqrt\lambda)`$ of the total current, by the ceiling on $`\int q(1-q)`$. The other region is an interval with halfwidth

```math
\beta^{-1}\mathrm{arcosh}\!\left(\frac{1+t\cosh a}{1-t}\right)=\beta^{-1}(a-\lambda+\sqrt\lambda+o(1)) .
```

The equality follows from $`a-\lambda\sim(A-1)\lambda`$, so the argument of the inverse hyperbolic cosine diverges and $`t`$ tends to zero. Since $`q\le1`$, $`J`$ is at most $`d_0`$ times this halfwidth divided by $`\pi(1-f/t)`$. This proves the second asymptotic upper bound, uniformly over chains.

## A chain attaining both branches

Let $`n=N-2`$ and use the [shifted-root Chebyshev polynomial](fixed_contact_frontier.md#2-move-just-the-outer-reflection-zeros) $`p=p_{n,b}`$ of degree $`n`$ with ripple amplitude $`b=\kappa\sqrt f`$, where $`\kappa>0`$ is an absolute small constant. Choose $`C`$ large enough that $`b\ge1/n`$ for sufficiently large $`N`$. The [full-line estimates](fixed_contact_frontier.md#3-bound-the-noise-on-the-whole-energy-axis) on the dimensionless energy $`x`$ are

```math
\begin{aligned}
\int_{-1}^1 p^2 &= O(b^2+n^{-2}),\\
\int_{|x|>1}\frac{1}{1+p^2} &= O(n^{-2}),\\
\mathcal A_0 &= \int_{\mathbb R}\log(1+p^{-2})=4\log(1/b)+O(1).
\end{aligned}
```

The exterior integral of $`\log(1+p^{-2})`$ is separately $`O(n^{-2})`$. Multiply by one quadratic factor and define

```math
P_K(x)=p(x)(1+x^2/K^2),\qquad K\ge1,\qquad T_K(x)=\frac{1}{1+P_K(x)^2}.
```

The resulting polynomial has degree $`N`$. The [synthesis for arbitrary real polynomials](realization.md) realizes it by a connected Jacobi chain with exactly $`N`$ sites and equal physical rates. The sum of absolute imaginary parts of its reflection roots is exactly $`2K`$ because the inherited $`n`$ roots are all real and the new two are $`\pm iK`$. With $`\mathcal A_K=\int\log(1+P_K^{-2})`$, the exact root sum rule gives $`\Gamma_{\mathrm{raw}}=\mathcal A_K/(2\pi)+2K`$. The complex roots add to the contact rate alongside the reflection-area term.

The added factor is between 1 and 2 inside the band. There $`0\le\log(1+p^{-2})-\log(1+P_K^{-2})\le2\log(1+x^2/K^2)`$ almost everywhere. The difference outside is nonnegative and at most the inherited exterior area. Hence $`\mathcal A_K=\mathcal A_0+O(1)`$ uniformly in $`K\ge1`$ and $`N`$. As $`4\log(1/b)=2\lambda+O(1)`$, this proves

```math
\Gamma_{\mathrm{raw}}=\lambda/\pi+2K+O(1),
```

with an additive uniform error for fixed ripple fraction $`\kappa`$. The bound on the band-integrated partition noise increases by at most a factor of four, and the exterior transmission mass only decreases.

Define $`W_* = \min\{\pi\Gamma/\lambda,(a-\lambda)/\beta\}`$, $`\eta=\lambda^{-1/3}`$, and $`W_0=(1-\eta)W_*`$. Choose $`K=[\Gamma/W_0-\lambda/\pi]/2`$. For large $`N`$ it exceeds 1 since $`W_*\le\pi\Gamma/\lambda`$ and $`\eta\lambda\to\infty`$. After scaling all Hamiltonian coefficients and rates by $`w=\Gamma/\Gamma_{\mathrm{raw}}`$, the physical rates are exactly $`\Gamma`$ and $`w=W_0(1+O(1/\lambda))`$. Shift all onsite energies by $`\mu`$ to center the transmitted band. The dimensionless $`x`$ is then $`(E-\mu)/w`$. The relative rate error tends to zero because $`\Gamma/W_0=\Theta(\lambda)`$ under the assumed limits. In particular $`w/W_*\to1`$ and $`\beta w\le (1-\eta/2)(a-\lambda)`$.

For $`|x|\le1`$, $`1-h(\mu+w x)\le2\exp(\beta w-a)=o(f)`$. With $`q=T_Kh`$, the denominator $`\int q\,dx=2+o(1)`$. Pointwise $`q(1-q)\le 1-T_K+1-h`$ inside and $`q(1-q)\le T_K`$ outside. The inside partition integral is at most $`4\int_{-1}^1p^2`$. The exterior transmission is $`O(n^{-2})`$. Thus

```math
\frac{\int q(1-q)\,dx}{\int q\,dx}\le C_1\kappa^2 f+C_2n^{-2}+o(f),
```

for absolute constants $`C_1,C_2`$. Fix $`\kappa`$ sufficiently small then $`C`$ sufficiently large to meet the target for sufficiently large $`N`$. Current is $`d_0 w\int q\,dx/(2\pi)\sim W_*/\pi`$. In a strict reservoir-limited regime, the complex roots carry a positive asymptotic proportion of the fixed physical contact rate, allowing the fit to a narrower thermal window without raising the calibrated in-band ripple. This separates the thermal and reflection contributions at inverse-square excess noise.

## Comparison and scope

The [coherent-transport uncertainty relation](../references/RELATED_WORK.md#brandner2025) already gives the thermal floor. Ideal centered boxcars minimize the thermal contribution in the [unrestricted transmission problem](../references/RELATED_WORK.md#finite-bias-comparisons). At fixed physical contact rate the area inequality precludes a perfect boxcar of nonzero width. The two complex reflection zeros let the chain fit the thermal width while preserving the same physical contacts and the inverse-square scale of the excess noise.

The limits concern steady-state signed counts with equal reservoir temperatures and flat contacts. The near-center regime in which $`a-\lambda=o(\lambda)`$, unequal temperatures, and fabrication tolerances need separate analysis. The [verification guide](../verification/README.md#finite-bias-frontier) gives numerical integrals across the three regimes and independent small-chain realization checks.
