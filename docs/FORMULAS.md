# Formulas of Statystyk

<!-- Generated from the formula specs by nogat_formulas (CMP-2.6); do not edit. -->

## Tier A

| Formula | Function | Status | Version | Mutation score |
|---|---|---|---|---|
| [Mean, standard deviation and skewness of a sample (product moments)](#sample_moments) | `statystyk.frequency.sample_moments` | referenced | 1 | not measured |
| [L-moments and L-skewness of a sample (unbiased probability-weighted moments)](#sample_l_moments) | `statystyk.frequency.sample_l_moments` | referenced | 1 | not measured |
| [Quantiles of the generalized extreme value (GEV) distribution for return periods](#gev_quantiles) | `statystyk.frequency.gev_quantiles` | referenced | 1 | not measured |
| [Quantiles of the log-normal distribution for return periods](#log_normal_quantiles) | `statystyk.frequency.log_normal_quantiles` | referenced | 1 | not measured |
| [Quantiles of the Pearson type III distribution for return periods](#pearson3_quantiles) | `statystyk.frequency.pearson3_quantiles` | referenced | 1 | not measured |
| [Quantiles of the three-parameter Weibull distribution for return periods](#weibull_quantiles) | `statystyk.frequency.weibull_quantiles` | referenced | 1 | not measured |
| [Parameters of a distribution of annual maxima by the method of L-moments](#fit_l_moments) | `statystyk.frequency.fit_l_moments` | oracle only | 1 | not measured |
| [Parameters of a distribution of annual maxima by the method of moments](#fit_moments) | `statystyk.frequency.fit_moments` | referenced | 1 | not measured |
| [Parameters of a distribution of annual maxima by maximum likelihood](#fit_maximum_likelihood) | `statystyk.frequency.fit_maximum_likelihood` | referenced | 1 | not measured |
| [Parameters of a distribution of annual maxima by least squares on the plotting positions](#fit_least_squares) | `statystyk.frequency.fit_least_squares` | oracle only | 1 | not measured |
| [Anderson-Darling statistic A² of a sample against a fitted distribution](#anderson_darling) | `statystyk.frequency.anderson_darling` | oracle only | 1 | not measured |
| [Akaike information criterion of a distribution fitted to a sample](#akaike_information_criterion) | `statystyk.frequency.akaike_information_criterion` | referenced | 2 | not measured |
| [Interval of the quantiles of an L-moments fit by a parametric bootstrap (percentile interval)](#quantile_interval_bootstrap) | `statystyk.intervals.quantile_interval_bootstrap` | oracle only | 1 | not measured |
| [Interval of the quantiles of a maximum-likelihood fit by the delta method (KZGW 2017)](#quantile_interval_delta) | `statystyk.intervals.quantile_interval_delta` | referenced | 1 | not measured |
| [Plotting positions of annual maxima: exceedance probabilities and return periods](#plotting_positions) | `statystyk._types.compute_plotting_positions` | referenced | 1 | not measured |
| [Plotting positions of annual minima: non-exceedance probabilities and return periods](#non_exceedance_positions) | `statystyk._types.compute_non_exceedance_positions` | referenced | 1 | not measured |
| [Mann-Kendall test of a monotonic trend: S, Var(S) with ties, Z and the two-sided p](#mann_kendall) | `statystyk.stationarity.mann_kendall` | referenced | 1 | not measured |
| [Sen's slope of a series with Conover's intercept](#sen_slope) | `statystyk.stationarity.sen_line` | referenced | 1 | not measured |
| [Gilbert's confidence interval of Sen's slope](#sen_interval) | `statystyk.stationarity.sen_interval` | referenced | 1 | not measured |
| [Pettitt's change-point test: K, the change point and the approximate p](#pettitt) | `statystyk.homogeneity.pettitt` | referenced | 1 | not measured |
| [Exact two-sided p-value of the two-sample Kolmogorov-Smirnov D, ties respected](#ks_exact) | `statystyk.homogeneity.ks_exact` | referenced | 1 | not measured |
| [Lag-one serial correlation coefficient and its upper limit for independent values](#lag_one_correlation) | `statystyk.autocorrelation.lag_one_correlation` | oracle only | 1 | not measured |
| [Values of the duration curve equalled or exceeded on p % of the days (Weibull positions, linear interpolation)](#exceedance_values) | `statystyk.duration.exceedance_values` | referenced | 1 | not measured |
| [Median annual flow-duration curve and its confidence interval by order statistics (binomial coverage, the years independent)](#duration_curve_annual_median_interval) | `statystyk.duration.annual_median_interval` | referenced | 1 | not measured |
| [Mean direction and concentration of times on the circles of their years (Bayliss and Jones)](#circular_mean) | `statystyk.seasonality.circular_mean` | oracle only | 2 | not measured |
| [Least squares fit of the mean and the harmonics of the annual cycle](#harmonic_fit) | `statystyk.harmonics.harmonic_fit` | oracle only | 2 | not measured |
| [Resultant vector of directions with magnitudes and its steadiness](#resultant_vector) | `statystyk.directions.resultant_vector` | oracle only | 1 | not measured |
| [Standard deviation of a sample, with the divisor n - 1](#sample_standard_deviation) | `statystyk.aggregates.sample_standard_deviation` | referenced | 1 | not measured |
| [Coefficient of variation of a sample of a quantity with a true zero](#coefficient_of_variation) | `statystyk.aggregates.coefficient_of_variation` | oracle only | 1 | not measured |
| [Fisher-Pearson coefficient of skewness g1 of a sample](#fisher_pearson_skewness) | `statystyk.aggregates.fisher_pearson_skewness` | oracle only | 1 | not measured |
| [Half-width of the Student t confidence interval of a mean of yearly means](#mean_interval_half_width) | `statystyk.aggregates.mean_interval_half_width` | referenced | 1 | not measured |

<a id="sample_moments"></a>
### Mean, standard deviation and skewness of a sample (product moments)

`statystyk.frequency.sample_moments` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
\bar{x} = \frac{1}{n}\sum_i x_i,\quad s = \sqrt{\frac{\sum_i (x_i - \bar{x})^2}{n - 1}},\quad G = \frac{\sqrt{n(n - 1)}}{n - 2}\,\frac{m_3}{m_2^{3/2}},\quad m_k = \frac{1}{n}\sum_i (x_i - \bar{x})^k
$$

Plain text: `mean = sum(x) / n; s = sqrt(sum((x - mean)**2) / (n - 1)); G = sqrt(n (n - 1)) / (n - 2) * m3 / m2**1.5 with m_k = sum((x - mean)**k) / n`

**Sources**

- Interagency Advisory Committee on Water Data (1982). Guidelines for Determining Flood Flow Frequency, Bulletin 17B of the Hydrology Subcommittee, U.S. Geological Survey, Reston, Virginia, eqs. 2, 3a and 4a (equal to 3b and 4b), pp. 9-10; appendix 12, example 1, table 12-2 and eqs. 12-1 to 12-3 (open) <https://pubs.usgs.gov/unnumbered/70275162/report.pdf>
- WMO (2008). Manual on Low-flow Estimation and Prediction, Operational Hydrology Report No. 50, WMO-No. 1029, sect. 7.6.1, eqs. 7.7 and 7.8, p. 63 (its eq. 7.9 is the biased skewness m3 / m2**1.5); table 7.1, p. 64 (open) <https://library.wmo.int/idurl/4/32176>
- Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17, 261-272, scipy.stats.skew with bias=False: the adjusted Fisher-Pearson standardized moment coefficient G1 = sqrt(n (n - 1)) / (n - 2) m3 / m2**1.5 (open) <https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.skew.html>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4, tables 3.5, 3.10 and 3.13 (pp. 39-55): annual maxima of 0.81 m3/s (Rypienica at Rypin) to 111 m3/s (Czarna at Polana) |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n >= 3 | Interagency Advisory Committee on Water Data (1982). Guidelines for Determining Flood Flow Frequency, Bulletin 17B of the Hydrology Subcommittee, U.S. Geological Survey, Reston, Virginia, eq. 4a: the skewness divides by (N - 1)(N - 2) |
| `values_not_all_equal` | precondition | min(x) < max(x) | Interagency Advisory Committee on Water Data (1982). Guidelines for Determining Flood Flow Frequency, Bulletin 17B of the Hydrology Subcommittee, U.S. Geological Survey, Reston, Virginia, eq. 4a: the skewness divides by S cubed, 0 for equal values |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `mean` | m3/s | real | (-inf, inf) | 4 ulp of the bound |
| `std` | m3/s | real | [0.0, inf) | 4 ulp of the bound |
| `skewness` | - | real | (-inf, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the standard deviation with the divisor n - 1 (Bulletin 17B eq. 3a; WMO-No. 1029 eq. 7.8)
- the skewness G of Bulletin 17B eq. 4a, N sum((X - mean)**3) / ((N - 1)(N - 2) S**3), which is the adjusted Fisher-Pearson coefficient G1 of scipy.stats.skew with bias=False; WMO-No. 1029 eq. 7.9 is the biased m3 / m2**1.5, G (n - 2) / sqrt(n (n - 1))
- the sample in any unit: the mean and the standard deviation in its unit, the skewness without one
- the moments of the deviations from the mean (eqs. 3a and 4a, which Bulletin 17B p. 10 finds less sensitive to the digits carried than the sums of powers of eqs. 3b and 4b), centred twice, on the sample divided by a power of two

**Assumptions**

None stated.

**Validation:** none: the definitions of the sample statistics

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: constraint case values_not_all_equal-violated: m2 = 0 of equal values is refused before the division by m2**1.5
- `gap_propagation`: type case values-nan_element: a gap is refused
- `many_small_terms`: test_long_samples_keep_their_moments
- `moment_cancellation`: limit exact_rational: a mean of 1e9 with a spread of 0.03 against rational arithmetic

**Properties (CMP-6.5)**

- units: homogeneous
- monotonic: `values` increasing
- scaling `unit_of_the_sample`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (`mean` e = 1.0, `std` e = 1.0)
- limit `exact_rational`: the statistics of the definition in exact rational arithmetic
- symmetry `mirror`: the negated sample has the negated mean and skewness and the same standard deviation

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/flood-frequency-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the mean, the standard deviation and the skewness in exact rational arithmetic (fractions) (`tests/unit/test_formulas_flood_frequency.py (limit exact_rational)`)
- established: numpy.mean, numpy.std with ddof=1 and scipy.stats.skew with bias=False (`tests/unit/test_formulas_flood_frequency.py (test_the_moments_are_numpys_and_scipys)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); established implementations (CMP-6.3); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="sample_l_moments"></a>
### L-moments and L-skewness of a sample (unbiased probability-weighted moments)

`statystyk.frequency.sample_l_moments` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
b_r = \frac{1}{n}\binom{n - 1}{r}^{-1}\sum_{j=1}^{n}\binom{j - 1}{r}x_{(j)},\quad \lambda_1 = b_0,\quad \lambda_2 = 2b_1 - b_0,\quad \tau_3 = \frac{6b_2 - 6b_1 + b_0}{\lambda_2}
$$

Plain text: `b_r = n^-1 C(n - 1, r)^-1 sum_j C(j - 1, r) x(j) over the ascending sample x(1) <= ... <= x(n); l1 = b0; l2 = 2 b1 - b0; t3 = (6 b2 - 6 b1 + b0) / l2`

**Sources**

- Hosking, J.R.M. (1990). L-moments: analysis and estimation of distributions using linear combinations of order statistics. Journal of the Royal Statistical Society, Series B 52(1), 105-124, sect. 2: probability-weighted moments and the sample L-moments of their unbiased estimators (author-provided)
- Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), samlmu: the sample L-moments of Hosking (1990) from the unbiased probability-weighted moments (open) <https://cran.r-project.org/package=lmom>
- Asquith, W.H. lmomco: L-moments, censored L-moments, trimmed L-moments, L-comoments, and many distributions, R package version 2.5.8, CRAN, pwm.ub: beta_r = n^-1 C(n - 1, r)^-1 sum C(j - 1, r) x(j:n); lmoms (open) <https://cran.r-project.org/package=lmomco>
- WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.5.1, eqs. 5.25 to 5.27 and table II.5.4, pp. II.5-11 to II.5-12 (open) <https://www.hydrology.nl/images/docs/hwrp/WMO_Guide_168_Vol_II_en.pdf>
- WMO (2008). Manual on Low-flow Estimation and Prediction, Operational Hydrology Report No. 50, WMO-No. 1029, sect. 7.6.2, eqs. 7.11 and 7.12, p. 64; table 7.1, p. 64 (open) <https://library.wmo.int/idurl/4/32176>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4, tables 3.5, 3.10 and 3.13 (pp. 39-55): annual maxima of 0.81 m3/s (Rypienica at Rypin) to 111 m3/s (Czarna at Polana) |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n >= 3 | Asquith, W.H. lmomco: L-moments, censored L-moments, trimmed L-moments, L-comoments, and many distributions, R package version 2.5.8, CRAN, pwm.ub: b2 divides by C(n - 1, 2), 0 for n < 3 |
| `values_not_all_equal` | precondition | min(x) < max(x) | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, table II.5.4: the L-skewness is lambda3 / lambda2, and lambda2 is 0 for equal values |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `l1` | m3/s | real | (-inf, inf) | 4 ulp of the bound |
| `l2` | m3/s | real | [0.0, inf) | 4 ulp of the bound |
| `t3` | - | real | [-1.0, 1.0] | 1e-09 |

**Conventions (CMP-2.3)**

- the unbiased probability-weighted moments b_r of the ascending sample (Hosking 1990; lmom samlmu; lmomco pwm.ub), not the biased estimators of plotting positions
- the L-skewness t3 = lambda3 / lambda2 (WMO-No. 168 table II.5.4)
- the sample in any unit: l1 and l2 in its unit, t3 without one
- lambda2 and lambda3 as the weighted sums of the ordered deviations from the mean that the b_r make (their weights summed first), on the sample divided by a power of two; l1 the mean centred twice
- |t3| = 1 for values all equal but the largest or the smallest; the weighted sums of n values round by up to n ulp, so a t3 within 1e-9 beyond 1 or -1 is set to the bound (its boundary tolerance)

**Assumptions**

None stated.

**Validation:** none: the definitions of the sample statistics

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: constraint case values_not_all_equal-violated: l2 = 0 of equal values is refused before the division by l2
- `gap_propagation`: type case values-nan_element: a gap is refused
- `many_small_terms`: test_long_samples_keep_their_moments
- `moment_cancellation`: limit exact_rational: a mean of 1e9 with a spread of 0.03 against rational arithmetic

**Properties (CMP-6.5)**

- units: homogeneous
- monotonic: `values` increasing
- scaling `unit_of_the_sample`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (`l1` e = 1.0, `l2` e = 1.0)
- limit `exact_rational`: the L-moments of the definition in exact rational arithmetic
- symmetry `mirror`: the negated sample has the negated l1 and t3 and the same l2

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/flood-frequency-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the L-moments of the unbiased probability-weighted moments in exact rational arithmetic (fractions) (`tests/unit/test_formulas_flood_frequency.py (limit exact_rational)`)
- frozen: lmom 3.3 samlmu (Hosking) and lmomco 2.5.8 lmoms (Asquith) on seven samples, R 4.5.3, 2026-11-18 (`tests/oracles/frequency_lmom_r.csv`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="gev_quantiles"></a>
### Quantiles of the generalized extreme value (GEV) distribution for return periods

`statystyk.frequency.gev_quantiles` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
Q_T = \xi + \alpha\,\frac{1 - y^{c}}{c},\quad y = -\ln\left(1 - \frac{1}{T}\right);\qquad Q_T = \xi - \alpha \ln y \ \ (c = 0)
$$

Plain text: `Q_T = loc + scale (1 - y**c) / c with y = -ln(1 - 1/T); Q_T = loc - scale ln y for c = 0 (Gumbel); c is scipy's genextreme shape, k of Hosking, -xi of Coles`

**Sources**

- WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, table II.5.2, p. II.5-5 (the GEV of Stedinger et al. 1993, F(x) = exp{-[1 - kappa (x - xi) / alpha]^(1/kappa)}); sect. 5.6.1, p. II.5-14 (open) <https://www.hydrology.nl/images/docs/hwrp/WMO_Guide_168_Vol_II_en.pdf>
- WMO (2008). Manual on Low-flow Estimation and Prediction, Operational Hydrology Report No. 50, WMO-No. 1029, sect. 7.5, eq. 7.5, p. 62 (the same GEV, kappa > 0 bounded above) (open) <https://library.wmo.int/idurl/4/32176>
- Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17, 261-272, scipy.stats.genextreme, lognorm, pearson3 and weibull_min: isf, the inverse of the survival function (open) <https://docs.scipy.org/doc/scipy/reference/stats.html>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `shape` | $c$ | - | real | (-inf, inf), test bound low -1.0 and high 50.0 (the shapes of Statystyk's estimators: above -1 by the L-moments (where the GEV has a mean), at most 50, the end of the brackets of the L-moment and moment solvers) | unstated | [-0.6, 0.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `loc` | $\xi$ | m3/s | real | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [2.0, 22.2]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `scale` | $\alpha$ | m3/s | real | (0.0, inf), test bound high 1000000.0 (the formulas are homogeneous in the unit of loc and scale (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river) | unstated | [1.0, 19.5]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `return_periods_years` | $T$ | years | real_array | (1.0, inf), test bound high 1000000.0 (a million years lies far beyond every design flood (the Polish rules ask for 5,000 years at most) and tests the far tail of each distribution) | unstated | [2.0, 5000.0]: Rozporządzenie Ministra Środowiska z dnia 20 kwietnia 2007 r. w sprawie warunków technicznych, jakim powinny odpowiadać budowle hydrotechniczne i ich usytuowanie (Dz.U. 2007 nr 86 poz. 579); Dz.U. 2026 poz. 692 repeats its values, załącznik nr 4: the control flood of a structure of class I at p = 0.02 %, 5,000 years; Statystyk's default return periods start at 2 years |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `quantiles` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the shape c of scipy's genextreme, equal to k of Hosking and kappa of WMO-No. 168 and WMO-No. 1029, and to -xi of Coles (2001): c > 0 has the upper bound loc + scale/c, c < 0 a heavy upper tail
- the quantile of the return period T at the annual exceedance probability 1/T, the non-exceedance 1 - 1/T (Polish Q_p% with p = 100/T %, KZGW 2017 eq. 3.7; WMO-No. 168 sect. 5.6.1), computed as the inverse survival function at 1/T, which keeps its digits for long return periods
- loc and scale in the unit of the sample; the formula is homogeneous

**Assumptions**

None stated.

**Validation:** none: the quantile function of the distribution

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: range case return_periods_years-physical_low_inside: T just above 1 puts the non-exceedance probability at 2.2e-16, the far lower tail, finite
- `exp_overflow`: range cases shape-physical_low_test_bound and shape-physical_high_test_bound with the far tails: y**c of c = 50 at T just above 1 and of c = -1 at a million years stay finite

**Properties (CMP-6.5)**

- units: homogeneous
- monotonic: `return_periods_years` increasing, `loc` increasing
- scaling `unit_of_the_sample`: inputs times 2^e (`loc` e = 1.0, `scale` e = 1.0) give outputs times 2^e (`quantiles` e = 1.0)
- limit `closed_form`: the quantile function of the GEV and, at c = 0, of the Gumbel distribution, in decimal arithmetic at 50 digits
- symmetry `location`: a location larger by 1 gives quantiles larger by 1

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/flood-frequency-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the quantile function in decimal arithmetic at 50 digits (`tests/unit/test_formulas_flood_frequency.py (limit closed_form)`)
- frozen: lmom 3.3 quagev at the parameters of pelgev on seven samples, R 4.5.3, 2026-11-18 (`tests/oracles/frequency_lmom_r.csv`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="log_normal_quantiles"></a>
### Quantiles of the log-normal distribution for return periods

`statystyk.frequency.log_normal_quantiles` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
Q_T = \epsilon + e^{\mu} \exp\left(\sigma\,\Phi^{-1}\left(1 - \frac{1}{T}\right)\right)
$$

Plain text: `Q_T = loc + scale exp(s z) with z the standard normal quantile of the non-exceedance 1 - 1/T; loc = 0 is the two-parameter distribution`

**Sources**

- KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), eqs. 3.35 and 3.40, p. 46 (Q_p = epsilon + exp(mu + sigma u_p)); example 3.3, table 3.12, p. 51 (open) <https://kzgw.gov.pl/files/zam-pub/20170402-przeglad-i-aktualizacja-map/zal-2-do-OPZ-ujednolicony-1.pdf>
- WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, table II.5.2, p. II.5-5 and its note a (the three-parameter log-normal with Y = ln(X - xi)) (open) <https://www.hydrology.nl/images/docs/hwrp/WMO_Guide_168_Vol_II_en.pdf>
- Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17, 261-272, scipy.stats.genextreme, lognorm, pearson3 and weibull_min: isf, the inverse of the survival function (open) <https://docs.scipy.org/doc/scipy/reference/stats.html>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `shape` | $\sigma$ | - | real | (0.0, inf), test bound high 5.0 (a shape of 5 spreads the quantiles of T from just above 1 to a million years over a factor of 10**15; the fits of annual maxima stay below 1) | unstated | [0.6, 0.9]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `loc` | $\epsilon$ | m3/s | real | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [0.0, 0.4]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `scale` | $e^{\mu}$ | m3/s | real | (0.0, inf), test bound high 1000000.0 (the formulas are homogeneous in the unit of loc and scale (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river) | unstated | [2.4, 27.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `return_periods_years` | $T$ | years | real_array | (1.0, inf), test bound high 1000000.0 (a million years lies far beyond every design flood (the Polish rules ask for 5,000 years at most) and tests the far tail of each distribution) | unstated | [2.0, 5000.0]: Rozporządzenie Ministra Środowiska z dnia 20 kwietnia 2007 r. w sprawie warunków technicznych, jakim powinny odpowiadać budowle hydrotechniczne i ich usytuowanie (Dz.U. 2007 nr 86 poz. 579); Dz.U. 2026 poz. 692 repeats its values, załącznik nr 4: the control flood of a structure of class I at p = 0.02 %, 5,000 years; Statystyk's default return periods start at 2 years |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `quantiles` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- scipy's lognorm(s, loc, scale): s = sigma, loc = epsilon (the lower bound of KZGW 2017 eq. 3.35), scale = exp(mu)
- the quantile of the return period T at the annual exceedance probability 1/T, the non-exceedance 1 - 1/T (Polish Q_p% with p = 100/T %, KZGW 2017 eq. 3.7; WMO-No. 168 sect. 5.6.1), computed as the inverse survival function at 1/T, which keeps its digits for long return periods
- loc and scale in the unit of the sample; the formula is homogeneous

**Assumptions**

None stated.

**Validation:** none: the quantile function of the distribution

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: range case return_periods_years-physical_low_inside: T just above 1 puts the non-exceedance probability at 2.2e-16, the far lower tail, finite
- `exp_overflow`: range case shape-physical_high_test_bound: exp(5 z) at a million years is 2e10, finite

**Properties (CMP-6.5)**

- units: homogeneous
- monotonic: `return_periods_years` increasing, `loc` increasing, `scale` increasing
- scaling `unit_of_the_sample`: inputs times 2^e (`loc` e = 1.0, `scale` e = 1.0) give outputs times 2^e (`quantiles` e = 1.0)
- limit `closed_form`: loc + scale exp(s z) with an independent normal quantile
- symmetry `location`: a location larger by 1 gives quantiles larger by 1

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/flood-frequency-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- algorithm: loc + scale exp(s z) with z from Python's statistics.NormalDist (`tests/unit/test_formulas_flood_frequency.py (limit closed_form)`)
- frozen: lmom 3.3 qualn3 at the parameters of pelln3 with bound 0 on seven samples, R 4.5.3, 2026-11-18 (`tests/oracles/frequency_lmom_r.csv`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="pearson3_quantiles"></a>
### Quantiles of the Pearson type III distribution for return periods

`statystyk.frequency.pearson3_quantiles` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
Q_T = \mu + K_{\gamma}\!\left(1 - \frac{1}{T}\right)\sigma
$$

Plain text: `Q_T = loc + K(skew, T) scale, K the frequency factor: the standardised Pearson III quantile of the non-exceedance 1 - 1/T (a gamma of shape 4 / skew**2 shifted and scaled to the mean 0 and standard deviation 1)`

**Sources**

- Interagency Advisory Committee on Water Data (1982). Guidelines for Determining Flood Flow Frequency, Bulletin 17B of the Hydrology Subcommittee, U.S. Geological Survey, Reston, Virginia, eq. 1, p. 9 (log Q = X + K S) and appendix 3, pp. 3-1 to 3-10 (the frequency factors K of Harter 1969 for skews of -9 to 9) (open) <https://pubs.usgs.gov/unnumbered/70275162/report.pdf>
- KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), eqs. 3.1 and 3.3, p. 28 (Q_p = epsilon + the gamma quantile of 1 - p with lambda and 1/alpha); example 3.2, table 3.9, p. 44 (open) <https://kzgw.gov.pl/files/zam-pub/20170402-przeglad-i-aktualizacja-map/zal-2-do-OPZ-ujednolicony-1.pdf>
- Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17, 261-272, scipy.stats.genextreme, lognorm, pearson3 and weibull_min: isf, the inverse of the survival function (open) <https://docs.scipy.org/doc/scipy/reference/stats.html>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `skew` | $\gamma$ | - | real | (-inf, inf), test bound low -9.0 and high 9.0 (Bulletin 17B appendix 3 tabulates the frequency factor for skews of -9 to 9) | unstated | [1.3, 2.7]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `loc` | $\mu$ | m3/s | real | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [3.0, 35.4]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `scale` | $\sigma$ | m3/s | real | (0.0, inf), test bound high 1000000.0 (the formulas are homogeneous in the unit of loc and scale (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river) | unstated | [2.0, 29.6]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `return_periods_years` | $T$ | years | real_array | (1.0, inf), test bound high 1000000.0 (a million years lies far beyond every design flood (the Polish rules ask for 5,000 years at most) and tests the far tail of each distribution) | unstated | [2.0, 5000.0]: Rozporządzenie Ministra Środowiska z dnia 20 kwietnia 2007 r. w sprawie warunków technicznych, jakim powinny odpowiadać budowle hydrotechniczne i ich usytuowanie (Dz.U. 2007 nr 86 poz. 579); Dz.U. 2026 poz. 692 repeats its values, załącznik nr 4: the control flood of a structure of class I at p = 0.02 %, 5,000 years; Statystyk's default return periods start at 2 years |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `quantiles` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- scipy's pearson3(skew, loc, scale) is parameterised by the mean, standard deviation and skewness, as Bulletin 17B and lmom's PE3 (mu, sigma, gamma); KZGW 2017's (epsilon, alpha, lambda) give skew = 2 / sqrt(lambda), loc = epsilon + lambda / alpha and scale = sqrt(lambda) / alpha
- a positive skewness has the lower bound loc - 2 scale / skew, a negative one the upper bound loc - 2 scale / skew
- the quantile of the return period T at the annual exceedance probability 1/T, the non-exceedance 1 - 1/T (Polish Q_p% with p = 100/T %, KZGW 2017 eq. 3.7; WMO-No. 168 sect. 5.6.1), computed as the inverse survival function at 1/T, which keeps its digits for long return periods
- loc and scale in the unit of the sample; the formula is homogeneous

**Assumptions**

None stated.

**Validation:** none: the quantile function of the distribution

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: range case return_periods_years-physical_low_inside: T just above 1 puts the non-exceedance probability at 2.2e-16, the far lower tail, finite
- `exp_overflow`: range cases skew-physical_low_test_bound and skew-physical_high_test_bound: a gamma shape of 4/81 in both tails stays finite

**Properties (CMP-6.5)**

- units: homogeneous
- monotonic: `return_periods_years` increasing, `loc` increasing
- scaling `unit_of_the_sample`: inputs times 2^e (`loc` e = 1.0, `scale` e = 1.0) give outputs times 2^e (`quantiles` e = 1.0)
- limit `normal`: the skewness 0 gives the normal distribution
- symmetry `location`: a location larger by 1 gives quantiles larger by 1

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/flood-frequency-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- frozen: lmom 3.3 quape3 at the parameters of pelpe3 on seven samples, R 4.5.3, 2026-11-18 (`tests/oracles/frequency_lmom_r.csv`)
- algorithm: the normal quantile of Python's statistics.NormalDist at the skewness 0 (`tests/unit/test_formulas_flood_frequency.py (limit normal)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="weibull_quantiles"></a>
### Quantiles of the three-parameter Weibull distribution for return periods

`statystyk.frequency.weibull_quantiles` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
Q_T = \epsilon + \frac{1}{\alpha_W}\left(\ln T\right)^{1/\beta_W}
$$

Plain text: `Q_T = loc + scale (ln T)**(1/k): F(x) = 1 - exp(-((x - loc) / scale)**k) = 1 - 1/T`

**Sources**

- KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), eqs. 3.52 and 3.55, pp. 53-54 (P(Q >= x) = exp(-[alpha_W (x - epsilon)]^beta_W)); example 3.4, table 3.15, p. 60 (open) <https://kzgw.gov.pl/files/zam-pub/20170402-przeglad-i-aktualizacja-map/zal-2-do-OPZ-ujednolicony-1.pdf>
- WMO (2008). Manual on Low-flow Estimation and Prediction, Operational Hydrology Report No. 50, WMO-No. 1029, sect. 7.5, eq. 7.6, p. 62 (F(x) = 1 - exp[-((x - xi) / alpha)^kappa]) and eq. 7.13, p. 64 (open) <https://library.wmo.int/idurl/4/32176>
- Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17, 261-272, scipy.stats.genextreme, lognorm, pearson3 and weibull_min: isf, the inverse of the survival function (open) <https://docs.scipy.org/doc/scipy/reference/stats.html>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `shape` | $\beta_W$ | - | real | (0.0, inf), test bound high 50.0 (shapes above 50 put the quantile of every T up to a million years within 6 % of loc + scale ((ln 10**6)**(1/50) = 1.054)) | unstated | [0.7, 1.4]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `loc` | $\epsilon$ | m3/s | real | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [-1.0, 4.9]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `scale` | $1/\alpha_W$ | m3/s | real | (0.0, inf), test bound high 1000000.0 (the formulas are homogeneous in the unit of loc and scale (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river) | unstated | [1.5, 37.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `return_periods_years` | $T$ | years | real_array | (1.0, inf), test bound high 1000000.0 (a million years lies far beyond every design flood (the Polish rules ask for 5,000 years at most) and tests the far tail of each distribution) | unstated | [2.0, 5000.0]: Rozporządzenie Ministra Środowiska z dnia 20 kwietnia 2007 r. w sprawie warunków technicznych, jakim powinny odpowiadać budowle hydrotechniczne i ich usytuowanie (Dz.U. 2007 nr 86 poz. 579); Dz.U. 2026 poz. 692 repeats its values, załącznik nr 4: the control flood of a structure of class I at p = 0.02 %, 5,000 years; Statystyk's default return periods start at 2 years |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `finite_quantiles` | precondition | ln(scale) + ln(ln T) / k < 708.78 for every T: scale (ln T)**(1/k) below e**-1 of the largest float64 | Harris, C.R. et al. (2020). Array programming with NumPy. Nature 585, 357-362, numpy.finfo(numpy.float64).max, about 1.8e308, the largest IEEE 754 binary64 number |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `quantiles` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- scipy's weibull_min(k, loc, scale), the lower-bounded Weibull fitted to maxima as KZGW 2017 eq. 3.52 (epsilon = loc, alpha_W = 1/scale, beta_W = k) and lmom's (zeta, beta, delta)
- the quantile of the return period T at the annual exceedance probability 1/T, the non-exceedance 1 - 1/T (Polish Q_p% with p = 100/T %, KZGW 2017 eq. 3.7; WMO-No. 168 sect. 5.6.1), computed as the inverse survival function at 1/T, which keeps its digits for long return periods
- loc and scale in the unit of the sample; the formula is homogeneous

**Assumptions**

None stated.

**Validation:** none: the quantile function of the distribution

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: range case return_periods_years-physical_low_inside: T just above 1 puts the non-exceedance probability at 2.2e-16, the far lower tail, finite
- `exp_overflow`: constraint case finite_quantiles-violated: a shape of 0.001 would raise (ln T)**(1/k) beyond the float64 numbers at T = 5,000 years; it is refused before the computation

**Properties (CMP-6.5)**

- units: homogeneous
- monotonic: `return_periods_years` increasing, `loc` increasing, `scale` increasing
- scaling `unit_of_the_sample`: inputs times 2^e (`loc` e = 1.0, `scale` e = 1.0) give outputs times 2^e (`quantiles` e = 1.0)
- limit `closed_form`: loc + scale (ln T)^(1/k) in decimal arithmetic at 50 digits
- symmetry `location`: a location larger by 1 gives quantiles larger by 1

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/flood-frequency-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: loc + scale (ln T)^(1/k) in decimal arithmetic at 50 digits (`tests/unit/test_formulas_flood_frequency.py (limit closed_form)`)
- frozen: lmom 3.3 quawei at the parameters of pelwei on seven samples, R 4.5.3, 2026-11-18 (`tests/oracles/frequency_lmom_r.csv`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="fit_l_moments"></a>
### Parameters of a distribution of annual maxima by the method of L-moments

`statystyk.frequency.fit_l_moments` · family `statistic` · formula_version 1 · status **oracle only** · mutation score not measured

$$
\tau_3 = \frac{2(1 - 3^{-c})}{1 - 2^{-c}} - 3,\quad \alpha = \frac{\lambda_2 c}{(1 - 2^{-c})\Gamma(1 + c)},\quad \xi = \lambda_1 - \alpha\frac{1 - \Gamma(1 + c)}{c};\qquad s = 2\,\mathrm{erf}^{-1}\frac{\lambda_2}{\lambda_1};\qquad \sigma = \lambda_2\sqrt{\pi a}\,\frac{\Gamma(a)}{\Gamma(a + 1/2)},\ G = \frac{2\,\mathrm{sign}\,\tau_3}{\sqrt{a}}
$$

Plain text: `the distribution whose L-moments are the sample's l1, l2 and t3: log-normal (loc 0) s = 2 erfinv(l2 / l1), scale = l1 exp(-s**2 / 2); GEV: c solves t3 = 2 (1 - 3**-c) / (1 - 2**-c) - 3, scale = l2 c / ((1 - 2**-c) Gamma(1 + c)), loc = l1 - scale (1 - Gamma(1 + c)) / c; Pearson III: alpha = 4 / G**2 from |t3| (rational approximations), G = 2 sign(t3) / sqrt(alpha), scale = l2 sqrt(pi alpha) Gamma(alpha) / Gamma(alpha + 1/2), loc = l1; Weibull: the GEV (c, xi, a) of (-l1, l2, -t3), shape = 1/c, loc = -xi - a/c, scale = a/c`

**Sources**

- Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), lmoments.f, routines PELGEV (the GEV of the L-moments), PELPE3 (Pearson III: alpha from |t3| by rational approximations, relative accuracy better than 3e-5) and PELLN3 (the log-normal of a given bound); R pelwei, the GEV of the negated L-moments (open) <https://cran.r-project.org/package=lmom>
- Hosking, J.R.M. and Wallis, J.R. (1997). Regional Frequency Analysis: An Approach Based on L-Moments. Cambridge University Press, appendix A.6 (GEV), A.8 (log-normal), A.9 (Pearson type III, the rational approximations of alpha from |t3|) (author-provided)
- Hosking, J.R.M. (1990). L-moments: analysis and estimation of distributions using linear combinations of order statistics. Journal of the Royal Statistical Society, Series B 52(1), 105-124, sect. 2: probability-weighted moments and the sample L-moments of their unbiased estimators (author-provided)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `annual_maxima` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4, tables 3.5, 3.10 and 3.13 (pp. 39-55): annual maxima of 0.81 m3/s (Rypienica at Rypin) to 111 m3/s (Czarna at Polana) |
| `distribution` | $F$ | - | choice of log_normal, gev, pearson3, weibull | – | – | – |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n >= 3 | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), samlmu: t3 needs 3 values |
| `values_not_all_equal` | precondition | min(x) < max(x) | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), pelgev, pelpe3: l2 must be positive |
| `positive_values` | precondition | min(x) > 0 for the log-normal (location 0) | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), pelln3 with bound 0: the distribution of ln(x - 0), defined for x > 0 |
| `l_moments_within_distribution` | precondition | l2 < l1 (log-normal); -1 < t3 < 1 (GEV, Pearson III); -0.1699 < t3 < 1 (Weibull) | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), lmoments.f, routines PELGEV (the GEV of the L-moments), PELPE3 (Pearson III: alpha from \|t3\| by rational approximations, relative accuracy better than 3e-5) and PELLN3 (the log-normal of a given bound); R pelwei, the GEV of the negated L-moments |

**Constants**

| Constant | Symbol | Value | Unit | Source |
|---|---|---|---|---|
| `a1` | $A_1$ | 0.2906 | - | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), lmoments.f, routines PELGEV (the GEV of the L-moments), PELPE3 (Pearson III: alpha from \|t3\| by rational approximations, relative accuracy better than 3e-5) and PELLN3 (the log-normal of a given bound); R pelwei, the GEV of the negated L-moments |
| `a2` | $A_2$ | 0.1882 | - | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), lmoments.f, routines PELGEV (the GEV of the L-moments), PELPE3 (Pearson III: alpha from \|t3\| by rational approximations, relative accuracy better than 3e-5) and PELLN3 (the log-normal of a given bound); R pelwei, the GEV of the negated L-moments |
| `a3` | $A_3$ | 0.0442 | - | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), lmoments.f, routines PELGEV (the GEV of the L-moments), PELPE3 (Pearson III: alpha from \|t3\| by rational approximations, relative accuracy better than 3e-5) and PELLN3 (the log-normal of a given bound); R pelwei, the GEV of the negated L-moments |
| `b1` | $B_1$ | 0.36067 | - | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), lmoments.f, routines PELGEV (the GEV of the L-moments), PELPE3 (Pearson III: alpha from \|t3\| by rational approximations, relative accuracy better than 3e-5) and PELLN3 (the log-normal of a given bound); R pelwei, the GEV of the negated L-moments |
| `b2` | $B_2$ | -0.59567 | - | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), lmoments.f, routines PELGEV (the GEV of the L-moments), PELPE3 (Pearson III: alpha from \|t3\| by rational approximations, relative accuracy better than 3e-5) and PELLN3 (the log-normal of a given bound); R pelwei, the GEV of the negated L-moments |
| `b3` | $B_3$ | 0.25361 | - | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), lmoments.f, routines PELGEV (the GEV of the L-moments), PELPE3 (Pearson III: alpha from \|t3\| by rational approximations, relative accuracy better than 3e-5) and PELLN3 (the log-normal of a given bound); R pelwei, the GEV of the negated L-moments |
| `b4` | $C_1$ | -2.78861 | - | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), lmoments.f, routines PELGEV (the GEV of the L-moments), PELPE3 (Pearson III: alpha from \|t3\| by rational approximations, relative accuracy better than 3e-5) and PELLN3 (the log-normal of a given bound); R pelwei, the GEV of the negated L-moments |
| `b5` | $C_2$ | 2.56096 | - | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), lmoments.f, routines PELGEV (the GEV of the L-moments), PELPE3 (Pearson III: alpha from \|t3\| by rational approximations, relative accuracy better than 3e-5) and PELLN3 (the log-normal of a given bound); R pelwei, the GEV of the negated L-moments |
| `b6` | $C_3$ | -0.77045 | - | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), lmoments.f, routines PELGEV (the GEV of the L-moments), PELPE3 (Pearson III: alpha from \|t3\| by rational approximations, relative accuracy better than 3e-5) and PELLN3 (the log-normal of a given bound); R pelwei, the GEV of the negated L-moments |
| `normal_below` | $\tau_{3,0}$ | 1e-06 | - | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), lmoments.f, routines PELGEV (the GEV of the L-moments), PELPE3 (Pearson III: alpha from \|t3\| by rational approximations, relative accuracy better than 3e-5) and PELLN3 (the log-normal of a given bound); R pelwei, the GEV of the negated L-moments |
| `gumbel_l_skewness` | $\tau_{3,G}$ | 0.1699250014423126 | - | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), pelwei: the GEV of the negated L-moments, which needs -t3 below the Gumbel's L-skewness 2 ln 3 / ln 2 - 3 = 0.1699 |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `shape` | - | real | (-inf, inf) | 4 ulp of the bound |
| `loc` | m3/s | real | (-inf, inf) | 4 ulp of the bound |
| `scale` | m3/s | real | (0.0, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the unbiased sample L-moments of sample_l_moments
- scipy's parameters: the GEV shape c is Hosking's k and -xi of Coles; Pearson III (loc, scale, shape) are its mean, standard deviation and skewness; the log-normal has location 0
- the GEV shape solved exactly by brentq in -1 < c <= 50 (lmom's pelgev uses Donaldson's approximation, within 2e-7 of it); a t3 beyond the L-skewness of an end of that bracket gives the end
- Weibull as the GEV of the negated L-moments, as lmom's pelwei

**Assumptions**

- the annual maxima are independent and identically distributed

**Validation:** none: the estimator gives the distribution of the sample's L-moments; Hosking and Wallis (1997) report its efficiency on simulated samples

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: constraint case l_moments_within_distribution-violated and test_l_skewness_near_one_clamps_the_gev_shape: |t3| = 1 is refused, a t3 within rounding of it gives the end of the bracket
- `unbounded_iteration`: test_l_skewness_near_one_clamps_the_gev_shape: brentq runs in a bracket, its ends clamped (at most 100 iterations)
- `gap_propagation`: type case annual_maxima-nan_element: a gap is refused
- `moment_cancellation`: test_a_large_mean_shifts_the_fits: a mean of 1e9 with the spread of the Polana maxima over 1000

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_sample`: inputs times 2^e (`annual_maxima` e = 1.0) give outputs times 2^e (`loc` e = 1.0, `scale` e = 1.0)
- limit `l_moments_of_the_fit`: the fitted distribution has the sample's l1, l2 and t3 (l1 and l2 for the log-normal), by quadrature of its quantile function

**Reference cases (CMP-6.1)**

None.

**Oracles (CMP-6.2 to CMP-6.4)**

- algorithm: the L-moments of the fitted distribution by quadrature of its quantile function (`tests/unit/test_formulas_flood_frequency.py (limit l_moments_of_the_fit)`)
- frozen: lmom 3.3 pelgev, pelpe3, pelwei, pelln3 (bound 0) and lmomco 2.5.8 pargev (useHosking=FALSE) on seven samples, R 4.5.3, 2026-11-18 (`tests/oracles/frequency_lmom_r.csv`)

**Tests by class (CMP §6):** oracles (CMP-6.2); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="fit_moments"></a>
### Parameters of a distribution of annual maxima by the method of moments

`statystyk.frequency.fit_moments` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
\sigma_l = \sqrt{\ln(1 + C_v^2)},\ e^{\mu} = \frac{\bar{x}}{\sqrt{1 + C_v^2}};\qquad (\gamma, \mu, \sigma) = (G, \bar{x}, s);\qquad \gamma_{GEV}(c) = G,\ \alpha = \frac{s}{\sigma_{GEV}(c)},\ \xi = \bar{x} - \alpha\,\mu_{GEV}(c)
$$

Plain text: `the distribution whose mean, standard deviation and skewness are the sample's mean, s and G: log-normal (loc 0) s_l = sqrt(ln(1 + Cv**2)), scale = mean / sqrt(1 + Cv**2), Cv = s / mean; Pearson III (G, mean, s); GEV: c solves G(c) = G, G(c) the skewness of the GEV, scale = s / sd(c), loc = mean - scale m(c), m(c) and sd(c) the mean and standard deviation of the GEV(c, 0, 1); Weibull: the GEV (c, xi, a) of (-mean, s, -G), shape = 1/c, loc = -xi - a/c, scale = a/c`

**Sources**

- Interagency Advisory Committee on Water Data (1982). Guidelines for Determining Flood Flow Frequency, Bulletin 17B of the Hydrology Subcommittee, U.S. Geological Survey, Reston, Virginia, pp. 9-10 and appendix 12, example 1: the log-Pearson type III distribution of the mean, standard deviation and skewness of the logarithms (eqs. 2, 3a, 4a) (open) <https://pubs.usgs.gov/unnumbered/70275162/report.pdf>
- WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.5 and table II.5.2, pp. II.5-5 to II.5-12: the method of moments and the moments of the GEV, log-normal, Pearson type III and Weibull distributions (open) <https://www.hydrology.nl/images/docs/hwrp/WMO_Guide_168_Vol_II_en.pdf>
- Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17, 261-272, scipy.stats.genextreme, lognorm, pearson3 and weibull_min: isf, the inverse of the survival function (open) <https://docs.scipy.org/doc/scipy/reference/stats.html>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `annual_maxima` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4, tables 3.5, 3.10 and 3.13 (pp. 39-55): annual maxima of 0.81 m3/s (Rypienica at Rypin) to 111 m3/s (Czarna at Polana) |
| `distribution` | $F$ | - | choice of log_normal, gev, pearson3, weibull | – | – | – |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n >= 3 | Interagency Advisory Committee on Water Data (1982). Guidelines for Determining Flood Flow Frequency, Bulletin 17B of the Hydrology Subcommittee, U.S. Geological Survey, Reston, Virginia, eq. 4a: the skewness divides by (N - 1)(N - 2) |
| `values_not_all_equal` | precondition | min(x) < max(x) | Interagency Advisory Committee on Water Data (1982). Guidelines for Determining Flood Flow Frequency, Bulletin 17B of the Hydrology Subcommittee, U.S. Geological Survey, Reston, Virginia, eq. 4a: the skewness divides by S cubed, 0 for equal values |
| `positive_values` | precondition | min(x) > 0 for the log-normal (location 0) | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), pelln3 with bound 0: the distribution of ln(x - 0), defined for x > 0 |
| `skewness_within_distribution` | precondition | G > -1.1395 for the Weibull distribution, the skewness of the reversed Gumbel distribution | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, table II.5.2, p. II.5-5: the Gumbel (EV1) distribution, of skewness 1.1396, 12 sqrt(6) zeta(3) / pi**3 |

**Constants**

| Constant | Symbol | Value | Unit | Source |
|---|---|---|---|---|
| `gumbel_skewness` | $\gamma_G$ | 1.1395470994046488 | - | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, table II.5.2, p. II.5-5: the Gumbel (EV1) distribution, of skewness 1.1396, 12 sqrt(6) zeta(3) / pi**3 |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `shape` | - | real | (-inf, inf) | 4 ulp of the bound |
| `loc` | m3/s | real | (-inf, inf) | 4 ulp of the bound |
| `scale` | m3/s | real | (0.0, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the sample moments of sample_moments: s with the divisor n - 1, G the adjusted Fisher-Pearson coefficient
- the log-normal of location 0 from the mean and Cv of the values, not of their logarithms
- scipy's parameters: the GEV shape c is Hosking's k and -xi of Coles; Pearson III (loc, scale, shape) are its mean, standard deviation and skewness
- the GEV shape solved by brentq in -1/3 < c <= 50 (the skewness exists above -1/3); Weibull as the GEV of the negated moments, its c in 0 < c <= 50

**Assumptions**

- the annual maxima are independent and identically distributed

**Validation:** none: the estimator gives the distribution of the sample's moments

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: constraint case skewness_within_distribution-violated: the Weibull shape 1/c grows without limit as G falls to -1.1395
- `unbounded_iteration`: test_a_skewness_beyond_the_bracket_clamps: brentq runs in a bracket, its ends clamped (at most 100 iterations)
- `gap_propagation`: type case annual_maxima-nan_element: a gap is refused
- `moment_cancellation`: test_a_large_mean_shifts_the_fits: a mean of 1e9 with the spread of the Polana maxima over 1000

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_sample`: inputs times 2^e (`annual_maxima` e = 1.0) give outputs times 2^e (`loc` e = 1.0, `scale` e = 1.0)
- limit `moments_of_the_fit`: the fitted distribution has the sample's mean, standard deviation and skewness (the mean and s for the log-normal), by scipy's stats

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/flood-frequency-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- algorithm: the mean, variance and skewness of the fitted distribution by scipy.stats (`tests/unit/test_formulas_flood_frequency.py (limit moments_of_the_fit)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="fit_maximum_likelihood"></a>
### Parameters of a distribution of annual maxima by maximum likelihood

`statystyk.frequency.fit_maximum_likelihood` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
(\hat{k}, \hat{\xi}, \hat{\alpha}) = \arg\max \sum_i \ln f(x_i; k, \xi, \alpha);\qquad \hat{\mu} = \frac{1}{n}\sum_i \ln x_i,\ \hat{s}^2 = \frac{1}{n}\sum_i (\ln x_i - \hat{\mu})^2
$$

Plain text: `the parameters that maximise the log-likelihood sum_i ln f(x_i; shape, loc, scale) of the distribution's density f; for the log-normal of location 0 in closed form: ln scale = mean(ln x), s = sqrt(mean((ln x - ln scale)**2))`

**Sources**

- Coles, S. (2001). An Introduction to Statistical Modeling of Extreme Values. Springer, sect. 3.3.2 (the likelihood of the GEV) and 3.4.1 (Port Pirie) (author-provided)
- Smith, R.L. (1985). Maximum likelihood estimation in a class of nonregular cases. Biometrika 72(1), 67-90, the likelihood of a three-parameter distribution has no maximum where its density is infinite at the bound of its support (author-provided)
- WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.5, p. II.5-11: the method of maximum likelihood; sect. 5.3.2.3: the Weibull density goes to infinity at its bound for k < 1 (open) <https://www.hydrology.nl/images/docs/hwrp/WMO_Guide_168_Vol_II_en.pdf>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `annual_maxima` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4, tables 3.5, 3.10 and 3.13 (pp. 39-55): annual maxima of 0.81 m3/s (Rypienica at Rypin) to 111 m3/s (Czarna at Polana) |
| `distribution` | $F$ | - | choice of log_normal, gev, pearson3, weibull | – | – | – |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n > p, the number of parameters: n >= 3 for the log-normal, n >= 4 for the others | Smith, R.L. (1985). Maximum likelihood estimation in a class of nonregular cases. Biometrika 72(1), 67-90, the likelihood of a three-parameter distribution has no maximum where the bound of its support can lie on a value; a value more than the parameters is Statystyk's rule, for the log-normal too |
| `values_not_all_equal` | precondition | min(x) < max(x) | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.5: the likelihood of values all equal grows without limit as the scale falls to 0 |
| `positive_values` | precondition | min(x) > 0 for the log-normal (location 0) | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), pelln3 with bound 0: the distribution of ln(x - 0), defined for x > 0 |
| `likelihood_has_a_maximum` | precondition | the likelihood has a maximum inside the shapes searched: the search ends neither within 1e-3 of the shapes whose density is infinite at a bound of the support (GEV c >= 1, Pearson III \|G\| >= 2, Weibull shape <= 1), nor of GEV c = -1 (no mean) or Weibull shape 50, nor at a scale of a millionth of the standard deviation; a GEV has at most half the values tied at the smallest; and the search settles | Smith, R.L. (1985). Maximum likelihood estimation in a class of nonregular cases. Biometrika 72(1), 67-90, the bound placed at the closest value makes the likelihood grow without limit |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `shape` | - | real | (-inf, inf) | 4 ulp of the bound |
| `loc` | m3/s | real | (-inf, inf) | 4 ulp of the bound |
| `scale` | m3/s | real | (0.0, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- scipy's densities and parameters: the GEV shape c is -xi of Coles (evd, extRemes, ismev)
- the search runs on the standardised sample (x / 2**e - mean) / sd, from the L-moments' estimate; Nelder-Mead (xatol 1e-10, fatol 1e-12) is run again from its end until a run gains at most 1e-9 of log-likelihood, at most 21 runs
- the log-normal of location 0 in closed form (scipy's lognorm.fit with floc=0)

**Assumptions**

- the annual maxima are independent and identically distributed

**Validation:** none: the estimator gives the most likely distribution of the sample

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: constraint case likelihood_has_a_maximum-violated: the density infinite at a bound placed on a value
- `unbounded_iteration`: test_a_search_that_does_not_settle_is_refused: a search that does not settle in its bounded count of runs fails the precondition likelihood_has_a_maximum
- `gap_propagation`: type case annual_maxima-nan_element: a gap is refused
- `moment_cancellation`: test_a_large_mean_shifts_the_fits: a mean of 1e9 with the spread of the Polana maxima over 1000

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_sample`: inputs times 2^e (`annual_maxima` e = 1.0) give outputs times 2^e (`loc` e = 1.0, `scale` e = 1.0)
- limit `local_maximum`: no point a step of 1e-4 from the estimate is more likely

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/flood-frequency-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- frozen: evd 2.3.7.1 fgev, extRemes 2.2.1 fevd, ismev 1.43 gev.fit and lmomco 2.5.8 mle2par on seven samples, R 4.5.3, 2026-11-18: Statystyk's log-likelihood is not lower (`tests/oracles/frequency_ml_r.csv (tests/unit/test_maximum_likelihood.py)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="fit_least_squares"></a>
### Parameters of a distribution of annual maxima by least squares on the plotting positions

`statystyk.frequency.fit_least_squares` · family `statistic` · formula_version 1 · status **oracle only** · mutation score not measured

$$
(\hat{k}, \hat{\xi}, \hat{\alpha}) = \arg\min \sum_{j=1}^{n}\left(x_{(j)} - Q\left(\frac{j}{n + 1}; k, \xi, \alpha\right)\right)^2
$$

Plain text: `the parameters that minimise sum_j (x(j) - Q(j / (n + 1)))**2 over the ascending sample x(1) <= ... <= x(n), Q the quantile function of the distribution: the quantiles at the Weibull plotting positions`

**Sources**

- WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.6.1, p. II.5-14: the Weibull plotting position i / (n + 1) of the graphical fit of a distribution to the ordered sample (open) <https://www.hydrology.nl/images/docs/hwrp/WMO_Guide_168_Vol_II_en.pdf>
- KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), eq. 3.7: the empirical probability m / (N + 1) of the ordered annual maxima (open) <https://kzgw.gov.pl/files/zam-pub/20170402-przeglad-i-aktualizacja-map/zal-2-do-OPZ-ujednolicony-1.pdf>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `annual_maxima` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4, tables 3.5, 3.10 and 3.13 (pp. 39-55): annual maxima of 0.81 m3/s (Rypienica at Rypin) to 111 m3/s (Czarna at Polana) |
| `distribution` | $F$ | - | choice of log_normal, gev, pearson3, weibull | – | – | – |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n >= 3 | Interagency Advisory Committee on Water Data (1982). Guidelines for Determining Flood Flow Frequency, Bulletin 17B of the Hydrology Subcommittee, U.S. Geological Survey, Reston, Virginia, eq. 4a: the moments of the start divide by (N - 1)(N - 2) |
| `values_not_all_equal` | precondition | min(x) < max(x) | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.6.1: values all equal have no spread to fit |
| `positive_values` | precondition | min(x) > 0 for the log-normal (location 0) | Hosking, J.R.M. lmom: L-moments, R package version 3.3, CRAN (the Fortran routines of Hosking and Wallis 1997), pelln3 with bound 0: the distribution of ln(x - 0), defined for x > 0 |
| `skewness_within_distribution` | precondition | G > -1.1395 for the Weibull distribution: the search starts from the moments' estimate | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, table II.5.2, p. II.5-5: the Gumbel (EV1) distribution, of skewness 1.1396, 12 sqrt(6) zeta(3) / pi**3 |
| `squares_have_a_minimum` | precondition | the sum of squares has a minimum inside the shapes searched (log-normal s < 5, GEV -1 < c < 50, Pearson III \|G\| < 9, Weibull shape < 50) on which the search settles | Interagency Advisory Committee on Water Data (1982). Guidelines for Determining Flood Flow Frequency, Bulletin 17B of the Hydrology Subcommittee, U.S. Geological Survey, Reston, Virginia, appendix 3: the frequency factors of Pearson type III, tabulated for skews of -9 to 9 |

**Constants**

| Constant | Symbol | Value | Unit | Source |
|---|---|---|---|---|
| `gumbel_skewness` | $\gamma_G$ | 1.1395470994046488 | - | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, table II.5.2, p. II.5-5: the Gumbel (EV1) distribution, of skewness 1.1396, 12 sqrt(6) zeta(3) / pi**3 |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `shape` | - | real | (-inf, inf) | 4 ulp of the bound |
| `loc` | m3/s | real | (-inf, inf) | 4 ulp of the bound |
| `scale` | m3/s | real | (0.0, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the Weibull plotting positions j / (n + 1) of the ascending sample, unweighted residuals in the unit of the sample
- scipy's parameters, as fit_moments
- the search runs on the standardised sample (the log-normal, of location 0, only divided by its standard deviation) from the moments' estimate; Nelder-Mead (xatol 1e-10, fatol 1e-12) is run again from its end until a run gains at most 1e-9, at most 21 runs

**Assumptions**

- the annual maxima are independent and identically distributed

**Validation:** none: the estimator gives the distribution closest to the plotted sample

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: constraint case skewness_within_distribution-violated: the Weibull start of a skewness below the reversed Gumbel's
- `unbounded_iteration`: test_a_search_that_does_not_settle_is_refused: a search that does not settle in its bounded count of runs fails the precondition squares_have_a_minimum
- `gap_propagation`: type case annual_maxima-nan_element: a gap is refused
- `moment_cancellation`: test_a_large_mean_shifts_the_fits: a mean of 1e9 with the spread of the Polana maxima over 1000

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_sample`: inputs times 2^e (`annual_maxima` e = 1.0) give outputs times 2^e (`loc` e = 1.0, `scale` e = 1.0)
- limit `local_minimum`: no point a step of 1e-4 from the estimate has a smaller sum of squares

**Reference cases (CMP-6.1)**

None.

**Oracles (CMP-6.2 to CMP-6.4)**

- algorithm: the sum of squares at points a step of 1e-4 from the estimate, by math.fsum (`tests/unit/test_formulas_flood_frequency.py (limit local_minimum)`)
- algorithm: Powell's method from the estimate finds no smaller sum of squares (`tests/unit/test_formulas_flood_frequency.py (test_powell_finds_no_smaller_squares)`)

**Tests by class (CMP §6):** oracles (CMP-6.2); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="anderson_darling"></a>
### Anderson-Darling statistic A² of a sample against a fitted distribution

`statystyk.frequency.anderson_darling` · family `statistic` · formula_version 1 · status **oracle only** · mutation score not measured

$$
A^2 = -n - \sum_{i=1}^{n} \frac{2i - 1}{n}\left[\ln F(x_{(i)}) + \ln\left(1 - F(x_{(n+1-i)})\right)\right]
$$

Plain text: `A² = -n - sum_i (2 i - 1) / n [ln F(x_(i)) + ln(1 - F(x_(n+1-i)))] over the ascending sample x_(1) <= ... <= x_(n), F the distribution function at the parameters, clipped to [cdf_clip, 1 - cdf_clip]`

**Sources**

- NIST/SEMATECH e-Handbook of Statistical Methods (2012), sect. 1.3.5.14, Anderson-Darling test: A² = -N - S, S = sum (2i - 1) / N [ln F(Y_i) + ln(1 - F(Y_(N+1-i)))] of the ordered data (open) <https://www.itl.nist.gov/div898/handbook/eda/section3/eda35e.htm>
- Anderson, T.W. and Darling, D.A. (1954). A test of goodness of fit. Journal of the American Statistical Association 49(268), 765-769, the statistic W_n² and its computing form (author-provided)
- Stephens, M.A. (1974). EDF statistics for goodness of fit and some comparisons. Journal of the American Statistical Association 69(347), 730-737, the computing form of A²; case 0, a distribution given in advance (author-provided)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `annual_maxima` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4, tables 3.5, 3.10 and 3.13 (pp. 39-55): annual maxima of 0.81 m3/s (Rypienica at Rypin) to 111 m3/s (Czarna at Polana) |
| `distribution` | $F$ | - | choice of log_normal, gev, pearson3, weibull | – | – | – |
| `shape` | $k$ | - | real | (-inf, inf), test bound low -9.0 and high 50.0 (the shapes of Statystyk's estimators: a Pearson III skewness above -9 by least squares, a GEV c and a Weibull shape of at most 50) | unstated | [-0.6, 2.7]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `loc` | $\xi$ | m3/s | real | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [-1.0, 35.4]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `scale` | $\alpha$ | m3/s | real | (0.0, inf), test bound high 1000000.0 (the formulas are homogeneous in the unit of loc and scale (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river) | unstated | [1.0, 37.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `shape_of_the_distribution` | physical | shape > 0 for the log-normal (s) and Weibull (k) | Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17, 261-272, scipy.stats.lognorm, shape s > 0, and scipy.stats.weibull_min, shape c > 0 |

**Constants**

| Constant | Symbol | Value | Unit | Source |
|---|---|---|---|---|
| `cdf_clip` | $\epsilon$ | 1e-10 | - | Hydrolog (2026). Anderson-Darling critical values by a parametric bootstrap, decision 1: A² keeps its form, F clipped to [1e-10, 1 - 1e-10] |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `a_squared` | - | real | [0.0, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the statistic of a distribution given in advance (case 0 of Stephens 1974), here at the parameters estimated from the same sample: its critical values are not case 0's
- the critical values FrequencyAnalysis gives a fit by L-moments are those of a parametric bootstrap of that fit: 999 samples of n values drawn from it with the seed 20261118, each refitted by L-moments; a fit by another method has none
- F clipped to [cdf_clip, 1 - cdf_clip], so a value outside the support of the distribution adds a large finite term instead of an infinite one
- F of scipy.stats at the parameters of its lognorm, genextreme, pearson3 or weibull_min
- the sample in any unit, with loc and scale in it: A² has none

**Assumptions**

None stated.

**Validation:** none: a distance between the sample and the fitted distribution

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: limit integral_form: ln F at a value outside the support, where F = 0, is ln cdf_clip
- `gap_propagation`: type case annual_maxima-nan_element: a gap is refused

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_sample`: inputs times 2^e (`annual_maxima` e = 1.0, `loc` e = 1.0, `scale` e = 1.0) give outputs times 2^e (none)
- limit `integral_form`: n times the integral of (F_n(u) - u)² / (u (1 - u)) over [0, 1], in closed pieces at 50 digits, for the L-moment fits of two samples and a Weibull distribution that leaves a value outside its support
- symmetry `order`: the sample in the reverse order has the same A²

**Reference cases (CMP-6.1)**

None.

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the integral form of the definition, n times the integral of (F_n(u) - u)² / (u (1 - u)) du, in closed pieces at 50 digits (decimal) (`tests/unit/test_formulas_flood_frequency.py (limit integral_form)`)
- established: scipy.stats.anderson for the normal distribution (Pearson III of skewness 0) and the Gumbel distribution (the GEV of c = 0) (`tests/unit/test_formulas_flood_frequency.py (test_the_a_squared_is_scipys)`)

**Tests by class (CMP §6):** oracles (CMP-6.2); established implementations (CMP-6.3); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="akaike_information_criterion"></a>
### Akaike information criterion of a distribution fitted to a sample

`statystyk.frequency.akaike_information_criterion` · family `statistic` · formula_version 2 · status **referenced** · mutation score not measured

$$
\mathrm{AIC} = 2k - 2\sum_{i=1}^{n} \ln f(x_i; k, \xi, \alpha)
$$

Plain text: `AIC = 2 k - 2 sum_i ln f(x_i; shape, loc, scale), f the density at the parameters; k = 2 for the log-normal of location 0, 3 for the others`

**Sources**

- WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.6.3, eq. 5.31, pp. II.5-14 and II.5-15: AIC(f) = -2 log L(theta, x) + 2k, with L the likelihood function and k the number of parameters; alone not appropriate for model selection (open) <https://www.hydrology.nl/images/docs/hwrp/WMO_Guide_168_Vol_II_en.pdf>
- Akaike, H. (1974). A new look at the statistical model identification. IEEE Transactions on Automatic Control 19(6), 716-723, the criterion -2 ln (maximum likelihood) + 2 k (author-provided)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `annual_maxima` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4, tables 3.5, 3.10 and 3.13 (pp. 39-55): annual maxima of 0.81 m3/s (Rypienica at Rypin) to 111 m3/s (Czarna at Polana) |
| `distribution` | $F$ | - | choice of log_normal, gev, pearson3, weibull | – | – | – |
| `shape` | $k$ | - | real | (-inf, inf), test bound low -9.0 and high 50.0 (the shapes of Statystyk's estimators: a Pearson III skewness above -9 by least squares, a GEV c and a Weibull shape of at most 50) | unstated | [-0.6, 2.7]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `loc` | $\xi$ | m3/s | real | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [-1.0, 35.4]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `scale` | $\alpha$ | m3/s | real | (0.0, inf), test bound high 1000000.0 (the formulas are homogeneous in the unit of loc and scale (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river) | unstated | [1.0, 37.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `shape_of_the_distribution` | physical | shape > 0 for the log-normal (s) and Weibull (k) | Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17, 261-272, scipy.stats.lognorm, shape s > 0, and scipy.stats.weibull_min, shape c > 0 |
| `values_within_support` | precondition | ln f(x_i) is finite for every value, and so is their sum: each value inside the support of the distribution, where its density is positive and finite | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.6.3, eq. 5.31: the logarithm of the likelihood, -inf where a value has no density |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `aic` | - | real | (-inf, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the likelihood at the parameters of the method that fitted them, the maximum only for maximum likelihood: a ranking by AIC compares the likelihood of each fit's parameters
- k counts the parameters fitted: 2 for the log-normal of location 0, the one Statystyk fits, 3 for one of another location and for the others
- a fit that leaves a value outside its support has no finite AIC: FrequencyAnalysis gives it an infinite AIC without the formula, with the notice outside_support, and ranks it last
- ln f of scipy.stats at the parameters of its lognorm, genextreme, pearson3 or weibull_min, summed exactly rounded (math.fsum)
- the natural logarithm; the AIC depends on the unit of the sample

**Assumptions**

None stated.

**Validation:** none: a criterion for comparing fits; WMO-No. 168 finds it alone not appropriate for choosing one

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: constraint case values_within_support-violated: ln f of a value outside the support is refused before the sum
- `gap_propagation`: type case annual_maxima-nan_element: a gap is refused
- `many_small_terms`: symmetry order: the log-likelihood is summed exactly rounded, in any order

**Properties (CMP-6.5)**

- units: unit_specific
- limit `closed_form`: the AIC of the moment fits of two samples, every value inside their supports, with the densities of the four distributions written out
- limit `unit_of_the_sample`: doubling the sample, loc and scale adds 2 n ln 2: the AIC depends on the unit of the sample
- symmetry `order`: the sample in the reverse order has the same AIC

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/flood-frequency-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- algorithm: the log-likelihood with the densities of the GEV, the log-normal, Pearson III and Weibull written out (math) (`tests/unit/test_formulas_flood_frequency.py (limit closed_form)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="quantile_interval_bootstrap"></a>
### Interval of the quantiles of an L-moments fit by a parametric bootstrap (percentile interval)

`statystyk.intervals.quantile_interval_bootstrap` · family `statistic` · formula_version 1 · status **oracle only** · mutation score not measured

$$
\hat{Q}^{*}_{b}(T) = F^{-1}\left(1 - \tfrac{1}{T};\ \hat\theta^{*}_{b}\right),\ b = 1 \dots K;\qquad [L, U] = \left[\hat{Q}^{*}_{((K + 1)(1 - c)/2)},\ \hat{Q}^{*}_{((K + 1)(1 + c)/2)}\right]
$$

Plain text: `B samples of n values drawn from the fitted distribution F(shape, loc, scale) with numpy's default_rng(seed), each sorted and refitted by L-moments (fit_l_moments), a sample whose L-moments the distribution cannot take left out; the K kept refits give per return period T the quantiles Q*_b(T) = F^-1(1 - 1/T; refit b); lower = q6((1 - c) / 2), upper = q6((1 + c) / 2), q6(P) the empirical quantile of type 6: h = (K + 1) P, Q*(j) + (h - j) (Q*(j + 1) - Q*(j)) with j = floor(h) of the ascending Q*, Q*(1) for h < 1 and Q*(K) for h >= K; K < K_min is refused`

**Sources**

- Efron, B. and Tibshirani, R.J. (1993). An Introduction to the Bootstrap. Chapman and Hall, ch. 6 (the parametric bootstrap), ch. 13 (the percentile interval, the empirical (B + 1) alpha-th value of the B replications) (author-provided)
- Hosking, J.R.M. and Wallis, J.R. (1997). Regional Frequency Analysis: An Approach Based on L-Moments. Cambridge University Press, appendix A.6 (GEV), A.8 (log-normal), A.9 (Pearson type III, the rational approximations of alpha from |t3|) (author-provided)
- Kyselý, J. (2008). A cautionary note on the use of nonparametric bootstrap for estimating uncertainties in extreme-value models. Journal of Applied Meteorology and Climatology 47, 3236-3251, the parametric bootstrap before the nonparametric one for short samples of extremes (author-provided) <https://doi.org/10.1175/2008JAMC1763.1>
- R Core Team. R: A Language and Environment for Statistical Computing, stats::quantile, Sample Quantiles (Hyndman and Fan 1996, types 1 to 9), type 6: m = p, p_k = k / (n + 1), the plotting position of Weibull (open) <https://stat.ethz.ch/R-manual/R-devel/library/stats/html/quantile.html>
- Hydrolog (2026). Anderson-Darling critical values by a parametric bootstrap, decision 1: 999 samples of n values drawn from the fitted distribution, each refitted by the same method, seed 20261118; a sample the method cannot fit is left out (open) <https://github.com/Daldek/Hydrolog/blob/main/docs/decisions/0048-anderson-darling-critical-values-by-a-parametric-bootstrap.md>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `distribution` | $F$ | - | choice of log_normal, gev, pearson3, weibull | – | – | – |
| `shape` | $k$ | - | real | (-inf, inf), test bound low -9.0 and high 50.0 (the shapes of Statystyk's estimators: a Pearson III skewness above -9 by least squares, a GEV c and a Weibull shape of at most 50) | unstated | [-0.6, 2.7]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `loc` | $\xi$ | m3/s | real | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [-1.0, 35.4]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `scale` | $\alpha$ | m3/s | real | (0.0, inf), test bound high 1000000.0 (the formulas are homogeneous in the unit of loc and scale (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river) | unstated | [1.0, 37.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `size` | $n$ | - | integer | [1.0, inf), test bound high 200.0 (two hundred values exceed the longest records of annual extremes the ecosystem reads (IMGW-PIB's daily series begin in 1951); the cost of the bootstrap grows with n) | unstated | [30.0, 60.0]: Nogat (2026). Computations: formulas, their limits and their verification, standard 1.3, the sample sizes of the ecosystem's use, 30 and 60 values for annual series |
| `return_periods_years` | $T$ | years | real_array | (1.0, inf), test bound high 1000000.0 (a million years lies far beyond every design flood (the Polish rules ask for 5,000 years at most) and tests the far tail of each distribution) | unstated | [2.0, 5000.0]: Rozporządzenie Ministra Środowiska z dnia 20 kwietnia 2007 r. w sprawie warunków technicznych, jakim powinny odpowiadać budowle hydrotechniczne i ich usytuowanie (Dz.U. 2007 nr 86 poz. 579); Dz.U. 2026 poz. 692 repeats its values, załącznik nr 4: the control flood of a structure of class I at p = 0.02 %, 5,000 years; Statystyk's default return periods start at 2 years |
| `confidence_levels` | $c$ | - | real_array | (0.0, 1.0) | unstated | [0.68, 0.95]: Nogat (2026). Decisions of the ecosystem: Intervals beside point estimates, computed by Hydrolog, shown by Obserwator, two-sided and central at each confidence_level asked; Obserwator stores 0.95 and 0.68 |
| `variable` | $v$ | - | choice of discharge, stage | – | – | – |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `shape_of_the_distribution` | physical | shape > 0 for the log-normal (s) and Weibull (k) | Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17, 261-272, scipy.stats.lognorm, shape s > 0, and scipy.stats.weibull_min, shape c > 0 |
| `enough_values` | precondition | n >= 3: the L-skewness of a sample needs 3 values | Hosking, J.R.M. and Wallis, J.R. (1997). Regional Frequency Analysis: An Approach Based on L-Moments. Cambridge University Press, appendix A.6 (GEV), A.8 (log-normal), A.9 (Pearson type III, the rational approximations of alpha from \|t3\|) |
| `distinct_levels` | precondition | the confidence levels are distinct | Nogat (2026). Decisions of the ecosystem: Intervals beside point estimates, computed by Hydrolog, shown by Obserwator, two-sided and central at each confidence_level asked; Obserwator stores 0.95 and 0.68 |
| `enough_refits` | precondition | at least K_min = 990 of the B = 999 samples are refitted by L-moments | Hydrolog (2026). Intervals of the quantiles and of the median annual flow-duration curve, decisions 1 and 2: the refits of the critical values of A² give the percentile interval, fewer than 990 kept give none; the delta method of KZGW for maximum likelihood |

**Constants**

| Constant | Symbol | Value | Unit | Source |
|---|---|---|---|---|
| `samples` | $B$ | 999.0 | - | Hydrolog (2026). Anderson-Darling critical values by a parametric bootstrap, decision 1: 999 samples of n values drawn from the fitted distribution, each refitted by the same method, seed 20261118; a sample the method cannot fit is left out |
| `seed` | $s$ | 20261118.0 | - | Hydrolog (2026). Anderson-Darling critical values by a parametric bootstrap, decision 1: 999 samples of n values drawn from the fitted distribution, each refitted by the same method, seed 20261118; a sample the method cannot fit is left out |
| `least_kept` | $K_{min}$ | 990.0 | - | Hydrolog (2026). Intervals of the quantiles and of the median annual flow-duration curve, decisions 1 and 2: the refits of the critical values of A² give the percentile interval, fewer than 990 kept give none; the delta method of KZGW for maximum likelihood |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `lower` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |
| `upper` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |
| `samples` | - | integer | [990.0, 999.0] | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- two-sided and central at each confidence level c, each tail (1 - c) / 2; the upper bound at c = 0.68 is KZGW's one-sided upper bound at beta = 84 % (c = 2 beta - 1); every level of one call from one computation
- a parametric bootstrap, the percentile interval of Efron and Tibshirani (1993, ch. 13): B = 999 samples of n values from the fitted distribution, numpy's default_rng with the seed 20261118, the same samples and refits as the critical values of A² of the fit
- the empirical quantile of type 6 of Hyndman and Fan (1996), positions i / (K + 1): numpy's method 'weibull', R's quantile type 6 (lmomco's empirical limits); with K = 999 the bounds at c = 0.95 are the 25th refit from each end and at 0.68 the 160th, Efron and Tibshirani's ((B + 1) alpha)th value; a level beyond the reach of K refits, (K + 1)(1 - c) / 2 < 1, takes the smallest and the largest
- a sample whose L-moments the distribution cannot take is left out, not drawn again (lmomco's qua2ci.simple draws again), and counted: samples is the K kept; fewer than 990 is refused (enough_refits)
- the refits of fit_l_moments, the quantiles by scipy's isf at the exceedance 1/T as the quantile specs; scipy's parameters (the GEV c is -xi of Coles)
- variable discharge (a discharge or another quantity never below 0, such as a precipitation depth): a bound below 0 is a gap, with the notice interval_not_computed (below_physical_range) naming its return periods and levels; stage: no such rule

**Assumptions**

- the fitted distribution stands for the parent: the interval is the spread of the L-moments estimator over samples of n values from it
- the annual extremes are independent and identically distributed

**Validation:** none: an interval of an estimator; its coverage, simulated from the distributions it fits at 30 and 60 values, is reported under the formula

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: range case return_periods_years-physical_low_inside: T just above 1 puts the quantiles of the refits in the far lower tail, finite
- `exp_overflow`: range case shape-physical_high_test_bound is refused by enough_refits or gives finite quantiles: the refits keep the shapes of fit_l_moments

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_sample`: inputs times 2^e (`loc` e = 1.0, `scale` e = 1.0) give outputs times 2^e (`lower` e = 1.0, `upper` e = 1.0)
- limit `nested_levels`: lower <= upper, and the interval of a smaller level lies inside that of a larger one
- limit `order_of_the_levels`: the rows follow the levels in the order given, from the same refits

**Reference cases (CMP-6.1)**

None.

**Oracles (CMP-6.2 to CMP-6.4)**

- frozen: R lmomco 2.5.8 qua2ci.simple (called by genci.simple per probability): the empirical limits of 20000 samples of 34 values drawn from the L-moments fits of the Polana maxima and refitted by L-moments, T = 2 to 1000 years, c = 0.95 and 0.68; R 4.5.3, 2026-11-25 (`tests/oracles/interval_lmomco_r.csv (tests/unit/test_interval_oracles.py)`)

**Coverage of its intervals (CMP-6.11)**

- gev (shape -0.1, loc 50.0, scale 20.0 m3/s), n = 30, c = 0.95: coverage 0.876 to 0.940 over 8 values, asserted against at least 0.820 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- gev (shape -0.1, loc 50.0, scale 20.0 m3/s), n = 30, c = 0.68: coverage 0.630 to 0.696 over 8 values, asserted against at least 0.570 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- gev (shape -0.1, loc 50.0, scale 20.0 m3/s), n = 60, c = 0.95: coverage 0.889 to 0.948 over 8 values, asserted against at least 0.830 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- gev (shape -0.1, loc 50.0, scale 20.0 m3/s), n = 60, c = 0.68: coverage 0.665 to 0.708 over 8 values, asserted against at least 0.610 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- log_normal (shape 0.6, loc 0.0, scale 50.0 m3/s), n = 30, c = 0.95: coverage 0.928 to 0.944 over 8 values, asserted against at least 0.870 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- log_normal (shape 0.6, loc 0.0, scale 50.0 m3/s), n = 30, c = 0.68: coverage 0.651 to 0.697 over 8 values, asserted against at least 0.600 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- log_normal (shape 0.6, loc 0.0, scale 50.0 m3/s), n = 60, c = 0.95: coverage 0.933 to 0.950 over 8 values, asserted against at least 0.880 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- log_normal (shape 0.6, loc 0.0, scale 50.0 m3/s), n = 60, c = 0.68: coverage 0.637 to 0.691 over 8 values, asserted against at least 0.580 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- pearson3 (shape 1.0, loc 60.0, scale 25.0 m3/s), n = 30, c = 0.95: coverage 0.895 to 0.944 over 8 values, asserted against at least 0.840 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- pearson3 (shape 1.0, loc 60.0, scale 25.0 m3/s), n = 30, c = 0.68: coverage 0.656 to 0.687 over 8 values, asserted against at least 0.600 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- pearson3 (shape 1.0, loc 60.0, scale 25.0 m3/s), n = 60, c = 0.95: coverage 0.917 to 0.937 over 8 values, asserted against at least 0.860 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- pearson3 (shape 1.0, loc 60.0, scale 25.0 m3/s), n = 60, c = 0.68: coverage 0.662 to 0.699 over 8 values, asserted against at least 0.610 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- weibull (shape 1.5, loc 10.0, scale 50.0 m3/s), n = 30, c = 0.95: coverage 0.906 to 0.916 over 8 values, asserted against at least 0.850 within the Monte Carlo error; 1000 samples, seed 20261125, 168 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- weibull (shape 1.5, loc 10.0, scale 50.0 m3/s), n = 30, c = 0.68: coverage 0.642 to 0.677 over 8 values, asserted against at least 0.590 within the Monte Carlo error; 1000 samples, seed 20261125, 168 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- weibull (shape 1.5, loc 10.0, scale 50.0 m3/s), n = 60, c = 0.95: coverage 0.915 to 0.953 over 8 values, asserted against at least 0.860 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- weibull (shape 1.5, loc 10.0, scale 50.0 m3/s), n = 60, c = 0.68: coverage 0.669 to 0.687 over 8 values, asserted against at least 0.610 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing

**Tests by class (CMP §6):** frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7); coverage (CMP-6.11).

<a id="quantile_interval_delta"></a>
### Interval of the quantiles of a maximum-likelihood fit by the delta method (KZGW 2017)

`statystyk.intervals.quantile_interval_delta` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
Q_T \mp z\,\sigma_T,\quad z = \Phi^{-1}\left(\tfrac{1 + c}{2}\right);\quad\sigma_T^2 = \frac{\varphi^2(p, \lambda)}{\alpha^2 N},\ \varphi^2 = \frac{\lambda t'^2 - 2 t' t + \psi'(\lambda) t^2}{\lambda\psi'(\lambda) - 1};\quad \sigma_T = \frac{Q_T - \varepsilon}{k\sqrt{N}}\sqrt{1 + \frac{(\Gamma'(2) - \ln(-\ln p))^2}{\pi^2/6}};\quad \varepsilon + (Q_T - \varepsilon)\,e^{\mp z \frac{s}{\sqrt{N}}\sqrt{1 + u_p^2/2}};\quad \sigma_T^2 = \nabla Q_T^{\top} I_o^{-1} \nabla Q_T
$$

Plain text: `z = Phi^-1((1 + c) / 2), p = 1/T, N values; log-normal: loc + (Q_T - loc) exp(-+ z s / sqrt(N) sqrt(1 + u_p**2 / 2)), u_p = Phi^-1(1 - p) (eq. 3.41, 2.9); Pearson III: Q_T -+ z sigma_T, sigma_T**2 = phi**2 / (alpha**2 N), phi**2 = (lambda t'**2 - 2 t' t + psi'(lambda) t**2) / (lambda psi'(lambda) - 1) with lambda = 4 / G**2, alpha = 2 / (scale |G|), t the standard gamma quantile and t' its derivative in lambda (eq. 3.26-3.27), evaluated as sigma_T**2 = scale**2 / N [(1 + G K / 2)**2 + (K + G dK/dG)**2 / (4 lambda (lambda psi'(lambda) - 1))], K = (Q_T - loc) / scale, at G = 0 scale**2 / N (1 + u_p**2 / 2); Weibull: Q_T -+ z (Q_T - loc) / (k sqrt(N)) sqrt(1 + (Gamma'(2) - ln(-ln p))**2 / (pi**2 / 6)) (eq. 3.56-3.57); GEV: Q_T -+ z sqrt(g' V g), V the inverse of the observed information of (c, loc, scale), the negative Hessian of the log-likelihood by central differences, g the gradient of Q_T; minima: the GEV of the negated minima, its bounds negated and swapped; a bound of a discharge below 0 is a gap`

**Sources**

- KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), eq. 3.26-3.27 and ex. 3.2 (Pearson III), eq. 3.41 and ex. 3.3, eq. 2.9 and table 2.3 (log-normal), eq. 3.56-3.57 and ex. 3.4 (Weibull), pp. 21-55; the upper bound at beta = 84 % with u_beta = 0.994 (eq. 3.12) (open) <https://kzgw.gov.pl/files/zam-pub/20170402-przeglad-i-aktualizacja-map/zal-2-do-OPZ-ujednolicony-1.pdf>
- Stedinger, J.R., Vogel, R.M. and Foufoula-Georgiou, E. (1993). Frequency analysis of extreme events. In: Maidment, D.R. (ed.), Handbook of Hydrology, ch. 18. McGraw-Hill, sect. 18.4.2, eqs. 18.4.7-18.4.8, p. 18.30: the variance of the log-normal quantile by maximum likelihood (the source of KZGW's eq. 2.9) (open) <https://efi.eng.uci.edu/papers/efg_FA.pdf>
- Coles, S. (2001). An Introduction to Statistical Modeling of Extreme Values. Springer, sect. 3.3.2-3.3.3: the observed information of the GEV's maximum likelihood, the delta method for return levels, regular for xi > -0.5 (author-provided)
- Heo, J.-H., Salas, J.D. and Kim, K.-D. (2001). Estimation of confidence intervals of quantiles for the Weibull distribution. Stochastic Environmental Research and Risk Assessment 15(4), 284-309, the variance of the Weibull quantile by maximum likelihood (KZGW's eq. 3.57) (author-provided)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4, tables 3.5, 3.10 and 3.13 (pp. 39-55): annual maxima of 0.81 m3/s (Rypienica at Rypin) to 111 m3/s (Czarna at Polana) |
| `distribution` | $F$ | - | choice of log_normal, gev, pearson3, weibull | – | – | – |
| `shape` | $k$ | - | real | (-inf, inf), test bound low -9.0 and high 50.0 (the shapes of Statystyk's estimators: a Pearson III skewness above -9 by least squares, a GEV c and a Weibull shape of at most 50) | unstated | [-0.6, 2.7]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `loc` | $\xi$ | m3/s | real | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [-1.0, 35.4]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `scale` | $\alpha$ | m3/s | real | (0.0, inf), test bound high 1000000.0 (the formulas are homogeneous in the unit of loc and scale (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river) | unstated | [1.0, 37.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4 (the Czarna at Polana, the Rypienica at Rypin, the Świślina at Rzepin, tables 3.5, 3.10 and 3.13): the parameters Statystyk's four estimators give their annual maxima, with the log-normal and Weibull parameters the examples print (pp. 47-48 and 53-54) |
| `return_periods_years` | $T$ | years | real_array | (1.0, inf), test bound high 1000000.0 (a million years lies far beyond every design flood (the Polish rules ask for 5,000 years at most) and tests the far tail of each distribution) | unstated | [2.0, 5000.0]: Rozporządzenie Ministra Środowiska z dnia 20 kwietnia 2007 r. w sprawie warunków technicznych, jakim powinny odpowiadać budowle hydrotechniczne i ich usytuowanie (Dz.U. 2007 nr 86 poz. 579); Dz.U. 2026 poz. 692 repeats its values, załącznik nr 4: the control flood of a structure of class I at p = 0.02 %, 5,000 years; Statystyk's default return periods start at 2 years |
| `confidence_levels` | $c$ | - | real_array | (0.0, 1.0) | unstated | [0.68, 0.95]: Nogat (2026). Decisions of the ecosystem: Intervals beside point estimates, computed by Hydrolog, shown by Obserwator, two-sided and central at each confidence_level asked; Obserwator stores 0.95 and 0.68 |
| `variable` | $v$ | - | choice of discharge, stage | – | – | – |
| `extremes` | $e$ | - | choice of maxima, minima | – | – | – |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `shape_of_the_distribution` | physical | shape > 0 for the log-normal (s) and Weibull (k) | Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17, 261-272, scipy.stats.lognorm, shape s > 0, and scipy.stats.weibull_min, shape c > 0 |
| `enough_values` | precondition | N > p, the parameters of the fit: N >= 3 for the log-normal, N >= 4 for the others | Smith, R.L. (1985). Maximum likelihood estimation in a class of nonregular cases. Biometrika 72(1), 67-90, the likelihood of a three-parameter distribution has no maximum where the bound of its support can lie on a value; a value more than the parameters is Statystyk's rule, for the log-normal too |
| `values_not_all_equal` | precondition | min(x) < max(x) | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.5: the likelihood of values all equal grows without limit as the scale falls to 0 |
| `shape_of_a_likelihood_maximum` | precondition | the shapes where the search of fit_maximum_likelihood finds a maximum: GEV -1 < c < 1, Pearson III \|G\| < 2, Weibull 1 < k < 50 | Smith, R.L. (1985). Maximum likelihood estimation in a class of nonregular cases. Biometrika 72(1), 67-90, the density infinite at the bound of the support (GEV c >= 1, Pearson III \|G\| >= 2, Weibull k <= 1) leaves the likelihood without a maximum |
| `minima_of_the_gev` | precondition | minima only by the GEV of the negated minima | WMO (2008). Manual on Low-flow Estimation and Prediction, Operational Hydrology Report No. 50, WMO-No. 1029, sect. 7.5: the GEV of minima, min(x) = -max(-x) |
| `distinct_levels` | precondition | the confidence levels are distinct | Nogat (2026). Decisions of the ecosystem: Intervals beside point estimates, computed by Hydrolog, shown by Obserwator, two-sided and central at each confidence_level asked; Obserwator stores 0.95 and 0.68 |
| `regular_likelihood` | precondition | a GEV regular at the point: c < 0.5 (xi > -0.5) and its observed information positive definite | Smith, R.L. (1985). Maximum likelihood estimation in a class of nonregular cases. Biometrika 72(1), 67-90, the maximum-likelihood estimators of the GEV are regular, with the usual asymptotic normality, for xi > -0.5 |

**Constants**

| Constant | Symbol | Value | Unit | Source |
|---|---|---|---|---|
| `gamma_prime_2` | $\Gamma'(2)$ | 0.42278433509846713 | - | KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), eq. 3.26-3.27 and ex. 3.2 (Pearson III), eq. 3.41 and ex. 3.3, eq. 2.9 and table 2.3 (log-normal), eq. 3.56-3.57 and ex. 3.4 (Weibull), pp. 21-55; the upper bound at beta = 84 % with u_beta = 0.994 (eq. 3.12) |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `lower` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |
| `upper` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- two-sided and central at each confidence level c, each tail (1 - c) / 2; the upper bound at c = 0.68 is KZGW's one-sided upper bound at beta = 84 % (c = 2 beta - 1); every level of one call from one computation
- the delta method as KZGW (2017) applies it: the bound of the support held at its estimate (Pearson III's loc - 2 scale / G, the Weibull's loc, the log-normal's loc, 0 in Statystyk's fits) and the expected information of the two other parameters in closed form: Pearson III of the gamma's lambda and alpha, the Weibull of ln(x - loc) as the Gumbel distribution of minima, the log-normal of the normal mean and standard deviation of ln(x - loc), the interval taken on that scale; the GEV by the observed information of its three parameters
- the parameters of fit_maximum_likelihood: the log-normal's s with the divisor N (KZGW's eq. 2.6 divides by N - 1); N the number of values
- KZGW's u_beta = 0.994 at beta = 84 % is z at c = 0.68, 0.99446 unrounded
- Pearson III's eq. 3.27 rearranged without its cancellation of order lambda as G -> 0: dK/dG by central differences of scipy's pearson3.isf in G, steps 1e-3 and 5e-4 combined by Richardson's extrapolation, for |G| >= 0.01, below by the Cornish-Fisher expansion of the gamma quantile to G**3; lambda (lambda psi'(lambda) - 1) by its asymptotic series above lambda = 10; a negative G by the mirror distribution, the same expression
- the Weibull's eq. 3.57 applied to the quantile above the bound, Q_T - loc (the two-parameter quantile it is derived for); KZGW's ex. 3.4 applies it to Q_T (5.24 against 4.88 m3/s at p = 10 %), so ex. 3.4 is no reference case; Heo et al. (2001), the source of eq. 3.57, is closed access and was not read
- the GEV's observed information by central differences of the log-likelihood of the standardised sample (the search's of fit_maximum_likelihood), steps 1e-4 of c and 1e-4 of the scale for loc and the scale, 19 evaluations; scipy's genextreme with c = -xi; regular where c < 0.5 and the information is positive definite (Smith 1985), else refused (regular_likelihood)
- where KZGW reads the bound from a graph (ex. 3.2, 3.4) or from its quantile formula (eq. 3.36), Statystyk holds its own estimate; KZGW's eqs. 2.9 and 3.41 multiply the whole quantile of its three-parameter log-normal (its bound 19.6 mm in table 2.3, 0.384 m3/s in ex. 3.3), Statystyk's log-normal has the bound 0, where both agree (the reference cases take loc 0 and the scale of the printed quantile)
- minima (Hydrolog's stats low-flow): the GEV of the negated minima with the location of fisher_tippett_minima, the quantile of the minima at the non-exceedance 1/T
- variable discharge (a discharge or another quantity never below 0, such as a precipitation depth): a bound below 0 is a gap, with the notice interval_not_computed (below_physical_range) naming its return periods and levels; stage: no such rule

**Assumptions**

- the estimator is near normal with the variance of the asymptotic theory: an approximation for 30 to 60 values whose coverage is simulated
- the annual extremes are independent and identically distributed

**Validation:** none: an interval of an estimator; its coverage, simulated from the distributions it fits at 30 and 60 values, is reported under the formula

**Notices:** none

**Numerical traps (CMP-6.6)**

- `moment_cancellation`: limit normal_limit: Pearson III's eq. 3.27 cancels terms of order lambda = 4 / G**2 as G -> 0; the rearranged form at G = 1e-9 and 0 gives the normal interval
- `singular_at_bound`: constraint cases regular_likelihood and shape_of_a_likelihood_maximum at their bounds: c = 0.5 and |G| = 2 are refused
- `gap_propagation`: type case values-nan_element: a gap is refused

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_sample`: inputs times 2^e (`values` e = 1.0, `loc` e = 1.0, `scale` e = 1.0) give outputs times 2^e (`lower` e = 1.0, `upper` e = 1.0)
- limit `nested_levels`: lower <= upper, and the interval of a smaller level lies inside that of a larger one
- limit `order_of_the_levels`: the rows follow the levels in the order given, from one sigma
- limit `normal_limit`: Pearson III at G = 0 (and 1e-9) is the normal distribution's interval, sigma**2 / N (1 + u_p**2 / 2)

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/flood-interval-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: Pearson III: KZGW's eq. 3.27, phi(p, lambda) / (alpha sqrt(N)) with phi**2 = (lambda t'**2 - 2 t' t + psi'(lambda) t**2) / (lambda psi'(lambda) - 1), t by Newton's method on mpmath's regularized incomplete gamma and t' = -(dP/dlambda) / (dP/dt) by mpmath.diff, at 50 digits, G = +-0.009 to +-1.9 (`tests/unit/test_interval_oracles.py::test_pearson3_sigma_is_kzgw_phi_in_mpmath`)
- exact: Weibull: the delta method of the two-parameter Weibull above its bound with the inverse of its expected information, the moments of the unit exponential as derivatives of Gamma by mpmath.diff, at 50 digits (eq. 3.57 is its closed form), k = 1.05 to 20 (`tests/unit/test_interval_oracles.py::test_weibull_sigma_is_the_delta_method_of_its_expected_information`)
- exact: log-normal: exp(mu + s u_p -+ z sqrt(g' V g)), V the inverse expected information of the normal (mu, s) with the divisor N, u_p and z by mpmath's erfinv at 50 digits, s = 0.1 to 1.5 (`tests/unit/test_interval_oracles.py::test_log_normal_interval_is_eq_3_41_in_mpmath`)
- exact: GEV: the observed information as the Hessian of Coles's log-likelihood (eq. 3.7) and the gradient of the return level by mpmath.diff at 50 digits, at extRemes's estimates of floods11, portpirie and the negated minima of station 223207 (xi 0.43, -0.05, -0.45) (`tests/unit/test_interval_oracles.py::test_the_gev_observed_information_is_mpmaths`)
- frozen: R extRemes 2.2.1 fevd (GEV, MLE) and ci.fevd (return.level, method normal) on the seven samples of frequency_ml_samples.csv and the negated annual minima of station 223207 (WMO-No. 1029, table 7.1), T = 2 to 1000 years, c = 0.95 and 0.68; R 4.5.3, 2026-11-25 (`tests/oracles/interval_extremes_r.csv (tests/unit/test_interval_oracles.py)`)

**Coverage of its intervals (CMP-6.11)**

- Fisher-Tippett of minima (c 0.3, loc 40.0, scale 12.0 m3/s), n = 30, c = 0.95: coverage 0.750 to 0.796 over 8 values, asserted against at least 0.700 within the Monte Carlo error; 1000 samples, seed 20261125, 1200 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- Fisher-Tippett of minima (c 0.3, loc 40.0, scale 12.0 m3/s), n = 30, c = 0.68: coverage 0.561 to 0.641 over 8 values, asserted against at least 0.510 within the Monte Carlo error; 1000 samples, seed 20261125, 1200 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- Fisher-Tippett of minima (c 0.3, loc 40.0, scale 12.0 m3/s), n = 60, c = 0.95: coverage 0.830 to 0.922 over 8 values, asserted against at least 0.770 within the Monte Carlo error; 1000 samples, seed 20261125, 240 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- Fisher-Tippett of minima (c 0.3, loc 40.0, scale 12.0 m3/s), n = 60, c = 0.68: coverage 0.633 to 0.674 over 8 values, asserted against at least 0.580 within the Monte Carlo error; 1000 samples, seed 20261125, 240 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- gev (shape -0.1, loc 50.0, scale 20.0 m3/s), n = 30, c = 0.95: coverage 0.825 to 0.923 over 8 values, asserted against at least 0.770 within the Monte Carlo error; 1000 samples, seed 20261125, 8 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- gev (shape -0.1, loc 50.0, scale 20.0 m3/s), n = 30, c = 0.68: coverage 0.633 to 0.728 over 8 values, asserted against at least 0.580 within the Monte Carlo error; 1000 samples, seed 20261125, 8 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- gev (shape -0.1, loc 50.0, scale 20.0 m3/s), n = 60, c = 0.95: coverage 0.864 to 0.942 over 8 values, asserted against at least 0.810 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- gev (shape -0.1, loc 50.0, scale 20.0 m3/s), n = 60, c = 0.68: coverage 0.657 to 0.724 over 8 values, asserted against at least 0.600 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- log_normal (shape 0.6, loc 0.0, scale 50.0 m3/s), n = 30, c = 0.95: coverage 0.925 to 0.948 over 8 values, asserted against at least 0.870 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- log_normal (shape 0.6, loc 0.0, scale 50.0 m3/s), n = 30, c = 0.68: coverage 0.661 to 0.685 over 8 values, asserted against at least 0.610 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- log_normal (shape 0.6, loc 0.0, scale 50.0 m3/s), n = 60, c = 0.95: coverage 0.936 to 0.949 over 8 values, asserted against at least 0.880 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- log_normal (shape 0.6, loc 0.0, scale 50.0 m3/s), n = 60, c = 0.68: coverage 0.633 to 0.669 over 8 values, asserted against at least 0.580 within the Monte Carlo error; 1000 samples, seed 20261125, 0 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- pearson3 (shape 1.0, loc 60.0, scale 25.0 m3/s), n = 30, c = 0.95: coverage 0.752 to 0.849 over 8 values, asserted against at least 0.700 within the Monte Carlo error; 1000 samples, seed 20261125, 680 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- pearson3 (shape 1.0, loc 60.0, scale 25.0 m3/s), n = 30, c = 0.68: coverage 0.485 to 0.631 over 8 values, asserted against at least 0.430 within the Monte Carlo error; 1000 samples, seed 20261125, 680 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- pearson3 (shape 1.0, loc 60.0, scale 25.0 m3/s), n = 60, c = 0.95: coverage 0.856 to 0.935 over 8 values, asserted against at least 0.800 within the Monte Carlo error; 1000 samples, seed 20261125, 40 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- pearson3 (shape 1.0, loc 60.0, scale 25.0 m3/s), n = 60, c = 0.68: coverage 0.528 to 0.676 over 8 values, asserted against at least 0.470 within the Monte Carlo error; 1000 samples, seed 20261125, 40 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- weibull (shape 1.5, loc 10.0, scale 50.0 m3/s), n = 30, c = 0.95: coverage 0.737 to 0.779 over 8 values, asserted against at least 0.680 within the Monte Carlo error; 1000 samples, seed 20261125, 1232 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- weibull (shape 1.5, loc 10.0, scale 50.0 m3/s), n = 30, c = 0.68: coverage 0.527 to 0.567 over 8 values, asserted against at least 0.470 within the Monte Carlo error; 1000 samples, seed 20261125, 1232 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- weibull (shape 1.5, loc 10.0, scale 50.0 m3/s), n = 60, c = 0.95: coverage 0.913 to 0.928 over 8 values, asserted against at least 0.860 within the Monte Carlo error; 1000 samples, seed 20261125, 64 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing
- weibull (shape 1.5, loc 10.0, scale 50.0 m3/s), n = 60, c = 0.68: coverage 0.612 to 0.676 over 8 values, asserted against at least 0.560 within the Monte Carlo error; 1000 samples, seed 20261125, 64 bounds not computed: an approximate interval: its coverage at 30 and 60 values is the method's and is reported (CMP-6.11); the floor stands for no source, it is the lowest coverage over the return periods of this setting first simulated, 2026-11-25, less 0.05 and rounded down, so that a fall below it is a change of the code; samples maximum likelihood cannot fit, or whose interval is refused, hold nothing

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7); coverage (CMP-6.11).

<a id="plotting_positions"></a>
### Plotting positions of annual maxima: exceedance probabilities and return periods

`statystyk._types.compute_plotting_positions` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
p_i = \frac{i - a}{n + 1 - 2a},\qquad T_i = \frac{1}{p_i}
$$

Plain text: `p_i = (i - a) / (n + 1 - 2a) and T_i = 1 / p_i of the value of rank i = 1 ... n, ranked from the largest (rank 1); a = 0 (Weibull, i / (n + 1)), 1/2 (Hazen, (i - 1/2) / n) or 2/5 (Cunnane, (i - 2/5) / (n + 1/5))`

**Sources**

- WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.6.1, p. II.5-14: the exceedance probability p_i of the ith largest flood x(i) by the Weibull formula i / (n + 1), the Cunnane formula (i - 0.40) / (n + 0.2) and the Hazen formula (i - 0.5) / n (open) <https://www.hydrology.nl/images/docs/hwrp/WMO_Guide_168_Vol_II_en.pdf>
- KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), eq. 3.7, p. 29: p_i = i / (N + 1) 100 %, the empirical exceedance probability of the ith largest annual maximum; example 3.4, table 3.13, pp. 54-55 (open) <https://kzgw.gov.pl/files/zam-pub/20170402-przeglad-i-aktualizacja-map/zal-2-do-OPZ-ujednolicony-1.pdf>
- WMO (2008). Manual on Low-flow Estimation and Prediction, Operational Hydrology Report No. 50, WMO-No. 1029, sect. 7.3, eq. 7.3, p. 59: P_i = (i - a) / (n + 1 - 2a), the non-exceedance probability of the ith smallest of n events; p. 60: the Weibull formula is a = 0; sect. 7.8, step I, p. 65: the AM(7) values ranked ascending, the smallest rank 1, and the Weibull formula (open) <https://library.wmo.int/idurl/4/32176>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_{(i)}$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 3.2 to 3.4, tables 3.5, 3.10 and 3.13 (pp. 39-55): annual maxima of 0.81 m3/s (Rypienica at Rypin) to 111 m3/s (Czarna at Polana) |
| `method` | $a$ | - | choice of weibull, hazen, cunnane | – | – | – |

**Constants**

| Constant | Symbol | Value | Unit | Source |
|---|---|---|---|---|
| `a_weibull` | $a$ | 0 | - | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.6.1, p. II.5-14: the exceedance probability p_i of the ith largest flood x(i) by the Weibull formula i / (n + 1), the Cunnane formula (i - 0.40) / (n + 0.2) and the Hazen formula (i - 0.5) / n |
| `a_hazen` | $a$ | 1/2 | - | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.6.1, p. II.5-14: the exceedance probability p_i of the ith largest flood x(i) by the Weibull formula i / (n + 1), the Cunnane formula (i - 0.40) / (n + 0.2) and the Hazen formula (i - 0.5) / n |
| `a_cunnane` | $a$ | 2/5 | - | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.6.1, p. II.5-14: the exceedance probability p_i of the ith largest flood x(i) by the Weibull formula i / (n + 1), the Cunnane formula (i - 0.40) / (n + 0.2) and the Hazen formula (i - 0.5) / n |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `values_sorted` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |
| `exceedance_prob` | - | real_array | (0.0, 1.0) | 4 ulp of the bound |
| `return_periods` | years | real_array | (1.0, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the exceedance probability of the ith largest value, rank 1 the largest (WMO-No. 168 sect. 5.6.1; KZGW 2017 eq. 3.7, Polish p_i = i / (N + 1)); the return period T = 1 / p, as of the quantiles of the maxima
- the general form (i - a) / (n + 1 - 2a) of WMO-No. 1029 eq. 7.3 with the a of WMO-No. 168 sect. 5.6.1; no Gringorten formula
- tied values keep consecutive ranks, each with its own position, as KZGW 2017 table 3.13 ranks its two values of 10.3 and of 7.88 m3/s
- the sample in any unit: the positions depend on the ranks only

**Assumptions**

None stated.

**Validation:** none: an estimate of the probability of each value of the ranked sample

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: limit exact_rational: the return period one over the smallest position, about 1 / n, of up to 10,000 values; the positions never reach 0 or 1
- `gap_propagation`: type case values-nan_element: a gap is refused

**Properties (CMP-6.5)**

- units: homogeneous
- monotonic: `values` increasing
- scaling `unit_of_the_sample`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (`values_sorted` e = 1.0)
- limit `exact_rational`: the positions and return periods of the definition in exact rational arithmetic, for samples of 1 to 10,000 values
- symmetry `order`: the sample in the reverse order has the same positions
- symmetry `mirror`: the negated sample has the negated values in the reverse order and the same positions

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/flood-frequency-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the positions and return periods in exact rational arithmetic (fractions) (`tests/unit/test_formulas_flood_frequency.py (limit exact_rational)`)
- established: scipy.stats.mstats.plotting_positions with alpha = beta = a (`tests/unit/test_formulas_flood_frequency.py (test_the_plotting_positions_are_scipys)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); established implementations (CMP-6.3); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="non_exceedance_positions"></a>
### Plotting positions of annual minima: non-exceedance probabilities and return periods

`statystyk._types.compute_non_exceedance_positions` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
p_i = \frac{i - a}{n + 1 - 2a},\qquad T_i = \frac{1}{p_i}
$$

Plain text: `p_i = (i - a) / (n + 1 - 2a) and T_i = 1 / p_i of the value of rank i = 1 ... n, ranked from the smallest (rank 1); a = 0 (Weibull, i / (n + 1)), 1/2 (Hazen, (i - 1/2) / n) or 2/5 (Cunnane, (i - 2/5) / (n + 1/5))`

**Sources**

- WMO (2008). Manual on Low-flow Estimation and Prediction, Operational Hydrology Report No. 50, WMO-No. 1029, sect. 7.3, eq. 7.3, p. 59: P_i = (i - a) / (n + 1 - 2a), the non-exceedance probability of the ith smallest of n events; p. 60: the Weibull formula is a = 0; sect. 7.8, step I, p. 65: the AM(7) values ranked ascending, the smallest rank 1, and the Weibull formula (open) <https://library.wmo.int/idurl/4/32176>
- WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.6.1, p. II.5-14: the exceedance probability p_i of the ith largest flood x(i) by the Weibull formula i / (n + 1), the Cunnane formula (i - 0.40) / (n + 0.2) and the Hazen formula (i - 0.5) / n (open) <https://www.hydrology.nl/images/docs/hwrp/WMO_Guide_168_Vol_II_en.pdf>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_{(i)}$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [0.0, 78.0]: WMO (2008). Manual on Low-flow Estimation and Prediction, Operational Hydrology Report No. 50, WMO-No. 1029, table 7.1, p. 64: the AM(7) annual minima of stations 223204 and 223207, 0 to 78 in the unit of the table |
| `method` | $a$ | - | choice of weibull, hazen, cunnane | – | – | – |

**Constants**

| Constant | Symbol | Value | Unit | Source |
|---|---|---|---|---|
| `a_weibull` | $a$ | 0 | - | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.6.1, p. II.5-14: the exceedance probability p_i of the ith largest flood x(i) by the Weibull formula i / (n + 1), the Cunnane formula (i - 0.40) / (n + 0.2) and the Hazen formula (i - 0.5) / n |
| `a_hazen` | $a$ | 1/2 | - | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.6.1, p. II.5-14: the exceedance probability p_i of the ith largest flood x(i) by the Weibull formula i / (n + 1), the Cunnane formula (i - 0.40) / (n + 0.2) and the Hazen formula (i - 0.5) / n |
| `a_cunnane` | $a$ | 2/5 | - | WMO (2009). Guide to Hydrological Practices, 6th ed., Volume II: Management of Water Resources and Application of Hydrological Practices, WMO-No. 168, sect. 5.6.1, p. II.5-14: the exceedance probability p_i of the ith largest flood x(i) by the Weibull formula i / (n + 1), the Cunnane formula (i - 0.40) / (n + 0.2) and the Hazen formula (i - 0.5) / n |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `values_ascending` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |
| `non_exceedance_probabilities` | - | real_array | (0.0, 1.0) | 4 ulp of the bound |
| `return_periods` | years | real_array | (1.0, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the non-exceedance probability of the ith smallest value, rank 1 the smallest (WMO-No. 1029 eq. 7.3 and sect. 7.8, step I); the return period T = 1 / F of a low flow undercut once in T years (WMO-No. 1029 eq. 7.14), as of the quantiles of fisher_tippett_minima
- the general form (i - a) / (n + 1 - 2a) of WMO-No. 1029 eq. 7.3 with the a of WMO-No. 168 sect. 5.6.1; no Gringorten formula
- tied values keep consecutive ranks, each with its own position, as KZGW 2017 table 3.13 ranks its two values of 10.3 and of 7.88 m3/s
- the sample in any unit: the positions depend on the ranks only

**Assumptions**

None stated.

**Validation:** none: an estimate of the probability of each value of the ranked sample

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: limit exact_rational: the return period one over the smallest position, about 1 / n, of up to 10,000 values; the positions never reach 0 or 1
- `gap_propagation`: type case values-nan_element: a gap is refused

**Properties (CMP-6.5)**

- units: homogeneous
- monotonic: `values` increasing
- scaling `unit_of_the_sample`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (`values_ascending` e = 1.0)
- limit `exact_rational`: the positions and return periods of the definition in exact rational arithmetic, for samples of 1 to 10,000 values
- symmetry `order`: the sample in the reverse order has the same positions
- symmetry `mirror`: the negated sample has the negated values in the reverse order and the same positions

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/flood-frequency-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the positions and return periods in exact rational arithmetic (fractions) (`tests/unit/test_formulas_flood_frequency.py (limit exact_rational)`)
- established: scipy.stats.mstats.plotting_positions with alpha = beta = a (`tests/unit/test_formulas_flood_frequency.py (test_the_plotting_positions_are_scipys)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); established implementations (CMP-6.3); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="mann_kendall"></a>
### Mann-Kendall test of a monotonic trend: S, Var(S) with ties, Z and the two-sided p

`statystyk.stationarity.mann_kendall` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
S = \sum_{i<j} \operatorname{sgn}(x_j - x_i),\quad \operatorname{Var}(S) = \frac{n(n-1)(2n+5) - \sum_p t_p(t_p-1)(2t_p+5)}{18},\quad Z = \frac{S - \operatorname{sgn} S}{\sqrt{\operatorname{Var}(S)}},\quad p = \begin{cases} P(|S'| \ge |S|) & n < n_0 \\ 2\,P(Z' > |Z|) & n \ge n_0 \end{cases}
$$

Plain text: `S = sum_{i<j} sgn(x_j - x_i); Var(S) = [n (n - 1) (2n + 5) - sum_p t_p (t_p - 1) (2 t_p + 5)] / 18 over the groups of t_p equal values; Z = (S - 1) / sqrt(Var(S)) for S > 0, 0 for S = 0, (S + 1) / sqrt(Var(S)) for S < 0; p = P(|S'| >= |S|) of the exact distribution of S below n0 values, else 2 P(Z' > |Z|) of the standard normal`

**Sources**

- Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, eqs. 16.1 to 16.4, pp. 209-211: S, Var(S) corrected for ties, Z with a continuity correction of one; section 16.4.1 and table A18: the exact probabilities of S below n = 10 (open) <https://digital.library.unt.edu/ark:/67531/metadc1197046/m2/1/high_res_d/7037501.pdf>
- Hirsch, R.M., Slack, J.R., Smith, R.A. (1981). Techniques of trend analysis for monthly water quality data. U.S. Geological Survey Open-File Report 81-488 (Water Resources Research 18(1), 107-121, 1982), eqs. 1, 2, 3b and 4, PDF pp. 6-7: S, its variance with ties after Kendall (1975) and Z; 'even for n = 10 the normal approximation is excellent, provided one uses a continuity correction of one unit' (open) <https://pubs.usgs.gov/of/1981/0488/report.pdf>
- KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), eqs. 1.1 to 1.4, pp. 10-11: S with sgn(0) = 0, its variance without the correction for ties, u = (S - sgn S) / sigma, the normal approximation 'już dla N >= 10' (open) <https://kzgw.gov.pl/files/zam-pub/20170402-przeglad-i-aktualizacja-map/zal-2-do-OPZ-ujednolicony-1.pdf>
- Pohlert, T. trend: Non-Parametric Trend Tests and Change-Point Detection, R package version 1.1.10, CRAN, R/mk.test.R: at least 3 values ('x' must have at least 3 elements), S, varS corrected for ties, z = sgn(S) (|S| - 1) / sigma, the two-sided p 2 min(0.5, P(Z > |z|)) (open) <https://cran.r-project.org/package=trend>
- Mann, H.B. (1945). Nonparametric tests against trend. Econometrica 13, 245-259 (author-provided)
- Kendall, M.G. (1975). Rank Correlation Methods, 4th ed. Griffin, London, p. 55: the normal approximation of S from n = 10 (quoted by Gilbert 1987, p. 211) (author-provided)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the test counts the signs of differences and Sen's slope scales with the unit of the series, so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage or a temperature may lie below 0, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 1.1, 1.2, 3.3 and 3.4, tables 1.1 (pp. 11-12), 1.2 (pp. 13-14), 3.10 (p. 48) and 3.13 (pp. 55-56): the Mann-Kendall test of the annual maxima of the Bóbr at Bukówka, the Czarna at Polana, the Rypienica at Rypin and the Świślina at Rzepin: annual maxima of 0.81 to 111 m3/s |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n >= 3 | Pohlert, T. trend: Non-Parametric Trend Tests and Change-Point Detection, R package version 1.1.10, CRAN, R/mk.test.R: at least 3 values ('x' must have at least 3 elements), S, varS corrected for ties, z = sgn(S) (\|S\| - 1) / sigma, the two-sided p 2 min(0.5, P(Z > \|z\|)) |

**Constants**

| Constant | Symbol | Value | Unit | Source |
|---|---|---|---|---|
| `exact_below` | $n_0$ | 10 | values | Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.4.2, p. 211: the normal approximation from n = 10 after Kendall (1975, p. 55), as KZGW (2017, p. 11) and Hirsch et al. (1981, PDF p. 7) state it; section 16.4.1 and table A18: the exact probabilities below |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `s` | - | integer | (-inf, inf) | 4 ulp of the bound |
| `var_s` | - | real | [0.0, inf) | 4 ulp of the bound |
| `z` | - | real | (-inf, inf) | 4 ulp of the bound |
| `p_value` | - | real | (0.0, 1.0] | 4 ulp of the bound |
| `p_value_method` | - | choice | – | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- values tie when exactly equal (round a series computed in floating point to its precision first); sgn(0) = 0, as KZGW (2017) eq. 1.2 defines it, though its worked examples count a tied pair as -1
- Var(S) corrected for the groups of ties (Gilbert eq. 16.3, Hirsch et al. eq. 3b, R's trend); KZGW (2017, p. 11) leaves the correction out
- Z with a continuity correction of one toward 0 and Z = 0 for S = 0 (Gilbert eq. 16.4, KZGW eq. 1.4)
- the p-value is two-sided: below n0 values the exact P(|S'| >= |S|) over every distinct ordering of the values, equally likely under no trend, ties respected (the q-multinomial coefficients, MacMahon 1916); from n0 values 2 P(Z' > |Z|) from the upper tail of the normal distribution (scipy's norm.sf, as R's trend), which keeps its digits for a strong trend
- a p-value below the smallest positive float (|Z| above about 38.5) is set to it, the end of the physical range (0, 1]
- the series in any unit: the statistics have none

**Assumptions**

- the values are independent and identically distributed under no trend (Gilbert 1987, p. 213; KZGW 2017, p. 10): serial correlation, as of daily or monthly flows, makes the test reject too often
- the values are in time order, one per time step; gaps of the record do not enter the test

**Validation:** none: a test of the hypothesis of no trend; its sources compare it with no observations

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: sqrt(Var(S)) at Var(S) = 0, a series of equal values: Z = 0 by S = 0, limit equal_values
- `exp_overflow`: the normal tail exp(-z^2/2) of a strong trend: 50 increasing values keep p = 1.3e-24 and 10,000 give the smallest positive float, not 0 (test_a_strong_trend_keeps_a_p_value_above_zero)
- `gap_propagation`: type case values-nan_element: a gap is refused
- `many_small_terms`: S sums n(n - 1)/2 signs in integers and Var(S) is one division of integers (test_s_of_a_long_series_is_exact)

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_series`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (none)
- limit `equal_values`: a series of equal values: S = 0, Var(S) = 0, Z = 0 (Gilbert's eq. 16.4 for S = 0) and p = 1, every ordering being the same
- limit `monotone_series_exact`: a strictly monotone series below n0 values has the exact p 2/n!
- limit `normal_tail`: from n0 values p equals erfc(|Z| / sqrt(2)), the normal tail of another algorithm
- symmetry `negated_series`: the negated series has the negated S and Z, the same Var(S) and p
- symmetry `reversed_series`: the series in reverse order has the negated S and Z, the same Var(S) and p

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/trend-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the null distribution of S by every ordering of the series (the permutation test's definition), with Fraction probabilities: p and the variance of the distribution, which is Var(S) with ties (`tests/unit/test_formulas_trend.py (test_the_exact_p_and_var_s_are_those_of_every_ordering)`)
- exact: the Mahonian numbers of the inversions of the permutations of n by the recurrence M(n, k) = M(n, k - 1) + M(n - 1, k) - M(n - 1, k - n), not the product of the q-factorial (`tests/unit/test_formulas_trend.py (test_the_exact_p_without_ties_is_that_of_the_mahonian_numbers)`)
- established: scipy.stats.kendalltau of the series against its times (SciPy 1.18.1): S from tau-b and, without ties below n0 values, the exact p (`tests/unit/test_formulas_trend.py (test_s_and_the_exact_p_are_scipys_kendalltau)`)
- frozen: R 4.4.3 trend 1.1.10 mk.test, modifiedmk 1.6 mkttest and Kendall 2.2.2 MannKendall on 13 series (`tests/oracles/trend_regime/r_oracle_outputs_headed.csv (tests/unit/test_formulas_trend.py, test_mann_kendall_is_rs)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); established implementations (CMP-6.3); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="sen_slope"></a>
### Sen's slope of a series with Conover's intercept

`statystyk.stationarity.sen_line` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
b = \operatorname*{median}_{t_i < t_j} \frac{x_j - x_i}{t_j - t_i},\quad a = \operatorname{median}(x) - b \operatorname{median}(t)
$$

Plain text: `b = median of the N' slopes (x_j - x_i) / (t_j - t_i) over the pairs with t_i < t_j; a = median(x) - b median(t)`

**Sources**

- Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.5, eqs. 16.8 and 16.9, p. 218: the N' slopes (x_i' - x_i) / (i' - i) of the pairs of data i' > i of different times (several values of one time give no slope among themselves), their median; Example 16.5, p. 219 (open) <https://digital.library.unt.edu/ark:/67531/metadc1197046/m2/1/high_res_d/7037501.pdf>
- Helsel, D.R., Hirsch, R.M., Ryberg, K.R., Archfield, S.A., Gilroy, E.J. (2020). Statistical Methods in Water Resources. U.S. Geological Survey Techniques and Methods 4-A3, section 10.1.1, eqs. 10.1 to 10.3, pp. 266-268: the Theil-Sen slope, the median of all pairwise slopes, and the intercept b0 = y_med - b1 x_med (Conover 1999) (open) <https://pubs.usgs.gov/tm/04/a03/tm4a3.pdf>
- Sen, P.K. (1968). Estimates of the regression coefficient based on Kendall's tau. Journal of the American Statistical Association 63, 1379-1389 (author-provided)
- Conover, W.J. (1980). Practical Nonparametric Statistics, 2nd ed. Wiley, New York, the intercept median(x) - slope median(t) (author-provided)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the test counts the signs of differences and Sen's slope scales with the unit of the series, so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage or a temperature may lie below 0, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 1.1, 1.2, 3.3 and 3.4, tables 1.1 (pp. 11-12), 1.2 (pp. 13-14), 3.10 (p. 48) and 3.13 (pp. 55-56): the Mann-Kendall test of the annual maxima of the Bóbr at Bukówka, the Czarna at Polana, the Rypienica at Rypin and the Świślina at Rzepin: annual maxima of 0.81 to 111 m3/s |
| `times` | $t_i$ | a | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (years of the Common Era or steps of a series of at most 5,000 values: a million exceeds both) | unstated | [1965.0, 2005.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 1.1, 1.2, 3.3 and 3.4, tables 1.1 (pp. 11-12), 1.2 (pp. 13-14), 3.10 (p. 48) and 3.13 (pp. 55-56): the Mann-Kendall test of the annual maxima of the Bóbr at Bukówka, the Czarna at Polana, the Rypienica at Rypin and the Świślina at Rzepin: the years 1965 to 2005 |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `same_length` | physical | one time per value | Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.5, eqs. 16.8 and 16.9, p. 218: the N' slopes (x_i' - x_i) / (i' - i) of the pairs of data i' > i of different times (several values of one time give no slope among themselves), their median; Example 16.5, p. 219 |
| `times_in_order` | physical | t[i+1] >= t[i]: the values in time order, several of one time allowed | Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.5, eqs. 16.8 and 16.9, p. 218: the N' slopes (x_i' - x_i) / (i' - i) of the pairs of data i' > i of different times (several values of one time give no slope among themselves), their median; Example 16.5, p. 219 |
| `two_times` | precondition | t[-1] > t[0]: two values of different times make a slope | Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.5, eqs. 16.8 and 16.9, p. 218: the N' slopes (x_i' - x_i) / (i' - i) of the pairs of data i' > i of different times (several values of one time give no slope among themselves), their median; Example 16.5, p. 219 |
| `slopes_in_float64` | precondition | 2 (max x - min x) / (least step of t) and the line (max x - min x) / (least step of t) max\|t\| + max\|x\| are finite in float64: every slope, the difference of two slopes and the intercept are | Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.5, eqs. 16.8 and 16.9, p. 218: the N' slopes (x_i' - x_i) / (i' - i) of the pairs of data i' > i of different times (several values of one time give no slope among themselves), their median; Example 16.5, p. 219 |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `slope` | m3/s/a | real | (-inf, inf) | 4 ulp of the bound |
| `intercept` | m3/s | real | (-inf, inf) | 4 ulp of the bound |
| `n_slopes` | - | integer | [1.0, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the slopes of the pairs of different times only: several values of one time (Gilbert's eq. 16.5 case) give no slope among themselves
- per unit of the times given: per year with years, per step with the steps 0, 1, 2 … of the series; R's trend and modifiedmk take the slopes per step of the index, the same where the years follow each other
- the median of an even number of slopes is the mean of the middle two
- Conover's intercept median(x) - b median(t) (Helsel et al. 2020, eq. 10.3), the line at t = 0; the trend vignette's alternative is the median of the residuals
- at most 5,000 values: every slope is held in memory, eight bytes each, 100 MB at 5,000 values; the estimator is meant for independent values, annual or monthly, whose longest records have a few hundred years

**Assumptions**

- a linear trend of the values in time; the estimator is robust to outliers, not to serial correlation of the values (as the Mann-Kendall test)

**Validation:** none: an estimator of the slope of a monotonic trend; its sources compare it with no observations

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: 1 / (t_j - t_i): pairs of one time give no slope and series of one time are refused by the precondition two_times; slopes beyond float64 by slopes_in_float64 (test_a_series_of_one_time_and_slopes_beyond_float64_are_refused)
- `gap_propagation`: type cases values-nan_element and times-nan_element: a gap is refused

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_values`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (`slope` e = 1.0, `intercept` e = 1.0)
- scaling `unit_of_the_times`: inputs times 2^e (`times` e = 1.0) give outputs times 2^e (`slope` e = -1.0)
- limit `straight_line`: the values of a straight line give its slope
- limit `exact_median`: the slope is the median of the slopes in exact rational arithmetic, rounded once
- symmetry `negated_values`: the negated values have the negated slope and intercept

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/trend-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the median of the slopes in exact rational arithmetic (fractions) (`tests/unit/test_formulas_trend.py (limit exact_median)`)
- established: scipy.stats.theilslopes with method='separate': the median of the slopes of the pairs with x_j > x_i and the intercept median(y) - slope median(x) (SciPy 1.18.1) (`tests/unit/test_formulas_trend.py (test_the_line_is_scipys_theilslopes)`)
- frozen: R 4.4.3 trend 1.1.10 sens.slope and modifiedmk 1.6 mkttest on 13 series (`tests/oracles/trend_regime/r_oracle_outputs_headed.csv (tests/unit/test_formulas_trend.py, test_sens_slope_is_rs)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); established implementations (CMP-6.3); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="sen_interval"></a>
### Gilbert's confidence interval of Sen's slope

`statystyk.stationarity.sen_interval` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
C = z_{1-\alpha/2}\sqrt{\operatorname{Var}(S)},\quad M_1 = \frac{N' - C}{2},\quad M_2 = \frac{N' + C}{2},\quad b_L = Q_{(M_1)},\quad b_U = Q_{(M_2+1)}
$$

Plain text: `C = z(1 - alpha/2) sqrt(Var(S)); M1 = (N' - C) / 2, M2 = (N' + C) / 2; lower = the M1-th and upper = the (M2 + 1)-th of the N' ordered slopes, interpolated linearly between ranks`

**Sources**

- Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.5, steps 1 to 4, p. 218: C = Z(1 - alpha/2) [Var(S)]^(1/2), M1 = (N' - C)/2, M2 = (N' + C)/2, the limits the M1-th and the (M2 + 1)-th of the ordered slopes, 'for n as small as 10 unless there are many ties'; Example 16.5, p. 219, interpolates between ranks, as subroutine CONINT, appendix B, p. 289 (open) <https://digital.library.unt.edu/ark:/67531/metadc1197046/m2/1/high_res_d/7037501.pdf>
- Helsel, D.R., Hirsch, R.M., Ryberg, K.R., Archfield, S.A., Gilroy, E.J. (2020). Statistical Methods in Water Resources. U.S. Geological Survey Techniques and Methods 4-A3, section 10.1.1, eqs. 10.1 to 10.3, pp. 266-268: the Theil-Sen slope, the median of all pairwise slopes, and the intercept b0 = y_med - b1 x_med (Conover 1999) (open) <https://pubs.usgs.gov/tm/04/a03/tm4a3.pdf>
- Sen, P.K. (1968). Estimates of the regression coefficient based on Kendall's tau. Journal of the American Statistical Association 63, 1379-1389 (author-provided)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the test counts the signs of differences and Sen's slope scales with the unit of the series, so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage or a temperature may lie below 0, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 1.1, 1.2, 3.3 and 3.4, tables 1.1 (pp. 11-12), 1.2 (pp. 13-14), 3.10 (p. 48) and 3.13 (pp. 55-56): the Mann-Kendall test of the annual maxima of the Bóbr at Bukówka, the Czarna at Polana, the Rypienica at Rypin and the Świślina at Rzepin: annual maxima of 0.81 to 111 m3/s |
| `times` | $t_i$ | a | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (years of the Common Era or steps of a series of at most 5,000 values: a million exceeds both) | unstated | [1965.0, 2005.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 1.1, 1.2, 3.3 and 3.4, tables 1.1 (pp. 11-12), 1.2 (pp. 13-14), 3.10 (p. 48) and 3.13 (pp. 55-56): the Mann-Kendall test of the annual maxima of the Bóbr at Bukówka, the Czarna at Polana, the Rypienica at Rypin and the Świślina at Rzepin: the years 1965 to 2005 |
| `var_s` | $\operatorname{Var}(S)$ | - | real | [0.0, inf), test bound high 14000000000.0 (Var(S) of 5,000 values without ties, the most the spec takes, is 1.389e10) | unstated | [3139.0, 7921.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 1.1, 1.2, 3.3 and 3.4, tables 1.1 (pp. 11-12), 1.2 (pp. 13-14), 3.10 (p. 48) and 3.13 (pp. 55-56): the Mann-Kendall test of the annual maxima of the Bóbr at Bukówka, the Czarna at Polana, the Rypienica at Rypin and the Świślina at Rzepin: n = 30 to 41 with ties, Var(S) 3,139.7 to 7,920.7 |
| `alpha` | $\alpha$ | - | real | (0.0, 1.0) | unstated | [0.05, 0.05]: Obserwator 3.1.0.dev0, analysis registry (src/obserwator/store/analysis_registry.py), the stored analyses mann_kendall.* of series trend; KZGW (2017), p. 11, options alpha = 0.05; the significance level 0.05 of KZGW's test |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `same_length` | physical | one time per value | Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.5, steps 1 to 4, p. 218: C = Z(1 - alpha/2) [Var(S)]^(1/2), M1 = (N' - C)/2, M2 = (N' + C)/2, the limits the M1-th and the (M2 + 1)-th of the ordered slopes, 'for n as small as 10 unless there are many ties'; Example 16.5, p. 219, interpolates between ranks, as subroutine CONINT, appendix B, p. 289 |
| `times_in_order` | physical | t[i+1] >= t[i]: the values in time order, several of one time allowed | Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.5, steps 1 to 4, p. 218: C = Z(1 - alpha/2) [Var(S)]^(1/2), M1 = (N' - C)/2, M2 = (N' + C)/2, the limits the M1-th and the (M2 + 1)-th of the ordered slopes, 'for n as small as 10 unless there are many ties'; Example 16.5, p. 219, interpolates between ranks, as subroutine CONINT, appendix B, p. 289 |
| `two_times` | precondition | t[-1] > t[0]: two values of different times make a slope | Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.5, steps 1 to 4, p. 218: C = Z(1 - alpha/2) [Var(S)]^(1/2), M1 = (N' - C)/2, M2 = (N' + C)/2, the limits the M1-th and the (M2 + 1)-th of the ordered slopes, 'for n as small as 10 unless there are many ties'; Example 16.5, p. 219, interpolates between ranks, as subroutine CONINT, appendix B, p. 289 |
| `slopes_in_float64` | precondition | 2 (max x - min x) / (least step of t) and the line (max x - min x) / (least step of t) max\|t\| + max\|x\| are finite in float64: every slope, the difference of two slopes and the intercept are | Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.5, steps 1 to 4, p. 218: C = Z(1 - alpha/2) [Var(S)]^(1/2), M1 = (N' - C)/2, M2 = (N' + C)/2, the limits the M1-th and the (M2 + 1)-th of the ordered slopes, 'for n as small as 10 unless there are many ties'; Example 16.5, p. 219, interpolates between ranks, as subroutine CONINT, appendix B, p. 289 |
| `ranks_within_slopes` | precondition | 1 <= M1 and M2 + 1 <= N': both ranks lie among the N' ordered slopes (C <= N' - 2) | Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.5, steps 1 to 4, p. 218: C = Z(1 - alpha/2) [Var(S)]^(1/2), M1 = (N' - C)/2, M2 = (N' + C)/2, the limits the M1-th and the (M2 + 1)-th of the ordered slopes, 'for n as small as 10 unless there are many ties'; Example 16.5, p. 219, interpolates between ranks, as subroutine CONINT, appendix B, p. 289 |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `lower` | m3/s/a | real | (-inf, inf) | 4 ulp of the bound |
| `upper` | m3/s/a | real | (-inf, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- Gilbert's linear interpolation between ranks (his Example 16.5 and subroutine CONINT, appendix B); R's trend rounds the ranks (round(), half to even) and Helsel et al. (2020, eqs. 10.6-10.7) take whole ranks, which move the limits by up to 5 % of a limit at n <= 34 (compared with R's results)
- the Var(S) of the test of the same values, given by the caller; Gilbert's Exercise 16.3 builds it without the correction for ties on purpose
- z(1 - alpha/2) of the standard normal distribution (scipy's norm.ppf); an alpha whose 1 - alpha/2 rounds to 1 has no interval
- series trend gives the interval from ten values (Gilbert 1987, p. 218: the normal approximation of S it rests on), null below
- at most 5,000 values, as Sen's slope

**Assumptions**

- S approximately normal under no trend, from about ten values unless there are many ties (Gilbert 1987, p. 218)

**Validation:** none: a non-parametric confidence interval of the slope (Gilbert 1987, section 16.5); its sources compare it with no observations

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: sqrt(Var(S)) at Var(S) = 0: the middle slopes, limit holds_the_slope; ranks outside the slopes are refused by the precondition ranks_within_slopes
- `gap_propagation`: type cases values-nan_element and times-nan_element: a gap is refused

**Properties (CMP-6.5)**

- units: homogeneous
- monotonic: `var_s` decreasing, `alpha` increasing
- scaling `unit_of_the_values`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (`lower` e = 1.0, `upper` e = 1.0)
- scaling `unit_of_the_times`: inputs times 2^e (`times` e = 1.0) give outputs times 2^e (`lower` e = -1.0, `upper` e = -1.0)
- limit `holds_the_slope`: the interval holds Sen's slope, and at Var(S) = 0 it is the middle slopes

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/trend-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- algorithm: the ordered slopes sorted in full (numpy.sort) and the ranks interpolated on the whole ladder of ranks (numpy.interp), as Hydrolog 0.9.0.dev2 computed them (`tests/unit/test_formulas_trend.py (test_the_interval_is_the_interpolation_of_the_sorted_slopes)`)
- frozen: R 4.4.3 trend 1.1.10 sens.slope at 90 and 95 % on 13 series (`tests/oracles/trend_regime/r_oracle_outputs_headed.csv (tests/unit/test_formulas_trend.py, test_sens_interval_rounds_as_rs)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="pettitt"></a>
### Pettitt's change-point test: K, the change point and the approximate p

`statystyk.homogeneity.pettitt` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
U_t = 2\sum_{i \le t} r_i - t(n + 1),\quad K = \max_{1 \le t < n} |U_t|,\quad p = \min\left(1,\ 2 e^{-6K^2/(n^3 + n^2)}\right)
$$

Plain text: `U_t = 2 sum_{i<=t} r_i - t (n + 1) = sum_{i<=t} sum_{j>t} sgn(x_i - x_j) for t = 1 … n - 1 with the mid-ranks r_i; K = max_t |U_t|, the change point the first t of K; p = min(1, 2 exp(-6 K^2 / (n^3 + n^2)))`

**Sources**

- Pohlert, T. trend: Non-Parametric Trend Tests and Change-Point Detection, R package version 1.1.10, CRAN, R/pettitt.test.R and its help page: U_k = 2 sum_{i<=k} r_i - k (n + 1) of the ranks, U* = max |U_k|, the change point where |U_k| is largest, p = min(1, 2 exp(-6 U*^2 / (n^3 + n^2))), 'good for p <= 0.5' (after Verstraeten et al. 2006) (open) <https://cran.r-project.org/package=trend>
- Hussain, M.M. pyHomogeneity: a Python package for homogeneity tests of time series data, version 1.1, GitHub mmhs013/pyHomogeneity, pyhomogeneity.py, __pettitt and pettitt_test: U = 2 cumsum(r) - k (n + 1) over k = 1 … n - 1, the first k of max |U|, p = 2 exp(-6 U^2 / (n^3 + n^2)) (open) <https://github.com/mmhs013/pyHomogeneity>
- Pettitt, A.N. (1979). A non-parametric approach to the change-point problem. Journal of the Royal Statistical Society, Series C (Applied Statistics) 28(2), 126-135 (author-provided)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the tests rank the values, so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below 0, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 1.1, 1.2, 3.3 and 3.4, tables 1.1, 1.2, 3.10 and 3.13 (pp. 11-56): the annual maxima of the Bóbr at Bukówka, the Czarna at Polana, the Rypienica at Rypin and the Świślina at Rzepin: annual maxima of 0.81 to 111 m3/s |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n >= 2: a split t of 1 … n - 1 | Hussain, M.M. pyHomogeneity: a Python package for homogeneity tests of time series data, version 1.1, GitHub mmhs013/pyHomogeneity, pyhomogeneity.py, __pettitt and pettitt_test: U = 2 cumsum(r) - k (n + 1) over k = 1 … n - 1, the first k of max \|U\|, p = 2 exp(-6 U^2 / (n^3 + n^2)) |
| `values_not_all_equal` | precondition | min(x) < max(x): equal values give U_t = 0 for every t, no change point | Pohlert, T. trend: Non-Parametric Trend Tests and Change-Point Detection, R package version 1.1.10, CRAN, R/pettitt.test.R and its help page: U_k = 2 sum_{i<=k} r_i - k (n + 1) of the ranks, U* = max \|U_k\|, the change point where \|U_k\| is largest, p = min(1, 2 exp(-6 U*^2 / (n^3 + n^2))), 'good for p <= 0.5' (after Verstraeten et al. 2006) |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `k` | - | integer | [0.0, inf) | 4 ulp of the bound |
| `p_value` | - | real | (0.0, 1.0] | 4 ulp of the bound |
| `change_point_index` | - | integer | [1.0, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the mid-ranks of tied values (scipy's rankdata, R's rank)
- K over t = 1 … n - 1 (R's trend also takes t = n, where U_n = 0); the change point is the first t of K (R's trend returns every t of K), the number of values before the change, which names the year of the first value after it in homogeneity_tests
- p is Pettitt's approximation 2 exp(-6 K^2 / (n^3 + n^2)), capped at 1, good for p <= 0.5 (R's trend); it is conservative for short series: ten increasing values give 0.066 where the exact permutation p is 2 / C(10, 5) = 0.0079
- a p-value below the smallest positive float is set to it, the end of the physical range (0, 1]

**Assumptions**

- independent values with one change of location at most

**Validation:** none: a test of the hypothesis of no change; its sources compare it with no observations

**Notices:** none

**Numerical traps (CMP-6.6)**

- `exp_overflow`: exp(-6 K^2 / (n^3 + n^2)) of a long series with a step underflows: p is the smallest positive float, not 0 (test_a_long_step_keeps_a_p_value_above_zero)
- `gap_propagation`: type case values-nan_element: a gap is refused
- `many_small_terms`: the cumulative sums of the mid-ranks are whole numbers and half-numbers, exact in float64 (limit pairwise_definition, test_k_of_a_long_series_is_exact)

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_series`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (none)
- limit `complete_separation`: ten increasing values: K = n^2/4 = 25 at t = 5 and p = 2 exp(-6 625 / 1100)
- limit `pairwise_definition`: K and its t from the ranks equal those of the double sum of signs
- symmetry `negated_series`: the negated series has the same K, change point and p

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/trend-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- algorithm: U_t by its double sum of signs of the pairs on either side of t, not the ranks (`tests/unit/test_formulas_trend.py (limit pairwise_definition)`)
- frozen: R 4.4.3 trend 1.1.10 pettitt.test on 13 series (`tests/oracles/trend_regime/r_oracle_outputs_headed.csv (tests/unit/test_formulas_trend.py, test_pettitt_is_rs)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="ks_exact"></a>
### Exact two-sided p-value of the two-sample Kolmogorov-Smirnov D, ties respected

`statystyk.homogeneity.ks_exact` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
D = \max_x |F_1(x) - F_2(x)|,\quad p = 1 - \frac{\#\{\text{paths with } |i n - j m| < m n D \text{ at the ends of the ties}\}}{\binom{m + n}{m}}
$$

Plain text: `D = max_x |F1(x) - F2(x)| of the empirical distribution functions; p = P(D' >= D) over the C(m + n, m) equally likely splits of the pooled values into samples of m and n, ties respected: 1 - (the lattice paths from (0, 0) to (m, n) that keep |i n - j m| < m n D wherever a group of equal values ends) / C(m + n, m)`

**Sources**

- R Core Team. R: A Language and Environment for Statistical Computing, version 4.4.3, package stats, function ks.test, help page ks.test, Details: in the two-sample case an exact p-value is computed if the product of the sample sizes is less than 10000, with or without ties (the algorithm of Schröer and Trenkler 1995); Examples: with ties, D = 3/7, p = 8/33 (open) <https://stat.ethz.ch/R-manual/R-devel/library/stats/html/ks.test.html>
- Schröer, G., Trenkler, D. (1995). Exact and randomization distributions of Kolmogorov-Smirnov tests two or three samples. Computational Statistics & Data Analysis 20(2), 185-202 (author-provided)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `first` | $x$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the tests rank the values, so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below 0, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 1.1, 1.2, 3.3 and 3.4, tables 1.1, 1.2, 3.10 and 3.13 (pp. 11-56): the annual maxima of the Bóbr at Bukówka, the Czarna at Polana, the Rypienica at Rypin and the Świślina at Rzepin: annual maxima of 0.81 to 111 m3/s |
| `second` | $y$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the tests rank the values, so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below 0, so the same bound holds below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), examples 1.1, 1.2, 3.3 and 3.4, tables 1.1, 1.2, 3.10 and 3.13 (pp. 11-56): the annual maxima of the Bóbr at Bukówka, the Czarna at Polana, the Rypienica at Rypin and the Świślina at Rzepin: annual maxima of 0.81 to 111 m3/s |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `exact_size` | precondition | m n < 10000, R's bound of its exact test: the paths are counted on the lattice of the m n points | R Core Team. R: A Language and Environment for Statistical Computing, version 4.4.3, package stats, function ks.test, help page ks.test, Details: in the two-sample case an exact p-value is computed if the product of the sample sizes is less than 10000, with or without ties (the algorithm of Schröer and Trenkler 1995); Examples: with ties, D = 3/7, p = 8/33 |

**Constants**

| Constant | Symbol | Value | Unit | Source |
|---|---|---|---|---|
| `exact_product` | $m n$ | 10000 | - | R Core Team. R: A Language and Environment for Statistical Computing, version 4.4.3, package stats, function ks.test, help page ks.test, Details: in the two-sample case an exact p-value is computed if the product of the sample sizes is less than 10000, with or without ties (the algorithm of Schröer and Trenkler 1995); Examples: with ties, D = 3/7, p = 8/33 |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `d` | - | real | [0.0, 1.0] | 4 ulp of the bound |
| `p_value` | - | real | (0.0, 1.0] | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- two-sided; D taken only where a group of equal values ends, as the empirical distribution functions are steps there
- homogeneity_tests takes it for samples with ties and m n < 10000; scipy's ks_2samp, exact for a continuous distribution, without ties and beyond (conservative with ties: Helsel et al. 2020, Example 5.1, 0.0524 against 0.0478)
- the samples in any unit: D and p have none

**Assumptions**

- independent values; under homogeneity every split of the pooled values is equally likely

**Validation:** none: the exact null distribution of a test statistic; its sources compare it with no observations

**Notices:** none

**Numerical traps (CMP-6.6)**

- `gap_propagation`: type cases first-nan_element and second-nan_element: a gap is refused
- `many_small_terms`: the paths are counted in Python integers, exact however many (C(198, 99) is about 2e58), and p is one quotient (limit every_split)

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_samples`: inputs times 2^e (`first` e = 1.0, `second` e = 1.0) give outputs times 2^e (none)
- limit `complete_separation`: three values all below four others: D = 1 and p = 2 / C(7, 3)
- limit `every_split`: p equals P(D' >= D) counted over every split of the pooled values in rational arithmetic
- symmetry `swapped_samples`: the samples swapped give the same D and p
- symmetry `negated_samples`: the negated samples give the same D and p

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/trend-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: P(D' >= D) over every split of the pooled values, counted one by one in rational arithmetic (`tests/unit/test_formulas_trend.py (limit every_split)`)
- established: scipy.stats.ks_2samp with method='exact' (SciPy 1.18.1) on samples without ties (`tests/unit/test_formulas_trend.py (test_the_delegated_ks_2samp_is_exact_without_ties)`)
- frozen: R 4.4.3 stats::ks.test, exact, on three pairs of samples with ties (`tests/oracles/trend_regime/r_oracle_outputs_headed.csv (tests/unit/test_formulas_trend.py, test_ks_exact_is_rs)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); established implementations (CMP-6.3); frozen oracles (CMP-6.4); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="lag_one_correlation"></a>
### Lag-one serial correlation coefficient and its upper limit for independent values

`statystyk.autocorrelation.lag_one_correlation` · family `statistic` · formula_version 1 · status **oracle only** · mutation score not measured

$$
r_1 = \frac{\frac{1}{n-1}\sum_{t=1}^{n-1}(x_t - \bar{x})(x_{t+1} - \bar{x})}{\frac{1}{n}\sum_{t=1}^{n}(x_t - \bar{x})^2},\quad r_{1,u} = \frac{-1 + 1.645\sqrt{n - 2}}{n - 1}
$$

Plain text: `r1 = [sum_{t<n} (x_t - mean)(x_(t+1) - mean) / (n - 1)] / [sum_t (x_t - mean)^2 / n]; upper limit = [-1 + 1.645 sqrt(n - 2)] / (n - 1)`

**Sources**

- Yue, S., Pilon, P., Phinney, B., Cavadias, G. (2002). The influence of autocorrelation on the ability to detect trend in hydrological series. Hydrological Processes 16, 1807-1829, eqs. 14a and 14b, p. 1813: r_k = [1/(n - k)] sum (X_t - mean)(X_(t+k) - mean) / {(1/n) sum (X_t - mean)^2}, after Salas et al. (1980) (open) <https://doi.org/10.1002/hyp.1095>
- Yue, S., Pilon, P., Phinney, B., Cavadias, G. (2002). The influence of autocorrelation on the ability to detect trend in hydrological series. Hydrological Processes 16, 1807-1829, Appendix B, eq. B1, p. 1827: [-1 - 1.645 sqrt(n - 2)] / (n - 1) <= r1 <= [-1 + 1.645 sqrt(n - 2)] / (n - 1), the two-tailed test at 0.10, after Anderson (1942), Yevjevich (1972) and Salas et al. (1980) (open) <https://doi.org/10.1002/hyp.1095>
- Anderson, R.L. (1942). Distribution of the serial correlation coefficients. Annals of Mathematical Statistics 13(1), 1-13 (author-provided)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_t$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the coefficient has no unit, so any bound tests its arithmetic: a million m3/s exceeds the discharge of every river, and a stage or the rest of a detrended series may lie below 0) | unstated | [0.81, 111.0]: KZGW (2017). Aktualizacja metodyki obliczania przepływów i opadów maksymalnych o określonym prawdopodobieństwie przewyższenia dla zlewni kontrolowanych i niekontrolowanych, załącznik 2 do OPZ (wersja ujednolicona), tables 1.1, 1.2, 3.10 and 3.13: annual maxima of 0.81 to 111 m3/s, the series of the tests whose independence is checked |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n >= 3: the limit needs sqrt(n - 2) above 0 | Yue, S., Pilon, P., Phinney, B., Cavadias, G. (2002). The influence of autocorrelation on the ability to detect trend in hydrological series. Hydrological Processes 16, 1807-1829, Appendix B, eq. B1, p. 1827: [-1 - 1.645 sqrt(n - 2)] / (n - 1) <= r1 <= [-1 + 1.645 sqrt(n - 2)] / (n - 1), the two-tailed test at 0.10, after Anderson (1942), Yevjevich (1972) and Salas et al. (1980) |
| `values_not_all_equal` | precondition | min(x) < max(x): the variance divides the coefficient | Yue, S., Pilon, P., Phinney, B., Cavadias, G. (2002). The influence of autocorrelation on the ability to detect trend in hydrological series. Hydrological Processes 16, 1807-1829, eqs. 14a and 14b, p. 1813: r_k = [1/(n - k)] sum (X_t - mean)(X_(t+k) - mean) / {(1/n) sum (X_t - mean)^2}, after Salas et al. (1980) |

**Constants**

| Constant | Symbol | Value | Unit | Source |
|---|---|---|---|---|
| `normal_quantile` | $z$ | 329/200 | - | Yue, S., Pilon, P., Phinney, B., Cavadias, G. (2002). The influence of autocorrelation on the ability to detect trend in hydrological series. Hydrological Processes 16, 1807-1829, Appendix B, eq. B1, p. 1827: [-1 - 1.645 sqrt(n - 2)] / (n - 1) <= r1 <= [-1 + 1.645 sqrt(n - 2)] / (n - 1), the two-tailed test at 0.10, after Anderson (1942), Yevjevich (1972) and Salas et al. (1980) |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `correlation` | - | real | (-inf, inf) | 4 ulp of the bound |
| `upper_limit` | - | real | (-inf, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the divisors n - 1 of the products and n of the squares (Yue et al.'s eq. 14a); R's acf divides both by n, which gives (n - 1) / n of this coefficient
- neighbours are neighbouring values of the series as given: a gap in the years does not part them
- the upper limit of the two-tailed test at 0.10, that is of a one-tailed test at 0.05: only a positive correlation makes a test reject too often

**Assumptions**

- about normal values (Anderson 1942); a trend or a step in the series raises the coefficient too

**Validation:** none: a description of a series; Yue et al. (2002) apply it to annual discharges of Canadian rivers

**Notices:** none

**Numerical traps (CMP-6.6)**

- `moment_cancellation`: the variance of a spread far below the values: the deviations are centred twice (statystyk.aggregates), property reversed_series
- `gap_propagation`: type case values-nan_element: a gap is refused
- `singular_at_bound`: constraint case values_not_all_equal-violated: the variance 0 is refused before the division

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_series`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (none)
- limit `alternating_values`: values that alternate between two levels: -1
- limit `exact_fractions`: the coefficient equals its definition in exact fractions
- symmetry `reversed_series`: the series in reverse order has the same coefficient

**Reference cases (CMP-6.1)**

None.

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the definition in exact rational arithmetic (fractions) (`tests/unit/test_formulas_autocorrelation.py (limit exact_fractions)`)
- algorithm: the share of seeded independent normal series whose coefficient is above the limit, about 0.05 (`tests/unit/test_formulas_autocorrelation.py (test_independent_series_seldom_pass_the_limit)`)

**Tests by class (CMP §6):** oracles (CMP-6.2); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="exceedance_values"></a>
### Values of the duration curve equalled or exceeded on p % of the days (Weibull positions, linear interpolation)

`statystyk.duration.exceedance_values` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
Q_p = q_{(i)} + \theta\,\bigl(q_{(i+1)} - q_{(i)}\bigr),\quad i = \left\lfloor \tfrac{(n+1)\,p}{100} \right\rfloor,\quad \theta = \tfrac{(n+1)\,p}{100} - i,\quad q_{(1)} \ge \dots \ge q_{(n)}
$$

Plain text: `q(1) >= ... >= q(n) the n values with a value; h = (n + 1) p / 100, i = floor(h), theta = h - i; Q_p = q(i) + theta (q(i+1) - q(i)) for 1 <= i < n, q(1) for i < 1 and q(n) for i >= n`

**Sources**

- Vogel, R.M. and Fennessey, N.M. (1994). Flow-duration curves. I: New interpretation and confidence intervals. Journal of Water Resources Planning and Management 120(4), 485-504 (the authors' copy), pp. 488-489, eqs. (2a) and (3): Q_p,2 = (1 - theta) q(i) + theta q(i+1) with i = [(n + 1) p] and theta = (n + 1) p - i, the ordered observations q(i) plotted at the Weibull position p_i = i / (n + 1) (open) <https://sites.tufts.edu/richardvogel/files/2019/04/flowDuration1.pdf>
- NIST/SEMATECH (2012). e-Handbook of Statistical Methods, section 7.2.6.2, Percentiles, p (N + 1) = k + d: Y(p) = Y[k] + d (Y[k+1] - Y[k]) for 0 < k < N, Y[1] for k = 0 and Y[N] for k >= N, method R6 of Hyndman and Fan (1996); the example of twelve resistivities, 90th percentile 95.1981 ohm.cm (open) <https://www.itl.nist.gov/div898/handbook/prc/section2/prc262.htm>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $q$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the curve is homogeneous in the unit of the series (its scaling), so any bound tests its arithmetic: a million m3/s exceeds the discharge of every river, and a stage below its gauge's zero or a temperature may be negative, so the same bound holds below 0) | unstated | [1.24, 522.0]: IMGW-PIB, public hydrological data: the half-yearly characteristic flows (polr_Q) of station 150160180 Kłodzko on the Nysa Kłodzka, hydrological years 1971-2015 (1997 absent), the lowest flow NNQ 1.24 m3/s (2015) and the highest WWQ 522 m3/s (2006), between which its daily mean flows lie |
| `exceedance_percent` | $p$ | % | real_array | (0.0, 100.0) | unstated | [0.1, 99.9]: The duration curve: CURVE_PERCENTS of statystyk.duration, the percentages of every drawn curve, and the table's DEFAULT_PERCENTS; the thresholds Q70, Q90 and Q95 of Polish low-flow studies (Tokarczyk 2010, p. 32; Tomaszewski 2012, p. 68) lie between, 0.1 to 99.9 % |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `has_values` | precondition | n >= 1: at least one day with a value | NIST/SEMATECH (2012). e-Handbook of Statistical Methods, section 7.2.6.2, Percentiles, p (N + 1) = k + d: Y(p) = Y[k] + d (Y[k+1] - Y[k]) for 0 < k < N, Y[1] for k = 0 and Y[N] for k >= N, method R6 of Hyndman and Fan (1996); the example of twelve resistivities, 90th percentile 95.1981 ohm.cm |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `exceedance_values` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- p is the exceedance percentage: the share of the days with a value on which the value is equalled or exceeded (krzywa sum czasów trwania wraz z wyższymi); Q_p is the (100 - p)-th percentile of the values
- the Weibull plotting position m / (n + 1) of the value of rank m from the highest, linear interpolation between positions: Q_p,2 of Vogel and Fennessey (1994, eq. 3), method R6 of Hyndman and Fan (NIST e-Handbook 7.2.6.2), numpy's method 'weibull' and R's quantile type 6
- beyond the extreme positions 100 / (n + 1) and 100 n / (n + 1) % the end values hold, as R6 sets k = 0 to the minimum and k >= N to the maximum; Vogel and Fennessey leave Q_p,2 undefined before the first position and recommend interpolating to q(n+1) = 0 after the last, which Statystyk does not
- not the class method of Searcy (1959) and WMO-No. 1029 (sect. 6.1), whose share of a class is i / N, nor lfstat's Qxx (R's quantile type 7)
- equal values (ties) keep a position each and zeros are values; a day without a value (NaN) is left out, n counts the days with a value
- the series in any unit: the values of the curve in that unit (m3/s in the documents, cm for stages)
- the interpolation runs on the values divided by a power of two, so a difference of two values near the largest float does not overflow

**Assumptions**

- the values are those of one station over one period: the curve describes that period (the period-of-record curve of Vogel and Fennessey), not a climate
- no independence of the days is needed: the curve is descriptive and has no interval; the median annual curve beside it, whose years are taken as independent, has one (spec duration_curve_annual_median_interval)

**Validation:** none: a nonparametric estimate from the observed series itself; Vogel and Fennessey (1994) compare its sampling properties, not its agreement with observations

**Notices:** none

**Numerical traps (CMP-6.6)**

- `gap_propagation`: type case values-nan_element, limit constant_series and test_gaps_are_left_out: a day without a value is left out, never a NaN of the curve

**Properties (CMP-6.5)**

- units: homogeneous
- monotonic: `values` increasing, `exceedance_percent` decreasing
- scaling `unit_of_the_series`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (`exceedance_values` e = 1.0)
- limit `plotting_positions`: at its position m / (n + 1) the curve gives the m-th largest value, halfway between two positions their mean
- limit `end_values_held`: before the first position the curve holds the largest value, after the last the smallest (NIST's k = 0 and k >= N)
- limit `constant_series`: a series of equal values (ties) gives that value at every percentage, and a day without a value changes nothing
- limit `exact_rational`: the values equal eq. (3) of Vogel and Fennessey in exact rational arithmetic, on whole numbers, decimal flows with zeros and ties, negative stages, gaps, one and two values and 400 seeded flows
- symmetry `mirror`: the negated series at 100 - p gives the negated value at p: the positions m / (n + 1) are symmetric

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/daily-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: eq. (3) of Vogel and Fennessey (1994), (1 - theta) q(i) + theta q(i+1), in exact rational arithmetic (fractions) (`tests/unit/test_formulas_daily.py (limit exact_rational)`)
- established: numpy.quantile with method='weibull' (NumPy 2.5) at the non-exceedance probability 1 - p / 100 (`tests/unit/test_formulas_daily.py (test_the_values_are_numpys_weibull_quantiles)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); established implementations (CMP-6.3); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="duration_curve_annual_median_interval"></a>
### Median annual flow-duration curve and its confidence interval by order statistics (binomial coverage, the years independent)

`statystyk.duration.annual_median_interval` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
Q_{p,0.5} = \tfrac{1}{2}\bigl(Q_{p,(\lfloor (N+1)/2 \rfloor)} + Q_{p,(\lceil (N+1)/2 \rceil)}\bigr),\quad \bigl[Q_{p,(k)},\ Q_{p,(N+1-k)}\bigr],\quad k = \max\Bigl\{k \ge 1 : 1 - 2\sum_{j=0}^{k-1}\binom{N}{j}\,2^{-N} \ge c\Bigr\}
$$

Plain text: `Q_p(1) <= ... <= Q_p(N) the N annual values of a percentage p in order; their median Q_p,0.5 = Q_p((N + 1) / 2) for N odd, (Q_p(N / 2) + Q_p(N / 2 + 1)) / 2 for N even; per confidence level c the bounds Q_p(k) and Q_p(N + 1 - k) with the largest k >= 1 such that 1 - 2 F(k - 1) >= c, F(j) the sum of C(N, i) 2^-N for i = 0 to j; without such k no bounds`

**Sources**

- Vogel, R.M. and Fennessey, N.M. (1994). Flow-duration curves. I: New interpretation and confidence intervals. Journal of Water Resources Planning and Management 120(4), 485-504 (the authors' copy), pp. 494-497: 'Annual Interpretation of Flow-Duration Curves', the FDC of each of the n years from its own daily flows by Q_p,2 and, per exceedance probability, the median of the n annual values, the median annual FDC (p. 494), the distribution of daily flow in a typical year (p. 496); 'Confidence Intervals for Quantiles of Flow-Duration Curves', the n values Q_p(i) treated as a random sample (p. 496) and their interval, eqs. (10a)-(10b) (p. 497) (open) <https://sites.tufts.edu/richardvogel/files/2019/04/flowDuration1.pdf>
- Helsel, D.R. and Hirsch, R.M. (2002). Statistical Methods in Water Resources. Techniques of Water-Resources Investigations of the U.S. Geological Survey, book 4, chapter A3 (superseded by Techniques and Methods 4-A3, 2020), sect. 3.3.1, pp. 70-72, eqs. 3.2-3.3: the nonparametric interval of the median between the R_l-th observations from each end, R_l = x' + 1 and R_u = n - x', x' the critical value of the binomial distribution with p = 0.5 at alpha/2 (table B5); example 2, 25 arsenic concentrations: 4.8 <= C_0.5 <= 110 at alpha = 0.044 (open) <https://pubs.usgs.gov/twri/twri4a3/twri4a3.pdf>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `annual_values` | $Q_p(i)$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the curve is homogeneous in the unit of the series (its scaling), so any bound tests its arithmetic: a million m3/s exceeds the discharge of every river, and a stage below its gauge's zero or a temperature may be negative, so the same bound holds below 0) | unstated | [1.24, 522.0]: IMGW-PIB, public hydrological data: the half-yearly characteristic flows (polr_Q) of station 150160180 Kłodzko on the Nysa Kłodzka, hydrological years 1971-2015 (1997 absent), the lowest flow NNQ 1.24 m3/s (2015) and the highest WWQ 522 m3/s (2006), between which its daily mean flows lie |
| `confidence_levels` | $c$ | - | real_array | (0.0, 1.0) | unstated | [0.68, 0.95]: Nogat (2026). Decisions of the ecosystem: Intervals beside point estimates, computed by Hydrolog, shown by Obserwator, two-sided and central at each confidence_level asked; Obserwator stores 0.95 and 0.68 |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `distinct_levels` | precondition | the confidence levels are distinct | Nogat (2026). Decisions of the ecosystem: Intervals beside point estimates, computed by Hydrolog, shown by Obserwator, two-sided and central at each confidence_level asked; Obserwator stores 0.95 and 0.68 |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `median` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |
| `lower` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |
| `upper` | m3/s | real_array | (-inf, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- two-sided and central at each confidence level c: the order statistics Q_p(k) and Q_p(N + 1 - k) of the N annual values of a percentage, the k-th from each end, with the largest k >= 1 whose coverage 1 - 2 F(k - 1) is at least c, F the binomial distribution function of N trials with probability 1/2 (the years below the true median): each tail at most (1 - c) / 2 (Helsel and Hirsch 2002, eqs. 3.2-3.3)
- order statistics, distribution-free: the coverage is exact for a continuous distribution of the annual values; not eq. (10) of Vogel and Fennessey (1994, p. 497), whose bounds, the alpha/2 and 1 - alpha/2 quantiles Q_p,2 of the n annual values, bracket the value of one year rather than the median and do not narrow as n grows
- the coverage is compared with c exactly, in integers: a level equal to a coverage takes its pair (c = 0.75 at N = 3: the smallest and the largest value); Helsel and Hirsch (2002, p. 71) take the tail nearest (1 - c) / 2, which may leave the coverage below c
- a level that even k = 1 cannot reach, 1 - 2^(1 - N) < c (fewer than 6 years at c = 0.95, 5 at 0.90, 3 at 0.68), has no bounds: its rows of lower and upper are gaps, and duration_curve gives its interval as not computed with the notice interval_not_computed (too_few_complete_years)
- the median of an odd count is the middle value, of an even count the mean of the two middle values, taken as the sum of their halves so that values near the largest float do not overflow: Q_0.5,2 of Vogel and Fennessey's eq. (3) and numpy.median
- ties: equal annual values keep a rank each; with ties the coverage is at least the binomial one, as P(Q < M) <= 1/2 <= P(Q <= M) at the median M
- gaps: none; the annual values are the curves of the complete hydrological years (annual_duration_curves), and a gap is refused
- the values in any unit: the median and the bounds in that unit (m3/s in the documents, cm for stages)
- every level of one call from one sort of each percentage's values; the rows of lower and upper follow the levels in the order given

**Assumptions**

- the N annual values of a percentage are independent and identically distributed: the years are taken as independent, as Vogel and Fennessey (1994, p. 496) treat the n values Q_p(i) as a random sample; a serial correlation of the years, as in droughts of several years, would lower the coverage below c
- the interval is that of the median annual curve, the curve of a typical year (Vogel and Fennessey 1994, p. 496), not of the period-of-record curve (spec exceedance_values), which has none

**Validation:** none: an interval of an estimator; its coverage, simulated from log-normal annual values at 30 and 60 years, is reported under the formula

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: range case confidence_levels-physical_high_inside: a level just below 1 needs 54 years, so the 10 of the typical point leave its rows gaps and the other level's bounds finite
- `gap_propagation`: type case annual_values-nan_element: a gap is refused; limit too_few_years: a level the years cannot reach leaves gaps in its own rows only
- `many_small_terms`: limit exact_binomial: the binomial tail, a sum of up to N / 2 terms C(N, j) 2^-N, is summed in integers and matches the fractions up to N = 200

**Properties (CMP-6.5)**

- units: homogeneous
- monotonic: `annual_values` increasing
- scaling `unit_of_the_series`: inputs times 2^e (`annual_values` e = 1.0) give outputs times 2^e (`median` e = 1.0, `lower` e = 1.0, `upper` e = 1.0)
- limit `exact_binomial`: the bounds of every N from 1 to 60 years and of twelve from 61 to 200 are the order statistics that the binomial coverage in exact rational arithmetic chooses, at usual levels, at levels equal to a coverage and at the float above each
- limit `fewest_years`: a level has bounds from the fewest years whose smallest and largest values reach it on: 6 at c = 0.95, 5 at 0.90, 3 at 0.68
- limit `too_few_years`: five years reach 0.90 and 0.68 with their smallest and largest values, not 0.95: the rows of that level alone are gaps
- limit `median_of_an_even_count`: the median of an even count is the mean of the two middle values, Q_0.5,2 of Vogel and Fennessey's eq. (3)
- limit `equal_values`: equal annual values (ties) give that value as the median and as both bounds
- limit `one_year`: one year gives its values as the median and no bounds at any level: its only pair, k = 1, covers with probability 0
- symmetry `mirror`: the negated values give the negated median and the negated bounds swapped: the k-th smallest of them is minus the k-th largest
- symmetry `order_of_the_years`: the years in reverse order give the same median and bounds
- symmetry `order_of_the_levels`: the levels in reverse order give the rows of the bounds in reverse order

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/duration-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the coverage P(k <= B <= N - k) of B ~ Bin(N, 1/2) in exact rational arithmetic (fractions) and its pair, the largest k with a coverage of at least c, for every N from 1 to 60 and twelve from 61 to 200 (`tests/unit/test_formulas_duration.py (limit exact_binomial)`)
- established: scipy.stats.quantile_test(x, p=0.5).confidence_interval(c), two-sided (SciPy 1.18), and numpy.median (`tests/unit/test_formulas_duration.py (test_the_interval_is_scipys_quantile_test)`)

**Coverage of its intervals (CMP-6.11)**

- log-normal annual values of three percentages, medians 40, 6 and 1.5 m3/s, sigma of ln 0.6, 0.4 and 0.5, correlation 0.8 between the percentages of a year, the years independent, n = 30, c = 0.95: coverage 0.955 to 0.959 over 3 values, asserted against expected 0.957 within the Monte Carlo error; 10000 samples, seed 20261125, 0 bounds not computed: order statistics: the pair Q(k), Q(N + 1 - k) holds the median of a continuous distribution with exactly the binomial probability 1 - 2 F(k - 1), F of N trials with probability 1/2 (Helsel and Hirsch 2002, sect. 3.3.1), above the level by the discreteness of the ranks
- log-normal annual values of three percentages, medians 40, 6 and 1.5 m3/s, sigma of ln 0.6, 0.4 and 0.5, correlation 0.8 between the percentages of a year, the years independent, n = 30, c = 0.68: coverage 0.796 to 0.797 over 3 values, asserted against expected 0.800 within the Monte Carlo error; 10000 samples, seed 20261125, 0 bounds not computed: order statistics: the pair Q(k), Q(N + 1 - k) holds the median of a continuous distribution with exactly the binomial probability 1 - 2 F(k - 1), F of N trials with probability 1/2 (Helsel and Hirsch 2002, sect. 3.3.1), above the level by the discreteness of the ranks
- log-normal annual values of three percentages, medians 40, 6 and 1.5 m3/s, sigma of ln 0.6, 0.4 and 0.5, correlation 0.8 between the percentages of a year, the years independent, n = 60, c = 0.95: coverage 0.972 to 0.975 over 3 values, asserted against expected 0.973 within the Monte Carlo error; 10000 samples, seed 20261125, 0 bounds not computed: order statistics: the pair Q(k), Q(N + 1 - k) holds the median of a continuous distribution with exactly the binomial probability 1 - 2 F(k - 1), F of N trials with probability 1/2 (Helsel and Hirsch 2002, sect. 3.3.1), above the level by the discreteness of the ranks
- log-normal annual values of three percentages, medians 40, 6 and 1.5 m3/s, sigma of ln 0.6, 0.4 and 0.5, correlation 0.8 between the percentages of a year, the years independent, n = 60, c = 0.68: coverage 0.742 to 0.757 over 3 values, asserted against expected 0.755 within the Monte Carlo error; 10000 samples, seed 20261125, 0 bounds not computed: order statistics: the pair Q(k), Q(N + 1 - k) holds the median of a continuous distribution with exactly the binomial probability 1 - 2 F(k - 1), F of N trials with probability 1/2 (Helsel and Hirsch 2002, sect. 3.3.1), above the level by the discreteness of the ranks

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); established implementations (CMP-6.3); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7); coverage (CMP-6.11).

<a id="circular_mean"></a>
### Mean direction and concentration of times on the circles of their years (Bayliss and Jones)

`statystyk.seasonality.circular_mean` · family `statistic` · formula_version 2 · status **oracle only** · mutation score not measured

$$
\theta_i = \frac{2\pi t_i}{L_i},\quad \bar{x} = \frac{1}{n}\sum_i \cos\theta_i,\quad \bar{y} = \frac{1}{n}\sum_i \sin\theta_i,\quad f = \frac{\operatorname{atan2}(\bar{y}, \bar{x}) \bmod 2\pi}{2\pi},\quad r = \sqrt{\bar{x}^2 + \bar{y}^2}
$$

Plain text: `theta_i = 2 pi t_i / L_i; xbar = sum(cos theta_i) / n, ybar = sum(sin theta_i) / n; f = (atan2(ybar, xbar) mod 2 pi) / (2 pi); r = sqrt(xbar^2 + ybar^2)`

**Sources**

- Bayliss, A.C. and Jones, R.C. (1992). The peaks-over-threshold database at the Institute of Hydrology. Report to MAFF, Institute of Hydrology, Wallingford, March 1992 (published as IH Report No. 121, 1993), section 3.2, pp. 18-19: theta_i = day 2 pi / LENYR - ADJUST with ADJUST = (1/2)(2 pi / 365) for the middle of the day, LENYR 365 or 366; xbar, ybar the means of cos and sin; tan(thetabar) = ybar / xbar with pi or 2 pi added by their signs; MPD = thetabar 365 / (2 pi) + 0.5; section 3.3, p. 21: r = sqrt(xbar^2 + ybar^2), MPD less meaningful when r is close to zero (open) <https://nora.nerc.ac.uk/id/eprint/14407/>
- Robson, A. and Reed, D. (1999). Flood Estimation Handbook, Volume 3: Statistical procedures for flood frequency estimation. Institute of Hydrology, Wallingford, Additional Note 16.1, pp. 177-179: theta = (day no. - 0.5) 2 pi / LENYR, LENYR 365 or 366, the 0.5 for the middle of the day; XFLOOD and YFLOOD the means of cos theta and sin theta; thetabar by their quadrant, r their length; when r is small the direction is less meaningful (open) <https://www.ceh.ac.uk/sites/default/files/2021-11/Flood-Estimation-Handbook-3-Statistical-Procedures-For-Flood-Frequency-Estimation_Alice-Robson_Duncan-Reed.pdf>
- Hall, J. and Blöschl, G. (2018). Spatial patterns and characteristics of flood seasonality in Europe. Hydrology and Earth System Sciences 22, 3883-3901, eqs. 1-5: theta_i = D_i 2 pi / m_i (D_i = 1 on 1 January, m_i 365 or 366); the mean date by the quadrant rules times m / (2 pi), m the mean number of days per year, undefined for xbar = ybar = 0; R = sqrt(xbar^2 + ybar^2) (open) <https://hess.copernicus.org/articles/22/3883/2018/hess-22-3883-2018.pdf>
- Burn, D.H. (1997). Catchment similarity for regional flood frequency analysis using seasonality measures. Journal of Hydrology 202, 212-230, the seasonality measures of flood dates; not opened (author-provided)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `elapsed_days` | $t_i$ | day | real_array | [0.0, inf), test bound high 1000000000.0 (a year in seconds is about 3.2e7: the bound leaves room for times in any unit down to the second) | unstated | [2.5, 336.5]: IMGW-PIB, public hydrological data: the half-year characteristics of discharge at station 150160180 Kłodzko on the Nysa Kłodzka, hydrological years 1971-2015 but 1997, the dates of the 44 annual maxima, the larger of the half-year maxima: days 3 to 337 of their calendar years |
| `year_days` | $L_i$ | day | real_array | (0.0, inf), test bound high 1000000000.0 (a year in seconds is about 3.2e7: the bound leaves room for times in any unit down to the second) | unstated | [365.0, 366.0]: Robson, A. and Reed, D. (1999). Flood Estimation Handbook, Volume 3: Statistical procedures for flood frequency estimation. Institute of Hydrology, Wallingford, Additional Note 16.1: LENYR, 365 or 366 days |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `same_length` | physical | one year length per time | Robson, A. and Reed, D. (1999). Flood Estimation Handbook, Volume 3: Statistical procedures for flood frequency estimation. Institute of Hydrology, Wallingford, Additional Note 16.1, pp. 177-179: theta = (day no. - 0.5) 2 pi / LENYR, LENYR 365 or 366, the 0.5 for the middle of the day; XFLOOD and YFLOOD the means of cos theta and sin theta; thetabar by their quadrant, r their length; when r is small the direction is less meaningful |
| `within_its_year` | physical | 0 <= t_i < L_i: each time lies in its year | Robson, A. and Reed, D. (1999). Flood Estimation Handbook, Volume 3: Statistical procedures for flood frequency estimation. Institute of Hydrology, Wallingford, Additional Note 16.1, pp. 177-179: theta = (day no. - 0.5) 2 pi / LENYR, LENYR 365 or 366, the 0.5 for the middle of the day; XFLOOD and YFLOOD the means of cos theta and sin theta; thetabar by their quadrant, r their length; when r is small the direction is less meaningful |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `mean_fraction` | - | real | [0.0, 1.0] | 4 ulp of the bound |
| `concentration` | - | real | [0.0, 1.0] | 1e-13 |

**Conventions (CMP-2.3)**

- the times and the lengths of their years in one unit of time, days for dates; the angle 2 pi t / L of a time t from the start of its year of L
- for dates t is the day of the year minus a half, the middle of the day, and L 365 or 366 (Bayliss and Jones's ADJUST, FEH's day no. - 0.5); Hall and Blöschl (2018) take the day itself, D 2 pi / m_i
- the mean direction atan2(ybar, xbar) taken into [0, 2 pi): Bayliss and Jones and the FEH add pi or 2 pi to arctan(ybar / xbar) by the signs, the same angle; at xbar = ybar = 0 the direction is undefined (Hall and Blöschl) and the formula gives 0, as scipy.stats.circmean does
- near r = 0 the direction is ill-conditioned: a rounding moves it; read the mean with r (Bayliss and Jones, section 3.3; the FEH)

**Assumptions**

- the times are the dates of independent events, one annual extreme per year; Hall and Blöschl keep the stations where a Rayleigh test rejects uniform dates, which Statystyk does not compute

**Validation:** none: a description of the timing of floods; Bayliss and Jones (1992) and the FEH map it for British rivers, Hall and Blöschl (2018) for Europe

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: atan2 at xbar = ybar = 0 has no direction: limit opposite_times and test_no_direction_gives_a_fraction_in_the_year
- `gap_propagation`: type cases elapsed_days-nan_element and year_days-nan_element: a gap is refused
- `many_small_terms`: test_many_dates_keep_their_sums: 100,000 dates against math.fsum of the cosines and sines

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `time_in_another_unit`: inputs times 2^e (`elapsed_days` e = 1.0, `year_days` e = 1.0) give outputs times 2^e (none)
- limit `one_time`: a single time is its own mean, with r = 1
- limit `opposite_times`: two times half a year apart have no direction: r = 0
- limit `quadrant_rules`: the direction and length equal Bayliss and Jones's arctan with the quadrant rules and their r, of sums by math.fsum
- symmetry `reversed_order`: the times in reverse order give the same concentration

**Reference cases (CMP-6.1)**

None.

**Oracles (CMP-6.2 to CMP-6.4)**

- algorithm: Bayliss and Jones's (1992) and the FEH's arctan(ybar / xbar) with pi or 2 pi added by the signs, and r, of sums by math.fsum (`tests/unit/test_formulas_regime.py (limit quadrant_rules)`)
- established: scipy.stats.circmean of the angles (SciPy 1.18) (`tests/unit/test_formulas_regime.py (test_the_mean_direction_is_scipys)`)

**Tests by class (CMP §6):** oracles (CMP-6.2); established implementations (CMP-6.3); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="harmonic_fit"></a>
### Least squares fit of the mean and the harmonics of the annual cycle

`statystyk.harmonics.harmonic_fit` · family `statistic` · formula_version 2 · status **oracle only** · mutation score not measured

$$
x(t) = A_0 + \sum_{k=1}^{K}\left(a_k \cos\frac{2\pi k t}{P} + b_k \sin\frac{2\pi k t}{P}\right),\quad C_k = \sqrt{a_k^2 + b_k^2},\quad d_k = \frac{(\operatorname{atan2}(b_k, a_k) \bmod 2\pi)\,P}{2\pi k} + 1
$$

Plain text: `x(t) = A0 + sum_k (a_k cos(2 pi k t / P) + b_k sin(2 pi k t / P)), k = 1 ... K, by least squares with t = day - 1; C_k = sqrt(a_k^2 + b_k^2); phase day = (atan2(b_k, a_k) mod 2 pi) P / (2 pi k) + 1; share_k = R2(1..k) - R2(1..k-1) of the nested fits`

**Sources**

- Wilks, D.S. (2011). Statistical Methods in the Atmospheric Sciences, 3rd ed. Academic Press, Oxford, section 9.4: the harmonic functions of a periodic series, their amplitude, phase and share of the variance, fitted by regression; not opened (author-provided)
- Feichtinger, H.G., Gröchenig, K. and Strohmer, T. (1995). Efficient numerical methods in non-uniform sampling theory. Numerische Mathematik 69, 423-440, section 4, Propositions 1 and 2, pp. 429-430: a trigonometric polynomial of degree M on a period of 1 sampled with a largest gap delta < 1/(2M) (on the circle) is determined by its samples; with each weighted by half the distance between its neighbours the condition number is at most ((1 + 2 delta M) / (1 - 2 delta M))^2; for larger gaps no estimate is known (after Gröchenig 1992, Math. Comp. 59, 181-194) (open) <http://www.math.ucdavis.edu/~strohmer/papers/1995/fgs0195.ps.gz>
- Draper, N.R. and Smith, H. (1998). Applied Regression Analysis, 3rd ed. Wiley, New York, section 6.1: the extra sum of squares of terms added to a fitted model, which never increases the residual sum of squares; not opened (author-provided)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `day_of_year` | $d$ | day | real_array | [1.0, 366.0] | unstated | [1.0, 366.0]: IMGW-PIB, hydrologia_info_ogolne.txt of the public hydrological data, the hydrological year from 1 November to 31 October: days 1 to 365, or 366 when it ends in a leap year |
| `values` | $x$ | degC | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (a million in the series' unit: a thousand times the largest water and air temperatures and Polish discharges, and above any river stage in cm) | unstated | [-22.2, 29.3]: IMGW-PIB, synoptic station Warszawa-Okęcie (352200375), daily data 1991-2020 (a fixture of Hydrolog's tests, warszawa_okecie_1991_2020.csv.gz), the daily mean air temperature, -22.2 to 29.3 degC |
| `n_harmonics` | $K$ | - | integer | [1.0, 4.0] | unstated | [1.0, 4.0]: Hydrolog (2026): regime, seasonality, harmonics, Sen's slope and baseflow (docs/decisions/), point 3: harmonics 1 to 4 (default 2: the annual and the half-year one), as the option of series harmonics |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `same_length` | physical | one day per value | Wilks, D.S. (2011). Statistical Methods in the Atmospheric Sciences, 3rd ed. Academic Press, Oxford, section 9.4: the harmonic functions of a periodic series, their amplitude, phase and share of the variance, fitted by regression; not opened |
| `enough_values` | precondition | at least 4 K + 2 values: twice the 2 K + 1 coefficients (Hydrolog's rule) | Hydrolog (2026): regime, seasonality, harmonics, Sen's slope and baseflow (docs/decisions/), point 3: too_few_values |
| `year_covered` | precondition | the longest gap between days with a value, on the circle of the year, is shorter than P / (2 K): the harmonics are resolved | Feichtinger, H.G., Gröchenig, K. and Strohmer, T. (1995). Efficient numerical methods in non-uniform sampling theory. Numerische Mathematik 69, 423-440, section 4, Propositions 1 and 2, pp. 429-430: a trigonometric polynomial of degree M on a period of 1 sampled with a largest gap delta < 1/(2M) (on the circle) is determined by its samples; with each weighted by half the distance between its neighbours the condition number is at most ((1 + 2 delta M) / (1 - 2 delta M))^2; for larger gaps no estimate is known (after Gröchenig 1992, Math. Comp. 59, 181-194) |
| `values_not_all_equal` | precondition | 0 < sum((x - mean)^2) < inf: the values are not all equal and float64 holds their variance, so R2 and the phases exist | Wilks, D.S. (2011). Statistical Methods in the Atmospheric Sciences, 3rd ed. Academic Press, Oxford, section 9.4: the harmonic functions of a periodic series, their amplitude, phase and share of the variance, fitted by regression; not opened |

**Constants**

| Constant | Symbol | Value | Unit | Source |
|---|---|---|---|---|
| `period_days` | $P$ | 1461/4 | day | Hydrolog (2026): regime, seasonality, harmonics, Sen's slope and baseflow (docs/decisions/), point 3: the period P = 365.25 d, the mean year of 1901-2099, in which every fourth year is a leap year (the Julian year) |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `mean` | degC | real | (-inf, inf) | 4 ulp of the bound |
| `amplitudes` | degC | real_array | [0.0, inf) | 4 ulp of the bound |
| `phase_days` | day | real_array | [1.0, 366.25] | 4 ulp of the bound |
| `explained_variances` | - | real_array | [0.0, 1.0] | 1e-12 |
| `r_squared` | - | real | [0.0, 1.0] | 1e-12 |

**Conventions (CMP-2.3)**

- t is the day of the hydrological year minus one (1 November = 0), P = 365.25 days: from 31 October to 1 November the angle moves by 1.25 days after a common year (t = 364) and by 0.25 days after a leap year (t = 365)
- the phase day is the day of the hydrological year whose value the harmonic peaks at: a day's value sits at t = day - 1 and the phase day is t + 1
- a harmonic's share of the variance is the increase of R2 when it joins the least squares fit of the harmonics before it (nested fits, the extra sum of squares of Draper and Smith); for whole years of a value every day the harmonics are orthogonal but for the 365.25 days of P, and the share is Wilks's (n/2) C_k^2 / ((n - 1) s^2) to a few thousandths; Hydrolog 0.8 cut the coefficients of the whole fit instead, which gave negative shares on years with gaps
- R2 = 1 - SSR / SST with SST the sum of squared deviations from the mean of the values
- the values in any unit (degC in the documents): the mean and the amplitudes come in that unit

**Assumptions**

- the annual cycle is periodic with the mean year; a trend or a change of regime over the period is spread over the harmonics
- a harmonic of no amplitude has no phase: its phase day is then noise of the rounding, read it only with its amplitude

**Validation:** none: a description of the mean annual cycle; Wilks (2011) gives no measure of its agreement with observations

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: atan2 of a harmonic without amplitude: the precondition values_not_all_equal refuses a constant series (test_a_constant_series_is_refused); a harmonic missing from the signal keeps a finite phase in range (test_a_missing_harmonic_has_a_finite_phase)
- `unbounded_iteration`: the least squares are LAPACK's divide and conquer singular value decomposition (numpy.linalg.lstsq, delegated), bounded by its own count; the precondition year_covered keeps the design of full rank (test_a_season_of_values_is_refused)
- `gap_propagation`: a NaN day is left out of the fit: type case values-nan_element and test_gaps_are_left_out_of_the_fit
- `many_small_terms`: test_thirty_years_of_temperature_match_the_normal_equations: 10,958 days of Warszawa-Okęcie
- `moment_cancellation`: the fit runs on the deviations from the mean and SST is taken from them, not as E[x^2] - E[x]^2: test_a_large_offset_keeps_the_amplitudes, a signal on top of 1e6, and the pinned example of test_properties_of_annual_cycles, a cycle of 1e-14 on 2.0

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `values_in_another_unit`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (`mean` e = 1.0, `amplitudes` e = 1.0)
- limit `two_harmonics`: an exact signal of two harmonics is recovered: mean 10, amplitudes 5 and 2, days 101 and 31, R2 = 1
- limit `normal_equations`: the mean and the amplitudes equal those of the normal equations of the same design solved in exact fractions
- conservation `shares_add_up_to_r_squared`: the shares of the harmonics add up to R2 of the whole fit

**Reference cases (CMP-6.1)**

None.

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: exact signals of one or two harmonics recovered: their mean, amplitudes, phase days and R2 = 1 (`tests/unit/test_formulas_regime.py (limit two_harmonics)`)
- algorithm: the normal equations of the same design, summed by math.fsum and solved in exact fractions (`tests/unit/test_formulas_regime.py (limit normal_equations, trap many_small_terms)`)

**Tests by class (CMP §6):** oracles (CMP-6.2); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="resultant_vector"></a>
### Resultant vector of directions with magnitudes and its steadiness

`statystyk.directions.resultant_vector` · family `statistic` · formula_version 1 · status **oracle only** · mutation score not measured

$$
\bar{e} = \frac{1}{n}\sum_i m_i \sin\theta_i,\quad \bar{v} = \frac{1}{n}\sum_i m_i \cos\theta_i,\quad \theta_R = \operatorname{atan2}(\bar{e}, \bar{v}) \bmod 360^\circ,\quad V = \sqrt{\bar{e}^2 + \bar{v}^2},\quad \bar{m} = \frac{1}{n}\sum_i m_i,\quad s = \frac{V}{\bar{m}}
$$

Plain text: `e = sum(m_i sin theta_i) / n, v = sum(m_i cos theta_i) / n; theta_R = atan2(e, v) mod 360; V = sqrt(e^2 + v^2); mbar = sum(m_i) / n; s = V / mbar`

**Sources**

- U.S. EPA (2000). Meteorological Monitoring Guidance for Regulatory Modeling Applications, EPA-454/R-99-005. Office of Air Quality Planning and Standards, Research Triangle Park, NC, section 6.2.2, Vector computations: eqs. 6.2.13 and 6.2.14, Ve = -(1/N) sum u_i sin(theta_i) and Vn = -(1/N) sum u_i cos(theta_i), the components of the flow of a wind given from where it blows; eq. 6.2.15, U_RV = (Ve^2 + Vn^2)^(1/2); eq. 6.2.16, the direction by ArcTan(Ve/Vn) or ATAN2(Ve, Vn), turned by FLOW, 180 degrees; eqs. 6.2.17 and 6.2.18, the unit vectors' components (open) <https://www.epa.gov/sites/default/files/2020-10/documents/mmgrma_0.pdf>
- American Meteorological Society. Glossary of Meteorology, entry persistence, the sense also called constancy or steadiness: with respect to the long-term nature of the wind at a given location, the ratio of the magnitude of the mean wind vector to the average speed of the wind without regard to direction (open) <https://glossary.ametsoc.org/wiki/Persistence>
- WMO (2018). Guide to Climatological Practices, WMO-No. 100, 2018 edition. World Meteorological Organization, Geneva, section 4.3: wind roses; section 4.4.2: the resultant vector from the means of the eastward and northward components, of zero magnitude for opposing directions of equal speed, and the prevailing direction, the modal value, for directions; section 4.5.1: the joint frequency of wind speed and direction as a contingency table (open) <https://library.wmo.int/viewer/60113>
- CF Standard Name Table, version 95. Climate and Forecast (CF) metadata conventions, wind_from_direction and sea_surface_wave_from_direction: 'from_direction' is the direction from which the velocity vector comes; sea_water_velocity_to_direction (alias direction_of_sea_water_velocity): 'to_direction' the direction towards which it is headed; both a bearing in the usual geographical sense, measured positive clockwise from due north (open) <https://cfconventions.org/Data/cf-standard-names/current/build/cf-standard-name-table.html>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `directions` | $theta_i$ | degree | real_array | [0.0, 360.0] | unstated | [0.0, 360.0]: CF Standard Name Table, version 95. Climate and Forecast (CF) metadata conventions, wind_from_direction and sea_surface_wave_from_direction: 'from_direction' is the direction from which the velocity vector comes; sea_water_velocity_to_direction (alias direction_of_sea_water_velocity): 'to_direction' the direction towards which it is headed; both a bearing in the usual geographical sense, measured positive clockwise from due north |
| `magnitudes` | $m_i$ | m/s | real_array | [0.0, inf), test bound high 10000.0 (no wind, current or wave on Earth reaches 10,000 m/s: the bound leaves room for magnitudes in any unit of speed) | unstated | [0.0, 33.0]: Met Office. Beaufort wind force scale, the table of the scale: force 0, calm, below 1 knot, to force 12, hurricane, 64 knots or 33 m/s and more |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `same_length` | physical | one magnitude per direction | U.S. EPA (2000). Meteorological Monitoring Guidance for Regulatory Modeling Applications, EPA-454/R-99-005. Office of Air Quality Planning and Standards, Research Triangle Park, NC, section 6.2.2, Vector computations: eqs. 6.2.13 and 6.2.14, Ve = -(1/N) sum u_i sin(theta_i) and Vn = -(1/N) sum u_i cos(theta_i), the components of the flow of a wind given from where it blows; eq. 6.2.15, U_RV = (Ve^2 + Vn^2)^(1/2); eq. 6.2.16, the direction by ArcTan(Ve/Vn) or ATAN2(Ve, Vn), turned by FLOW, 180 degrees; eqs. 6.2.17 and 6.2.18, the unit vectors' components |
| `some_magnitude` | precondition | some magnitude above 0: the mean magnitude divides the steadiness | American Meteorological Society. Glossary of Meteorology, entry persistence, the sense also called constancy or steadiness: with respect to the long-term nature of the wind at a given location, the ratio of the magnitude of the mean wind vector to the average speed of the wind without regard to direction |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `mean_east` | m/s | real | (-inf, inf) | 4 ulp of the bound |
| `mean_north` | m/s | real | (-inf, inf) | 4 ulp of the bound |
| `resultant_direction` | degree | real | [0.0, 360.0) | 4 ulp of the bound |
| `resultant_magnitude` | m/s | real | [0.0, inf) | 4 ulp of the bound |
| `mean_magnitude` | m/s | real | (0.0, inf) | 4 ulp of the bound |
| `steadiness` | - | real | [0.0, 1.0] | 1e-13 |

**Conventions (CMP-2.3)**

- bearings in degrees clockwise from north, 0 to 360, 360 north as 0; the components are those of vectors that point to the directions as given, so the resultant direction is in their convention, from or to (CF): for winds given from where they blow it is where the mean wind blows from
- EPA's eqs. 6.2.13 and 6.2.14 have the opposite sign: the components of where a wind given from its origin blows to (u and v), which eq. 6.2.16 turns back by 180 degrees (FLOW); without the signs atan2 needs no turn, and the direction, length and steadiness are the same
- the direction atan2(e, v) taken into [0, 360); at e = v = 0 it has none and the formula gives 0, as scipy.stats.circmean does
- near V = 0 the direction is ill-conditioned: a rounding moves it; read it with the steadiness
- the unit vector mean of EPA's eqs. 6.2.17 and 6.2.18 is this formula with every magnitude 1

**Assumptions**

- the vectors are samples of equal weight: a regular series, one value per interval

**Validation:** none: a description of a series of vectors; EPA (2000) prescribes it for the hourly winds of regulatory monitoring, WMO-No. 100 for climate summaries

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: atan2 at e = v = 0 has no direction: limit opposite_vectors and test_cancelling_vectors_point_north
- `gap_propagation`: type cases directions-nan_element and magnitudes-nan_element: a gap is refused
- `many_small_terms`: test_many_vectors_keep_their_sums: 100,000 vectors against math.fsum of the components

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `magnitudes_in_another_unit`: inputs times 2^e (`magnitudes` e = 1.0) give outputs times 2^e (`mean_east` e = 1.0, `mean_north` e = 1.0, `resultant_magnitude` e = 1.0, `mean_magnitude` e = 1.0)
- limit `one_vector`: a single vector is its own mean, with a steadiness of 1
- limit `opposite_vectors`: two equal vectors in opposite directions cancel: V = 0 and s = 0 (WMO-No. 100, section 4.4.2)
- limit `exact_sums`: the components, length and direction are those of EPA's eqs. 6.2.13 to 6.2.16, the signs of the components aside, with sums by math.fsum
- symmetry `reversed_order`: the vectors in reverse order give the same steadiness

**Reference cases (CMP-6.1)**

None.

**Oracles (CMP-6.2 to CMP-6.4)**

- algorithm: EPA's (2000) eqs. 6.2.13 to 6.2.16 with sums by math.fsum (`tests/unit/test_formulas_directions.py (limit exact_sums)`)
- established: scipy.stats.circmean of the unit vectors' angles (SciPy 1.18) (`tests/unit/test_formulas_directions.py (test_the_unit_vector_direction_is_scipys)`)

**Tests by class (CMP §6):** oracles (CMP-6.2); established implementations (CMP-6.3); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="sample_standard_deviation"></a>
### Standard deviation of a sample, with the divisor n - 1

`statystyk.aggregates.sample_standard_deviation` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
s = \sqrt{\frac{\sum_i (x_i - \bar{x})^2}{n - 1}},\quad \bar{x} = \frac{1}{n}\sum_i x_i
$$

Plain text: `s = sqrt(sum((x - mean)**2) / (n - 1)) with mean = sum(x) / n`

**Sources**

- NIST/SEMATECH (2012). e-Handbook of Statistical Methods, National Institute of Standards and Technology, sect. 1.3.5.6, Measures of Scale: the standard deviation s = sqrt(sum((Y - mean)**2) / (N - 1)) (open) <https://www.itl.nist.gov/div898/handbook/eda/section3/eda356.htm>
- NIST Statistical Reference Datasets, Univariate Summary Statistics: NumAcc1 to NumAcc4 (Simon and Lesage 1989), certified values, sample standard deviation (denom. = n-1), exact (open) <https://www.itl.nist.gov/div898/strd/univ/homepage.html>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [4.93, 96.0]: IMGW-PIB, public hydrological data: codz_2010_01..12.csv, station 150160180 Kłodzko (Nysa Kłodzka), the daily discharges of the hydrological year 2010, 4.93 to 96.0 m3/s (tests/oracles/characteristic/imgw_150160180_codz_2010.csv) |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n >= 2 | NIST/SEMATECH (2012). e-Handbook of Statistical Methods, National Institute of Standards and Technology, sect. 1.3.5.6: the divisor N - 1 needs two values |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `std` | m3/s | real | [0.0, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the divisor n - 1 (NIST sect. 1.3.5.6; numpy.std with ddof=1)
- the sample in any unit; the standard deviation in its unit
- the deviations from the mean, centred twice, on the sample divided by a power of two; never the sums of powers E[x**2] - E[x]**2

**Assumptions**

None stated.

**Validation:** none: the definition of a sample statistic

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: limit equal_values: the square root at a variance of 0 is exactly 0
- `gap_propagation`: type case values-nan_element: a gap is refused
- `many_small_terms`: reference cases nist_strd_numacc2 to nist_strd_numacc4: 1001 values against the certified s
- `moment_cancellation`: reference case nist_strd_numacc4: a mean of 1e7 with s = 0.1; limit exact_rational: a mean of 1e9 with a spread of 0.03

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_sample`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (`std` e = 1.0)
- limit `exact_rational`: the standard deviation of the definition in exact rational arithmetic
- limit `equal_values`: equal values have no spread
- symmetry `mirror`: the negated sample has the same standard deviation

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/characteristic-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the variance in exact rational arithmetic (fractions) (`tests/unit/test_formulas_characteristic.py (limit exact_rational)`)
- established: numpy.std with ddof=1 (`tests/unit/test_formulas_characteristic.py (test_the_estimators_are_numpys_and_scipys)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); established implementations (CMP-6.3); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="coefficient_of_variation"></a>
### Coefficient of variation of a sample of a quantity with a true zero

`statystyk.aggregates.coefficient_of_variation` · family `statistic` · formula_version 1 · status **oracle only** · mutation score not measured

$$
C_v = \frac{s}{\bar{x}},\quad s = \sqrt{\frac{\sum_i (x_i - \bar{x})^2}{n - 1}},\quad \bar{x} = \frac{1}{n}\sum_i x_i
$$

Plain text: `Cv = s / mean with s = sqrt(sum((x - mean)**2) / (n - 1)) and mean = sum(x) / n`

**Sources**

- NIST, Dataplot Reference Manual, vol. 2, Let Subcommands: COEFFICIENT OF VARIATION, cv = s / mean; 'should typically only be used for data measured on a ratio scale'; 'if the mean value is near zero, the coefficient of variation is sensitive to small changes in the mean' (open) <https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/coefvari.htm>
- NIST/SEMATECH (2012). e-Handbook of Statistical Methods, National Institute of Standards and Technology, sect. 1.3.5.6, Measures of Scale: the standard deviation s = sqrt(sum((Y - mean)**2) / (N - 1)) (open) <https://www.itl.nist.gov/div898/handbook/eda/section3/eda356.htm>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_i$ | m3/s | real_array | [0.0, inf), test bound high 1000000.0 (a million m3/s exceeds the discharge of every river; the formula is homogeneous (its scaling), so the bound tests its arithmetic) | unstated | [4.93, 96.0]: IMGW-PIB, public hydrological data: codz_2010_01..12.csv, station 150160180 Kłodzko (Nysa Kłodzka), the daily discharges of the hydrological year 2010, 4.93 to 96.0 m3/s (tests/oracles/characteristic/imgw_150160180_codz_2010.csv) |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n >= 2 | NIST/SEMATECH (2012). e-Handbook of Statistical Methods, National Institute of Standards and Technology, sect. 1.3.5.6: the divisor N - 1 of s needs two values |
| `positive_mean` | precondition | max(x) > 0, so that mean > 0 | NIST, Dataplot Reference Manual, vol. 2, Let Subcommands: COEFFICIENT OF VARIATION, cv = s / mean; 'should typically only be used for data measured on a ratio scale'; 'if the mean value is near zero, the coefficient of variation is sensitive to small changes in the mean' |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `cv` | - | real | [0.0, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- a ratio scale: values not below zero, of a quantity with a true zero such as discharge (Dataplot); the coefficient of a stage above an arbitrary gauge zero or of a temperature in degrees Celsius changes with the datum and is not defined here for values below zero
- the divisor n - 1 of the standard deviation; the coefficient as a ratio
- the deviations from the mean, centred twice, on the sample divided by a power of two

**Assumptions**

None stated.

**Validation:** none: the definition of a sample statistic

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: constraint case positive_mean-violated: the mean 0 of zeros is refused before the division
- `gap_propagation`: type case values-nan_element: a gap is refused
- `moment_cancellation`: limit exact_rational: a mean of 1e9 with a spread of 0.03

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_sample`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (none)
- limit `exact_rational`: the coefficient of the definition in exact rational arithmetic
- limit `one_positive_value`: one positive value among n - 1 zeros has the largest coefficient of n values not below zero, sqrt(n)
- limit `equal_values`: equal positive values have no relative spread

**Reference cases (CMP-6.1)**

None.

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the square of the coefficient in exact rational arithmetic (fractions) (`tests/unit/test_formulas_characteristic.py (limit exact_rational)`)
- established: scipy.stats.variation with ddof=1 (`tests/unit/test_formulas_characteristic.py (test_the_estimators_are_numpys_and_scipys)`)

**Tests by class (CMP §6):** oracles (CMP-6.2); established implementations (CMP-6.3); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="fisher_pearson_skewness"></a>
### Fisher-Pearson coefficient of skewness g1 of a sample

`statystyk.aggregates.fisher_pearson_skewness` · family `statistic` · formula_version 1 · status **oracle only** · mutation score not measured

$$
g_1 = \frac{m_3}{m_2^{3/2}},\quad m_k = \frac{1}{n}\sum_i (x_i - \bar{x})^k
$$

Plain text: `g1 = m3 / m2**1.5 with m_k = sum((x - mean)**k) / n`

**Sources**

- NIST/SEMATECH (2012). e-Handbook of Statistical Methods, National Institute of Standards and Technology, sect. 1.3.5.11, Measures of Skewness and Kurtosis: the Fisher-Pearson coefficient of skewness g1 = sum((Y - mean)**3) / N / s**3, s with the divisor N (open) <https://www.itl.nist.gov/div898/handbook/eda/section3/eda35b.htm>
- Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17, 261-272, scipy.stats.skew with bias=True, its default: the Fisher-Pearson coefficient g1 = m3 / m2**1.5 (open) <https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.skew.html>

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `values` | $x_i$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [4.93, 96.0]: IMGW-PIB, public hydrological data: codz_2010_01..12.csv, station 150160180 Kłodzko (Nysa Kłodzka), the daily discharges of the hydrological year 2010, 4.93 to 96.0 m3/s (tests/oracles/characteristic/imgw_150160180_codz_2010.csv) |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n >= 2 | NIST/SEMATECH (2012). e-Handbook of Statistical Methods, National Institute of Standards and Technology, sect. 1.3.5.11: a sample of one value has no s |
| `values_not_all_equal` | precondition | min(x) < max(x) | NIST/SEMATECH (2012). e-Handbook of Statistical Methods, National Institute of Standards and Technology, sect. 1.3.5.11: g1 divides by s**3, 0 for equal values |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `skewness` | - | real | (-inf, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- the Fisher-Pearson coefficient g1 of NIST sect. 1.3.5.11, the moments with the divisor n (scipy.stats.skew with bias=True), not the adjusted G1 = sqrt(n (n - 1)) / (n - 2) g1 of flood frequency analysis (Bulletin 17B)
- the sample in any unit; the skewness without one
- the deviations from the mean, centred twice, on the sample divided by a power of two

**Assumptions**

None stated.

**Validation:** none: the definition of a sample statistic

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: constraint case values_not_all_equal-violated: m2 = 0 of equal values is refused before the division by m2**1.5
- `gap_propagation`: type case values-nan_element: a gap is refused
- `moment_cancellation`: limit exact_rational: a mean of 1e9 with a spread of 0.03

**Properties (CMP-6.5)**

- units: homogeneous
- scaling `unit_of_the_sample`: inputs times 2^e (`values` e = 1.0) give outputs times 2^e (none)
- limit `exact_rational`: the skewness of the definition in exact rational arithmetic
- limit `symmetric_sample`: a sample symmetric about its mean has no skewness
- limit `one_positive_value`: one value apart from n - 1 equal ones has the largest skewness of n values, (n - 2) / sqrt(n - 1)
- symmetry `mirror`: the negated sample has the negated skewness

**Reference cases (CMP-6.1)**

None.

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the skewness in exact rational arithmetic (fractions) (`tests/unit/test_formulas_characteristic.py (limit exact_rational)`)
- established: scipy.stats.skew with bias=True (`tests/unit/test_formulas_characteristic.py (test_the_estimators_are_numpys_and_scipys)`)

**Tests by class (CMP §6):** oracles (CMP-6.2); established implementations (CMP-6.3); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

<a id="mean_interval_half_width"></a>
### Half-width of the Student t confidence interval of a mean of yearly means

`statystyk.aggregates.mean_interval_half_width` · family `statistic` · formula_version 1 · status **referenced** · mutation score not measured

$$
h = t_{1 - \alpha/2,\,k - 1}\,\frac{s}{\sqrt{k}},\quad \alpha = 1 - c,\quad s = \sqrt{\frac{\sum_j (m_j - \bar{m})^2}{k - 1}}
$$

Plain text: `h = t(1 - alpha/2, k - 1) s / sqrt(k) with alpha = 1 - c and s = sqrt(sum((m - mean(m))**2) / (k - 1)) of the k yearly means m`

**Sources**

- NIST/SEMATECH (2012). e-Handbook of Statistical Methods, National Institute of Standards and Technology, sect. 1.3.5.2, Confidence Limits for the Mean: mean +- t(1 - alpha/2, N - 1) s / sqrt(N); the example of ZARR13.DAT (open) <https://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm>
- Student (1908). The probable error of a mean. Biometrika 6(1), 1-25, the distribution of the deviation of a sample's mean in units of its standard deviation (author-provided)
- Hydrolog (2026): exact small-sample p-values and intervals on independent values, docs/decisions/0049-exact-small-sample-p-values-and-intervals-of-independent-values.md, decision 5: the interval on the means of the month in the separate years (open)

**Variables**

| Variable | Symbol | Unit | Kind | Physical range | Applicability | Typical range |
|---|---|---|---|---|---|---|
| `yearly_means` | $m_j$ | m3/s | real_array | (-inf, inf), test bound low -1000000.0 and high 1000000.0 (the formulas are homogeneous in the unit of the sample (their scalings), so any bound tests their arithmetic: a million m3/s exceeds the discharge of every river, and a stage may lie below its gauge's zero, so the same bound holds below 0) | unstated | [4.93, 96.0]: IMGW-PIB, public hydrological data: codz_2010_01..12.csv, station 150160180 Kłodzko (Nysa Kłodzka), the daily discharges of the hydrological year 2010, 4.93 to 96.0 m3/s (tests/oracles/characteristic/imgw_150160180_codz_2010.csv) |
| `confidence_level` | $c$ | - | real | (0.0, 1.0) | unstated | [0.9, 0.95]: Hydrolog, catalog command aggregate monthly, src/hydrolog/catalog/groups/stats.py: confidence_level 0.95 by default, 0.9 in its example |

**Constraints**

| Constraint | Class | Condition | Source |
|---|---|---|---|
| `enough_values` | precondition | n >= 2 | NIST/SEMATECH (2012). e-Handbook of Statistical Methods, National Institute of Standards and Technology, sect. 1.3.5.2: N - 1 degrees of freedom need two values |

**Outputs**

| Output | Unit | Kind | Physical range | Boundary tolerance |
|---|---|---|---|---|
| `half_width` | m3/s | real | [0.0, inf) | 4 ulp of the bound |

**Conventions (CMP-2.3)**

- two-sided, the upper quantile of the tail (1 - c) / 2 by scipy.stats.t.isf, the tail kept exact up to the largest level below 1
- s with the divisor k - 1, of the yearly means centred twice on their values divided by a power of two
- the interval of the long-term mean of a month is its mean of all values +- h (calculate_monthly_statistics), not clipped at zero

**Assumptions**

- the yearly means of a month are independent and about normal; its daily values are not independent

**Validation:** none: an interval estimate; the coverage holds for independent, about normal yearly means (Student 1908)

**Notices:** none

**Numerical traps (CMP-6.6)**

- `singular_at_bound`: test_a_level_next_to_one_has_a_finite_half_width: the quantile grows without bound as c nears 1; at the largest float below 1 the tail 1 - c is exact and the half-width finite
- `gap_propagation`: type case yearly_means-nan_element: a gap is refused
- `moment_cancellation`: limit exact_rational: yearly means of 1e9 with a spread of 0.003

**Properties (CMP-6.5)**

- units: homogeneous
- monotonic: `confidence_level` increasing
- scaling `unit_of_the_sample`: inputs times 2^e (`yearly_means` e = 1.0) give outputs times 2^e (`half_width` e = 1.0)
- limit `exact_rational`: three means, two degrees of freedom: the closed-form quantile and the variance in exact rational arithmetic
- limit `closed_forms`: one and four degrees of freedom: the quantiles tan(pi c / 2) and the trigonometric form of Hill (1970)
- limit `equal_means`: equal yearly means give an interval of no width
- symmetry `mirror`: the negated means have the same half-width

**Reference cases (CMP-6.1)**

- `tests/fixtures/formulas/characteristic-cases.json`

**Oracles (CMP-6.2 to CMP-6.4)**

- exact: the closed-form quantile of two degrees of freedom and the variance in exact rational arithmetic (fractions) (`tests/unit/test_formulas_characteristic.py (limit exact_rational)`)
- algorithm: the closed-form quantiles of one and four degrees of freedom against scipy's inversion of the incomplete beta function (`tests/unit/test_formulas_characteristic.py (limit closed_forms)`)

**Tests by class (CMP §6):** reference cases (CMP-6.1); oracles (CMP-6.2); generated ranges and types (CMP-6.5); properties (CMP-6.5); numerical traps (CMP-6.6); statistical procedures (CMP-6.7).

## Tier B

| Formula | Function | Definition | Constants | Convention | Source |
|---|---|---|---|---|---|
| `trend_decision` | `statystyk.stationarity.mann_kendall_test` | trend_detected is p < alpha; trend_direction is increasing for S > 0 and decreasing for S < 0 when a trend is detected, else none; Sen's interval is given from ten values and is null below them or when a rank falls outside the slopes | – | a two-sided test at the caller's alpha, the interval at 1 - alpha; the times must increase strictly (one value a time step) | Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, eqs. 16.1 to 16.4, pp. 209-211: S, Var(S) corrected for ties, Z with a continuity correction of one; section 16.4.1 and table A18: the exact probabilities of S below n = 10 |
| `trend_times` | `statystyk.operations.series_trend` | the times of the values: their years (years, year_column) or, without them, the steps 0, 1, 2 … of the series; a missing value is left out and keeps its step | – | Sen's slope per year with years, per step without them | Gilbert, R.O. (1987). Statistical Methods for Environmental Pollution Monitoring. Van Nostrand Reinhold, New York, section 16.5, eqs. 16.8 and 16.9, p. 218: the N' slopes (x_i' - x_i) / (i' - i) of the pairs of data i' > i of different times (several values of one time give no slope among themselves), their median; Example 16.5, p. 219 |
| `homogeneity_split` | `statystyk.homogeneity.homogeneity_tests` | the first part is the first n // 2 values, or the values of the years before split_year; the second part the rest | – | split_year and Pettitt's change_point_year name the year of the first value of the second part | Hydrolog (2026): homogeneity tests of annual maxima, decisions 2 and 5 |
| `homogeneity_parts` | `statystyk.homogeneity.homogeneity_tests` | each part of the split, before and after, has the years of its first and last value, its number of values n, their arithmetic mean and their median | – | the median of an even number of values is the mean of the two middle ones (numpy's median); the years are null without years | Hydrolog (2026): the parts of the homogeneity tests and the short months of a winter, decision 1 |
| `pettitt_smallest_p_value` | `statystyk.homogeneity.smallest_pettitt_p_value` | the p-value of spec pettitt at the largest K of n values, the whole part of n^2 / 4: the first half of the values all below the second | – | Pettitt's test rejects at alpha only if this p-value is below alpha: from 11 values at 0.05 and from 16 at 0.01; ties make the largest K smaller, which is not counted | Pohlert, T. trend: Non-Parametric Trend Tests and Change-Point Detection, R package version 1.1.10, CRAN, R/pettitt.test.R and its help page: U_k = 2 sum_{i<=k} r_i - k (n + 1) of the ranks, U* = max \|U_k\|, the change point where \|U_k\| is largest, p = min(1, 2 exp(-6 U*^2 / (n^3 + n^2))), 'good for p <= 0.5' (after Verstraeten et al. 2006) |
| `homogeneity_decision` | `statystyk.homogeneity.homogeneity_tests` | a test is homogeneous when its p-value is at least alpha; Mann-Whitney's U is scipy's mannwhitneyu, the Kolmogorov-Smirnov p scipy's ks_2samp without ties or with m n >= 10000, else the spec ks_exact | – | two-sided tests at the caller's alpha | Hydrolog (2026): homogeneity tests of annual maxima, decision 6 |
| `independence_check` | `statystyk.autocorrelation.serial_correlation` | the lag_one_correlation of the series less the change its test found, given where it is above its upper limit: for series trend less Sen's line, for series homogeneity less the mean of each part of the series before and after Pettitt's change point | – | a check of the test's assumption: it changes no p-value and no decision; none where the rest is constant or only the rounding of the values | Yue, S., Pilon, P., Phinney, B., Cavadias, G. (2002). The influence of autocorrelation on the ability to detect trend in hydrological series. Hydrological Processes 16, 1807-1829, steps 1 and 2, p. 1822: the series is detrended by Sen's slope and r1 computed from the rest |
| `duration_curve_days` | `statystyk.duration.duration_curve` | the days the curve and the classes take: every day with a value, or only those of one calendar month (month); their count n_values, minimum, maximum, mean and median, the curve at CURVE_PERCENTS and the table at exceedances_percent (spec exceedance_values), and the hydrological years (1 November - 31 October, named after the year of their end) of those days: first_year, last_year and period_years | – | the total-period curve of all the days of the record (Searcy 1959, p. 3; WMO-No. 1029, sect. 6.1); a day whose value is NaN or not finite has no value and is left out, not filled; a month's curve takes that calendar month of every year; the dates increase strictly, one value a day | Searcy, J.K. (1959). Flow-duration curves. Manual of Hydrology, Part 2, Low-flow techniques. U.S. Geological Survey Water-Supply Paper 1542-A, p. 3: the total-period method, the days of each class cumulated from the highest class; figs. 4-5 (form 9-217c), p. 9: the days equal to or greater than a class limit and less than the next |
| `duration_classes` | `statystyk.duration.duration_curve` | classes of equal width w, [k w, (k + 1) w) from the multiple of w at or below the smallest value to the class of the largest, or bin_count classes of equal steps of log10 between the smallest positive and the largest value, whose end edges are those values and which count the positive values only; a value v is in the class with lower <= v < upper, the highest class also holding its upper edge; per class from the highest down: its days, their share of the days counted [%], the days of the class and every higher one (including higher) and of the class and every lower one (including lower), and its days by hydrological month, November to October; the modal class has the most days, the lowest one of equal counts | – | the days counted from the highest class down, a class holding the days equal to or greater than its lower limit and less than the next (Searcy 1959, figs. 4-5); the edges of equal widths are computed in decimal arithmetic on the shortest decimal forms of the values and the width, so a value written on a class bound starts its class (0.3 with the width 0.1 is in [0.3, 0.4)); the edges are the floats nearest those bounds | Searcy, J.K. (1959). Flow-duration curves. Manual of Hydrology, Part 2, Low-flow techniques. U.S. Geological Survey Water-Supply Paper 1542-A, p. 3: the total-period method, the days of each class cumulated from the highest class; figs. 4-5 (form 9-217c), p. 9: the days equal to or greater than a class limit and less than the next |
| `annual_duration_curves` | `statystyk.duration.duration_curve` | the curve of each complete hydrological year at CURVE_PERCENTS (spec exceedance_values) from the days of that year, or with month from the days of that calendar month in it; a year is complete when each of its days (365 or 366, or those of the month) has a value; per percentage the median of the curves of the complete years, annual_median_values, and its intervals at each confidence level asked (spec duration_curve_annual_median_interval) | – | the annual flow-duration curves of Vogel and Fennessey (1994, p. 494), one per year from its own daily values, here per hydrological year (1 November - 31 October); a year with a day without a value (its date absent, its value NaN or not finite) is left out, not filled; a leap year counts its 366 days, where Vogel and Fennessey count 365 a year; with month the days of that month in the hydrological year, those of November and December in the calendar year before its name; without a complete year annual_median_values is null and every interval not computed | Vogel, R.M. and Fennessey, N.M. (1994). Flow-duration curves. I: New interpretation and confidence intervals. Journal of Water Resources Planning and Management 120(4), 485-504 (the authors' copy), pp. 494-497: 'Annual Interpretation of Flow-Duration Curves', the FDC of each of the n years from its own daily flows by Q_p,2 and, per exceedance probability, the median of the n annual values, the median annual FDC (p. 494), the distribution of daily flow in a typical year (p. 496); 'Confidence Intervals for Quantiles of Flow-Duration Curves', the n values Q_p(i) treated as a random sample (p. 496) and their interval, eqs. (10a)-(10b) (p. 497) |
| `threshold_runs` | `statystyk.events.threshold_runs` | the runs of consecutive days flagged beyond a threshold; two runs parted by fewer than max_gap_days days (without a value or not beyond) merge into one, with the days between them; runs shorter than min_duration_days, counted with the days merged in, are dropped; each run is the positions of its first and last day, inclusive, in time order | – | the pooling of the inter-event time method: runs pool when the gap is less than t_min = max_gap_days days (WMO-No. 1029, p. 72; lfstat's pool_it, 'inter-event time is less than tmin'), where Fleig et al. (2006) write tau_i <= t_c in their formula against 'less than' in their text; max_gap_days 4 pools gaps of 1 to 3 days, as the program NIŻÓWKA pools low flows parted by 3 days (Tokarczyk 2010, p. 34) and Tomaszewski (2012, pp. 68-69) breaks of at most 3 days; the duration of a pooled run includes the gap, the full drought duration of Fleig et al. (2006, eq. 1) and lfstat's duration, while WMO-No. 1029 (eq. 8.1(a)), NIŻÓWKA (Tokarczyk 2010, p. 34) and Tomaszewski (2012, fig. 14) add the durations of the runs without the gap (the real duration, days_beyond of threshold_events); the minimum duration applies to the full duration after pooling (Fleig et al. apply d_min to the real one); 0 pools nothing | WMO (2008). Manual on Low-flow Estimation and Prediction, WMO-No. 1029, Operational Hydrology Report No. 50 (Gustard, A. and Demuth, S., eds.), sect. 8.2, pp. 71-72: a deficit starts when the flow goes below the threshold and ends as soon as it returns above it, with its duration, volume, minimum flow and time of occurrence; the IT method pools deficits that occur less than t_min days apart, d_pool = d_i + d_i+1 and v_pool = v_i + v_i+1 (eqs. 8.1) |
| `threshold_events` | `statystyk.events.threshold_events` | the series laid on the calendar of its days; a day is beyond the threshold when its value is >= threshold (above) or < threshold (below); the events are the threshold_runs of those days; per event its first and last day, duration in calendar days (the days merged in included), days beyond, days without a value, peak (the largest value above, the smallest below, dated by its first day), the hydrological year of its first day and whether the day before (after) it has no value; per hydrological year with a value its days beyond, events starting in it, days with a value and calendar days (365 or 366); the totals of the period | – | a day at the threshold is beyond it above it and not below it; a day whose date is absent or whose value is NaN or not finite has no value and is never beyond; an event counts in the hydrological year (1 November - 31 October, named after the year of its end) in which it starts; the dates increase strictly | WMO (2008). Manual on Low-flow Estimation and Prediction, WMO-No. 1029, Operational Hydrology Report No. 50 (Gustard, A. and Demuth, S., eds.), sect. 8.2, pp. 71-72: a deficit starts when the flow goes below the threshold and ends as soon as it returns above it, with its duration, volume, minimum flow and time of occurrence; the IT method pools deficits that occur less than t_min days apart, d_pool = d_i + d_i+1 and v_pool = v_i + v_i+1 (eqs. 8.1) |
| `circular_mean_of_dates` | `statystyk.seasonality.circular_mean_date` | The time of each date, its day of the calendar year (1 = 1 January) minus a half, and the length of its year, 365 or 366 days; their circular_mean; the mean day 365.25 f + 0.5 and its MM-DD in the common year 2001 | mean_year_days = 1461/4 day (Hall, J. and Blöschl, G. (2018). Spatial patterns and characteristics of flood seasonality in Europe. Hydrology and Earth System Sciences 22, 3883-3901, eq. 2: m, the mean number of days per year, taken as 365.25, the mean of 1901-2099; Bayliss and Jones (1992, p. 19) take 365) | leap years by the Gregorian rule; the direction back to a day on the mean year of 365.25 days (Hall and Blöschl's m; Bayliss and Jones take 365, up to a quarter of a day earlier at the end of the year); the date of the mean day rounded by Python's round (a half to the even day), a day beyond 365 on 31 December; dates of leap years alone from 1 March to 31 August come back one day later (1 March 2024 as 03-02), as their day of a year of 366 days is read in the common year | Bayliss, A.C. and Jones, R.C. (1992). The peaks-over-threshold database at the Institute of Hydrology. Report to MAFF, Institute of Hydrology, Wallingford, March 1992 (published as IH Report No. 121, 1993), section 3.2, pp. 18-19: theta_i = day 2 pi / LENYR - ADJUST with ADJUST = (1/2)(2 pi / 365) for the middle of the day, LENYR 365 or 366; xbar, ybar the means of cos and sin; tan(thetabar) = ybar / xbar with pi or 2 pi added by their signs; MPD = thetabar 365 / (2 pi) + 0.5; section 3.3, p. 21: r = sqrt(xbar^2 + ybar^2), MPD less meaningful when r is close to zero |
| `extremes_of_half_years` | `statystyk.seasonality.half_year_extremes` | IMGW-PIB's annual maximum, the larger of the half-year maxima (the winter one when they are equal), or minimum, the smaller of the minima, with the date of that half-year's extreme | – | a year without both half-years has no extreme; one whose extreme has no date is left out and named | IMGW-PIB, Rocznik Hydrologiczny 2022 and hydrologia_info_ogolne.txt of the public data, the winter half-year 1 November to 30 April, the summer one 1 May to 31 October; the hydrological year named after the year of its end; no characteristic for a period with a break in the observations |
| `seasonality_of_extremes` | `statystyk.seasonality.extreme_seasonality` | The circular mean date and concentration of the dated annual extremes and their shares in the winter (November to April) and the summer (May to October) half-year | – | IMGW-PIB's half-years by the calendar month of each date | IMGW-PIB, Rocznik Hydrologiczny 2022 and hydrologia_info_ogolne.txt of the public data, the winter half-year 1 November to 30 April, the summer one 1 May to 31 October; the hydrological year named after the year of its end; no characteristic for a period with a break in the observations |
| `annual_cycle_of_a_daily_series` | `statystyk.harmonics.annual_cycle` | The day of the hydrological year of each date (1 = 1 November); the harmonic_fit of every day of the period, the mean annual cycle, and of each hydrological year with at least 300 days with a value that meet its preconditions | min_year_values = 300 day (Hydrolog (2026): regime, seasonality, harmonics, Sen's slope and baseflow (docs/decisions/), point 3: each hydrological year with at least 300 values has a fit of its own) | a hydrological year runs from November to October and is named after the year of its end (IMGW-PIB); a year whose values the fit refuses (all equal, or a gap too long for the harmonics) has no fit of its own | Hydrolog (2026): regime, seasonality, harmonics, Sen's slope and baseflow (docs/decisions/), point 3: the result of series harmonics |
| `direction_sectors` | `statystyk.directions.sector_indices` | The sector i of a bearing theta among n equal sectors of width w = 360 / n centred on i w: theta in [i w - w / 2, i w + w / 2) around the circle; with 2 n theta = 720 q + r, 0 <= r < 720, i = (q + [r >= 360]) mod n | – | sector 0 centred on north; a sector closed on its anticlockwise edge and open on its clockwise one; 360 is north, as 0 | WMO (2018). Guide to Climatological Practices, WMO-No. 100, 2018 edition. World Meteorological Organization, Geneva, section 4.3: wind roses; section 4.4.2: the resultant vector from the means of the eastward and northward components, of zero magnitude for opposing directions of equal speed, and the prevailing direction, the modal value, for directions; section 4.5.1: the joint frequency of wind speed and direction as a contingency table |
| `direction_rose` | `statystyk.directions.rose` | The number of pairs of direction and magnitude in each direction sector and magnitude class (statystyk.joint.class_indices), the calms apart, their shares of the pairs counted, the sums per sector and per class and the prevailing sector, the one with the most pairs | – | a magnitude below the calm threshold is a calm whatever its direction; any other pair with a missing value is left out and counted; the shares are fractions of the pairs counted, calms included; a tie of sectors goes to the first; from or to names the result and changes no count | WMO (2018). Guide to Climatological Practices, WMO-No. 100, 2018 edition. World Meteorological Organization, Geneva, section 4.3: wind roses; section 4.4.2: the resultant vector from the means of the eastward and northward components, of zero magnitude for opposing directions of equal speed, and the prevailing direction, the modal value, for directions; section 4.5.1: the joint frequency of wind speed and direction as a contingency table |
| `tens_of_degrees` | `statystyk.directions.tens_in_sectors` | The largest and the smallest number of the directions 10, 20, ..., 360 degrees in a sector, for directions that are all multiples of 10 | – | none when 360 / n is a multiple of 10: every sector then holds as many (16 sectors hold 3 or 2, and north, east, south and west count half as many directions again as the others) | Droppo, J.G. and Napier, B.A. (2008). Wind direction bias in generating wind roses and conducting sector-based air dispersion modeling. Journal of the Air & Waste Management Association 58(7), 913-918, the bias of directions reported in tens of degrees in a rose of 16 sectors |
| `mean_vector_of_a_series` | `statystyk.directions.mean_vector` | The resultant vector of the pairs of a series that have both values and of its calms without a direction, vectors of length 0; unit vectors without magnitudes; a zero vector without direction or steadiness when every magnitude is 0 | – | a calm as in direction_rose, a magnitude below the calm threshold, and a magnitude of 0 at any threshold; a calm with a direction keeps its direction and magnitude, one whose direction is missing or a code is a zero vector, whatever its magnitude below the threshold; any other pair with a missing value is left out and counted; the unit vector mean of EPA's eqs. 6.2.17 and 6.2.18 without magnitudes | U.S. EPA (2000). Meteorological Monitoring Guidance for Regulatory Modeling Applications, EPA-454/R-99-005. Office of Air Quality Planning and Standards, Research Triangle Park, NC, section 6.2.2, Vector computations: eqs. 6.2.13 and 6.2.14, Ve = -(1/N) sum u_i sin(theta_i) and Vn = -(1/N) sum u_i cos(theta_i), the components of the flow of a wind given from where it blows; eq. 6.2.15, U_RV = (Ve^2 + Vn^2)^(1/2); eq. 6.2.16, the direction by ArcTan(Ve/Vn) or ATAN2(Ve, Vn), turned by FLOW, 180 degrees; eqs. 6.2.17 and 6.2.18, the unit vectors' components |
| `magnitude_classes` | `statystyk.joint.class_indices` | The class k of a magnitude x among the strictly increasing bounds b_0 < ... < b_n: b_k <= x < b_(k+1), the last class [b_n, inf) open | – | classes closed below and open above, as a scatter diagram counts; a value below b_0 has no class and is refused, never put in the first | WMO (1998). Guide to Wave Analysis and Forecasting, second edition, WMO-No. 702. World Meteorological Organization, Geneva, section 9.3.3, Plotting the joint distribution of height and period: the joint frequency table or scatter table, data counted into bins of height and period and the totals divided by the grand total; the grand total given with it |
| `joint_frequency` | `statystyk.joint.joint_frequency` | The number of pairs (x, y) in each class of x and class of y, their shares of the pairs counted and the margins | – | a pair with a missing value in either magnitude is left out and counted as missing; the shares are fractions of the pairs counted | WMO (1998). Guide to Wave Analysis and Forecasting, second edition, WMO-No. 702. World Meteorological Organization, Geneva, section 9.3.3, Plotting the joint distribution of height and period: the joint frequency table or scatter table, data counted into bins of height and period and the totals divided by the grand total; the grand total given with it |
| `daily_statistics` | `statystyk.aggregates.calculate_daily_statistics` | The maximum, mean, median, minimum and number of the values of each day of the hydrological year over the years. | – | Days counted from 1 November (TIER_B hydrological_day_of_year): after 28 February a day pools two adjacent calendar dates of leap and common years (day 121: 29 February and 1 March) and day 366 holds leap years only; every value counts, a NaN makes its day's statistics NaN. | IMGW-PIB (2023). Rocznik Hydrologiczny 2022, pp. 5-8: WQ, SQ, NQ the largest, mean and smallest value of a month, of the half-years Zima XI-IV and Lato V-X and of the year Rok XI-X; WWQ, SWQ, SSQ, SNQ, NNQ of a period; 'Wartości ekstremalne opracowane zostały na podstawie wszystkich dostępnych pomiarów i obserwacji' (p. 7) |
| `monthly_statistics` | `statystyk.aggregates.calculate_monthly_statistics` | The maximum, mean, median and minimum of all values of each calendar month; their standard deviation, coefficient of variation and skewness by the specs; the interval of the month's long-term mean, its mean +- the half-width of spec mean_interval_half_width on its yearly means, those of the years with days enough (months_with_a_mean). | – | Calendar months and years; an estimate whose spec refuses the month's values is NaN; the interval is centred on the mean of all values of the month and not clipped. | Hydrolog (2026): exact small-sample p-values and intervals on independent values, docs/decisions/0049-exact-small-sample-p-values-and-intervals-of-independent-values.md, decision 5: the interval on the means of the month in the separate years |
| `months_with_a_mean` | `statystyk.aggregates.months_with_a_mean` | The months of a daily series that have a mean: fewer than 11 days without a value and fewer than 5 in a row. | missing_days = 11 day (WMO (2017). WMO Guidelines on the Calculation of Climate Normals. WMO-No. 1203, Geneva, section 4.4.1 (a) and footnote 4, p. 7: a monthly mean is not calculated when 11 or more daily values are missing or 5 or more consecutive ones); missing_run = 5 day (WMO (2017). WMO Guidelines on the Calculation of Climate Normals. WMO-No. 1203, Geneva, section 4.4.1 (a) and footnote 4, p. 7: a monthly mean is not calculated when 11 or more daily values are missing or 5 or more consecutive ones) | WMO's rule of a monthly mean, as Meteorolog applies it to climate series; a day outside the series counts as missing. It decides only which years the interval of a month's long-term mean counts; every value enters the other statistics of the month. | WMO (2017). WMO Guidelines on the Calculation of Climate Normals. WMO-No. 1203, Geneva, section 4.4.1 (a) and footnote 4, p. 7: a monthly mean is not calculated when 11 or more daily values are missing or 5 or more consecutive ones |
| `half_year_annual_extremes` | `statystyk.half_years.annual_extremes_from_half_years` | The annual maxima (minima) of IMGW-PIB's half-year characteristics: the larger (smaller) of the winter and the summer value of each year that has both. | – | The winter value on a tie, dated from its half-year; a year with one half-year only is left out and named in incomplete_years. | IMGW-PIB, public hydrological data: POLR_publiczne_format.txt (file of 2026-04-29), PLWSKP 13 winter half-year XI-IV, 14 summer half-year V-X, 15 year; PLWSKEX 1 minimum, 2 mean, 3 maximum; a value 99999.999 or NULL is a break in observations |
| `hydrological_year` | `statystyk._hydrological_year.hydrological_year` | The hydrological year of a date: its calendar year, one more for November and December. | first_month = 11 month (IMGW-PIB, public hydrological data: hydrologia_info_ogolne.txt (file of 2020-06-23), 'rok hydrologiczny 2016 to okres od 1.11.2015 r. do 31.10.2016 r.'; 'półrocze zimowe odpowiada okresowi 1.11.2015-30.04.2016, natomiast półrocze letnie - okresowi 1.05.2016-31.10.2016') | IMGW-PIB's year 1 November - 31 October, named after the calendar year in which it ends (2016 = 1.11.2015 - 31.10.2016); ČHMÚ's the same (Hydrologická ročenka České republiky 2010, introduction). | IMGW-PIB, public hydrological data: hydrologia_info_ogolne.txt (file of 2020-06-23), 'rok hydrologiczny 2016 to okres od 1.11.2015 r. do 31.10.2016 r.'; 'półrocze zimowe odpowiada okresowi 1.11.2015-30.04.2016, natomiast półrocze letnie - okresowi 1.05.2016-31.10.2016' |
| `hydrological_day_of_year` | `statystyk._hydrological_year.hydrological_day_of_year` | The day of a date in its hydrological year: the days since 1 November, plus one. | first_month = 11 month (IMGW-PIB, public hydrological data: hydrologia_info_ogolne.txt (file of 2020-06-23), 'rok hydrologiczny 2016 to okres od 1.11.2015 r. do 31.10.2016 r.'; 'półrocze zimowe odpowiada okresowi 1.11.2015-30.04.2016, natomiast półrocze letnie - okresowi 1.05.2016-31.10.2016') | 1 November is day 1 and 29 February day 121; from 1 March a leap year's days are one higher than a common year's (1 March is day 122 or 121, 31 October day 366 or 365): a day number names no calendar date. | IMGW-PIB, public hydrological data: hydrologia_info_ogolne.txt (file of 2020-06-23), 'rok hydrologiczny 2016 to okres od 1.11.2015 r. do 31.10.2016 r.'; 'półrocze zimowe odpowiada okresowi 1.11.2015-30.04.2016, natomiast półrocze letnie - okresowi 1.05.2016-31.10.2016' |
| `days_in_hydrological_year` | `statystyk._hydrological_year.days_in_hydrological_year` | The calendar days of a hydrological year: 366 when its name is a leap year, else 365. | – | A year holds 29 February of the calendar year it is named after; leap years of the Gregorian calendar, a multiple of 4 but not of 100 unless of 400 (2000 leap, 2100 common). | IMGW-PIB, public hydrological data: hydrologia_info_ogolne.txt (file of 2020-06-23), 'rok hydrologiczny 2016 to okres od 1.11.2015 r. do 31.10.2016 r.'; 'półrocze zimowe odpowiada okresowi 1.11.2015-30.04.2016, natomiast półrocze letnie - okresowi 1.05.2016-31.10.2016' |
| `hydrological_year_start` | `statystyk._hydrological_year.hydrological_year_start` | The first day of a hydrological year: 1 November of the calendar year before its name. | first_month = 11 month (IMGW-PIB, public hydrological data: hydrologia_info_ogolne.txt (file of 2020-06-23), 'rok hydrologiczny 2016 to okres od 1.11.2015 r. do 31.10.2016 r.'; 'półrocze zimowe odpowiada okresowi 1.11.2015-30.04.2016, natomiast półrocze letnie - okresowi 1.05.2016-31.10.2016') | The year named after the calendar year in which it ends. | IMGW-PIB, public hydrological data: hydrologia_info_ogolne.txt (file of 2020-06-23), 'rok hydrologiczny 2016 to okres od 1.11.2015 r. do 31.10.2016 r.'; 'półrocze zimowe odpowiada okresowi 1.11.2015-30.04.2016, natomiast półrocze letnie - okresowi 1.05.2016-31.10.2016' |
| `daily_calendar` | `statystyk._hydrological_year.on_daily_calendar` | Every day from the first to the last date of a series, with its value. | – | A day whose date is absent or whose value is NaN has no value (NaN); no value is filled in. | Hydrolog (2026): station analyses for Obserwator, docs/decisions/0029-station-analyses-for-obserwator.md: a day whose date is absent or whose value is empty has no value |
| `record_cut_years` | `statystyk._hydrological_year.record_cut_years` | The hydrological years the ends of a record cut: the year of its first day with a value unless that is 1 November, and the year of its last day with a value unless that is 31 October. | first_month = 11 month (IMGW-PIB, public hydrological data: hydrologia_info_ogolne.txt (file of 2020-06-23), 'rok hydrologiczny 2016 to okres od 1.11.2015 r. do 31.10.2016 r.'; 'półrocze zimowe odpowiada okresowi 1.11.2015-30.04.2016, natomiast półrocze letnie - okresowi 1.05.2016-31.10.2016') | The record is the whole input, whatever years of it are asked for. A cut year has no annual minimum, mean or maximum: the days it lacks are a season, not a chance gap. A year inside the record with days without a value is not cut. | IMGW-PIB, public hydrological data: hydrologia_info_ogolne.txt (file of 2020-06-23), 'rok hydrologiczny 2016 to okres od 1.11.2015 r. do 31.10.2016 r.'; 'półrocze zimowe odpowiada okresowi 1.11.2015-30.04.2016, natomiast półrocze letnie - okresowi 1.05.2016-31.10.2016' |
| `usable_years` | `statystyk._hydrological_year.usable_years` | The hydrological years that have an annual minimum, mean and maximum: a value on at least min_year_days of their days, and not cut by the ends of the record. | min_year_days = 300 day (Statystyk (2026): how complete a year must be to count, points 1 and 2; ECA&D and Gudmundsson et al. (2018, Earth Syst. Sci. Data 10, 787-804, sect. 3.1.3) ask for 350 days, 'very conservative rules which may be relaxed'; WMO-No. 1203, 4.4.1, sets no limit for an extreme) | One limit for the three values. It counts days, wherever in the year the missing ones lie; a limit above the length of a year asks for every day. Tested on 40 complete records with real gaps laid on them: 300 days gave smaller errors of the mean annual minimum and maximum than 330 or 350 days, every day or limits by season. The limit is wider than those in use: 5 or 10 % of missing days (WMO-No. 1029, p. 27), no gap at all in IMGW-PIB's characteristics; KZGW (2017, pp. 6-9) has no rule for a year with missing days. | Statystyk (2026): how complete a year must be to count, points 1 and 2; ECA&D and Gudmundsson et al. (2018, Earth Syst. Sci. Data 10, 787-804, sect. 3.1.3) ask for 350 days, 'very conservative rules which may be relaxed'; WMO-No. 1203, 4.4.1, sets no limit for an extreme |
| `annual_extremes` | `statystyk._hydrological_year.annual_extremes` | The maximum or the minimum of the days with a value of each hydrological year that counts (usable_years), dated by the first day it occurs. | – | A year left out is reported with its days and the extreme of those days; a date given twice counts once. | Statystyk (2026): how complete a year must be to count, points 1 and 2; ECA&D and Gudmundsson et al. (2018, Earth Syst. Sci. Data 10, 787-804, sect. 3.1.3) ask for 350 days, 'very conservative rules which may be relaxed'; WMO-No. 1203, 4.4.1, sets no limit for an extreme |

## Delegated computations (CMP-1.2)

| Computation | Library | Versions | Smoke case | Test |
|---|---|---|---|---|
| kolmogorov_smirnov_test | scipy.stats.kstest (the K-S statistic and p-value of the frequency analysis) | scipy>=1.10 (1.18.1 locked) | three values 0.05, 0.1 and 0.2 against the uniform distribution on [0, 1]: D = 0.8, the largest of i / n - u_i and u_i - (i - 1) / n, and the exact p = 2 (1 - D)^3 = 0.016 of D >= 2/3 | `tests/unit/test_formulas_flood_frequency.py::test_the_delegated_ks_test_gives_the_exact_statistic_and_p` |
| distribution_functions | scipy.stats genextreme, lognorm, pearson3 and weibull_min: cdf (the statistics of the fits and the bootstrap of A²) | scipy>=1.10 (1.18.1 locked) | F(1) of the GEV of c = 0.5, exp(-1/4); F(e) of the log-normal of s = 1, Phi(1); F(1) of Pearson III of skewness 2, 1 - exp(-2); F(1) of the Weibull of shape 2, 1 - exp(-1); loc 0 and scale 1 | `tests/unit/test_formulas_flood_frequency.py::test_the_delegated_distribution_functions_are_the_closed_forms` |
| densities | scipy.stats genextreme, lognorm, pearson3 and weibull_min: pdf and logpdf (the AIC, the densities at the quantiles, the likelihood searched) | scipy>=1.10 (1.18.1 locked) | f(1) of the GEV of c = 0.5, exp(-1/4) / 2; f(e) of the log-normal of s = 1, exp(-3/2) / sqrt(2 pi); f(1) of Pearson III of skewness 2, exp(-2); f(1) of the Weibull of shape 2, 2 exp(-1); loc 0 and scale 1, and ln f | `tests/unit/test_formulas_flood_frequency.py::test_the_delegated_densities_are_the_closed_forms` |
| student_t_quantile | scipy.stats.t.isf | scipy>=1.10 (1.18.1 locked) | the upper quantile of the tail 0.025 with one degree of freedom is tan(0.475 pi) = 12.7062047361747 within 1e-13 relative (spec mean_interval_half_width) | `tests/unit/test_formulas_characteristic.py::test_the_delegated_t_quantile_is_a_known_one` |
| mann_whitney_u | scipy.stats.mannwhitneyu (two-sided, method auto: exact for parts of at most 8 values without ties, else normal with the corrections for ties and continuity) | scipy>=1.10 (1.18.1 locked) | Helsel et al. (2020), Example 5.1: U of the first part 76.5, p = 0.04911 (R's wilcox.test W = 76.5, p = 0.0491099747); the frozen oracle tests/oracles/trend_regime holds R's U and p of three pairs of samples (series homogeneity) | `tests/unit/test_formulas_trend.py::test_the_delegated_mann_whitney_is_helsels_and_rs` |
| ks_two_sample | scipy.stats.ks_2samp (two-sided, method auto: exact for a continuous distribution) | scipy>=1.10 (1.18.1 locked) | three values all below four others: D = 1, p = 2 / C(7, 3) = 0.0571429; seeded samples without ties against the exact count of spec ks_exact (series homogeneity without ties) | `tests/unit/test_formulas_trend.py::test_the_delegated_ks_2samp_is_exact_without_ties` |
| harmonic_least_squares | numpy.linalg.lstsq (LAPACK gelsd) | numpy>=1.24 (2.5.4 locked) | the least squares of an exact signal of two harmonics over five hydrological years recover its mean 10 and amplitudes 5 and 2 within 1e-8 (spec harmonic_fit) | `tests/unit/test_formulas_regime.py::test_the_delegated_least_squares_recover_an_exact_signal` |
