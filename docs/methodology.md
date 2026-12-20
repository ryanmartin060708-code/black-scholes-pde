# Numerical methodology

## Replication and benchmark

Let $S$ be spot, $K>0$ strike, $T$ maturity, $r$ a continuously compounded rate and $\sigma$ annualized volatility. Time is in years. Assume frictionless continuous trading, no dividends, constant parameters and European exercise. Write $dS=\mu S\,dt+\sigma S\,dW$. A locally self-financing hedge holding one option and short $V_S$ shares cancels the Brownian increments. Itô's formula and the risk-free return on the hedge imply

$$V_t+\tfrac12\sigma^2S^2V_{SS}=r(V-SV_S).$$

The physical drift drops out. With $\tau=T-t$ and $q=1$ for a call or $-1$ for a put, the initial value at $\tau=0$ is $\max(q(S-K),0)$. The lognormal expectation has the closed form

$$V=q[S\Phi(qd_1)-Ke^{-r\tau}\Phi(qd_2)],\qquad
d_1=\frac{\ln(S/K)+(r+\sigma^2/2)\tau}{\sigma\sqrt{\tau}},\quad d_2=d_1-\sigma\sqrt{\tau}.$$

Here $\Phi$ is the standard normal CDF. At zero volatility or zero remaining time the code evaluates the discounted deterministic payoff directly. At zero spot the call vanishes and the put equals the discounted strike. Subtracting the payoffs gives the parity identity $C-P=S-Ke^{-r\tau}$.

## Conservative spatial discretization

Define $D=\tfrac12\sigma^2 S^2$, $b=(r-\sigma^2)S$ and $c=2r-\sigma^2$. Then

$$V_\tau=F_S-cV,\qquad F=DV_S+bV.$$

The product rule gives $D'+b=rS$ and $b'-c=-r$. Dropping the derivative of either coefficient changes the model.

Split $[0,L]$ into $N$ cells of width $h=L/N$. Centers are $(i+1/2)h$ for $0\le i<N$. Integrate over each cell, divide by $h$ and approximate the cell average by its midpoint value. The initial payoff is sampled at centers. When a cell straddles the strike this quadrature sees a kink.

$$\dot V_i=(F_{i+1/2}-F_{i-1/2})/h-cV_i.$$

![Shared face fluxes](../results/plots/control_volumes.png)

For each internal face between $i$ and $i+1$, let $F_{i+1/2}=a_iV_i+u_iV_{i+1}$. Evaluate $D,b$ at the face.

| Scheme | $a_i$ | $u_i$ |
|---|---|---|
| Central | $-D/h+b/2$ | $D/h+b/2$ |
| Upwind | $-D/h+\min(b,0)$ | $D/h+\max(b,0)$ |

The physical advection velocity is $-b$. Each interior row of $A$ has entries $-a_{i-1}/h$, $(a_i-u_{i-1})/h-c$, $u_i/h$. Internal face contributions telescope in the global balance.

At zero spot both flux coefficients vanish, so the lower value is used for interpolation and the net left flux is zero. At $L$ use $B=L-Ke^{-r\tau}$ for calls and $B=0$ for puts. The linear far-field approximation improves as $L$ increases. With a half-cell gradient the right flux is

$$F_R=2D(L)(B-V_{N-1})/h+b(L)B.$$

For upwind outflow ($b(L)<0$), the drift uses the last cell instead of $B$. Add the known boundary terms divided by $h$ to $f(\tau)$. The default cutoff is the greater of $4K$ and twice the maximum of spot, strike and discounted strike. The spot estimate uses linear interpolation including the boundary values.

## Backward Euler and the linear solve

$$M V^{n+1}=V^n+\Delta\tau f(\tau_{n+1}),\qquad M=I-\Delta\tau A.$$

With subdiagonal $l_i$, diagonal $d_i$ and superdiagonal $u_i$ of $M$, store $m_i=l_i/d_{i-1}$ and replace $d_i$ by $d_i-m_i u_{i-1}$ in increasing row order. Reject unsafe pivots. For each right side replace $y_i$ by $y_i-m_i y_{i-1}$, then solve from the last row up using $x_i=(y_i-u_ix_{i+1})/d_i$ with the last upper term zero. The factorization is reused because only the boundary forcing changes. Work is $O(NN_t)$ with $O(N)$ working storage or $O(NN_t)$ for the optional history.

For a mode with eigenvalue $\lambda$, backward Euler has amplification $1/(1-\Delta\tau\lambda)$, bounded by one in magnitude for $\Re\lambda\le0$. This modal result alone does not guarantee positivity. Central interior weights give nonnegative off-diagonals only when $|b|h\le2D$. Check this near zero, particularly at low volatility. Upwind enforces the off-diagonal signs at the cost of numerical diffusion. Backward Euler is first order in time. Smooth interior central flux differences have second-order spatial consistency. Boundary closure, payoff regularity and interpolation can affect observed rates.

## Simulation and uncertainty

Under risk-neutral drift $r$, independently sample standard normals $Z$ and compute

$$S_T=S_0\exp((r-\sigma^2/2)T+\sigma\sqrt T Z),\qquad X=e^{-rT}\max(q(S_T-K),0).$$

Terminal simulation is exact in time. The path routine instead samples log increments on a time grid for display. The estimator is the sample mean of $X$. In paired mode replace each observation with $[X(Z)+X(-Z)]/2$. With $m$ independent observations the estimated standard error is $s/\sqrt m$ using sample standard deviation. Batch means and centered sums of squares are merged including the between-batch correction. The approximate 95% interval is the estimate plus or minus 1.96 standard errors. A rare payoff can give zero observed variance when no simulated path exercises. That interval is unreliable.

The signed diagnostic is (PDE price minus Monte Carlo estimate) divided by the standard error. An interval covers the analytical value with approximately 95% probability under repeated sampling when the normal approximation holds. The seed study repeats each configuration 30 times. The two contract benchmarks reuse the same normal draws, so their errors can be correlated.

## Measuring accuracy

For cell errors $e_i$, report mean absolute error, root mean square error, $h\sum|e_i|$, $\sqrt{h\sum e_i^2}$ and $\max|e_i|$. Relative and percentage means exclude analytical magnitudes at or below $10^{-10}$ and can still be dominated by tiny tail prices. The separate spot error includes interpolation.

For positive errors at successive widths the observed order is $\log(E_1/E_2)/\log(h_1/h_2)$. The first row has no predecessor. In the spatial study extrapolate $2V_{1000}-V_{500}$ in time to cancel the leading time error. The production solve uses ordinary backward Euler. At 25 and 50 cells the strike changes position relative to the cell faces. From 100 cells onward it stays aligned. In the temporal study compare $|V_m-V_{2m}|$ at 800 cells to suppress fixed spatial bias.

![Successive time refinements](../results/plots/time_convergence.png)

The finest spatial orders were 2.001 (central) and 1.064 (upwind). The last temporal slope was 0.9999. At 400 cells the extrapolated call price was 10.452947, above the formula by about 0.00236. The 500-step result was lower by about 0.00210, explaining its smaller net error. At 80% volatility the fixed-width domain sweep reduced absolute call error from 0.01370 at 400 to 0.00880 at 1200. Further boundary expansion alone has diminishing returns.

The strike and volatility sweeps keep the upper boundary at 400. The runtime study uses a warm-up, five timed calls and a separate peak allocation measurement with Python tracemalloc. This is traced allocation size, not total process memory. The formula returns one scalar, the PDE returns a full curve and Monte Carlo prices one contract. The efficiency plot uses one simulation seed, so the realized error need not decrease monotonically. See [timings](../results/data/runtime_analysis.csv) and [environment](../results/data/environment.txt).

## References

- Fischer Black and Myron Scholes (1973). [The Pricing of Options and Corporate Liabilities](https://doi.org/10.1086/260062). Model and replication.
- Randall J. LeVeque (2002). [Finite Volume Methods for Hyperbolic Problems](https://www.cambridge.org/core/books/finite-volume-methods-for-hyperbolic-problems/97D5D1ACB1926DA1D4D52EAD6909E2B9). Conservation and upwind fluxes.
- Paul Glasserman (2003). [Monte Carlo Methods in Financial Engineering](https://link.springer.com/book/10.1007/978-0-387-21617-1). Simulation and variance reduction.
