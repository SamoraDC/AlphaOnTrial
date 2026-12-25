module

public import Mathlib.MeasureTheory.Function.L2Space

/-!
# Moskowitz, Ooi and Pedersen (2012), equations (6) and (7): what trend following earns

A trend follower holds each market in proportion to its own past return. A relative trader holds it
in proportion to its past return minus the average past return of all markets. The paper compares the
two. Here both expected gains are computed exactly, for any number of markets, and subtracted.
-/

@[expose] public section

open MeasureTheory Finset

namespace TimeSeriesMomentum

variable {Ω Asset : Type*} [MeasurableSpace Ω] [Fintype Asset]

/-- Average over all markets. -/
noncomputable def average (x : Asset → ℝ) : ℝ := (∑ i, x i) / Fintype.card Asset

/-- Variance across markets, the `σ²` of equation (6). -/
noncomputable def dispersion (x : Asset → ℝ) : ℝ := average fun i => (x i - average x) ^ 2

/-- Returns above bills, before and after the day on which a position is taken. Nothing is assumed about
how they are related; only their variances and expected values exist. The expected return of a market is the
same in every month, so that of the past twelve months together is twelve times as large, as in the paper. If expected
returns move around such an average, the movement counts as covariance; real markets may also change the average. -/
structure Markets (P : Measure Ω) (Asset : Type*) [Fintype Asset] where
  mean : Asset → ℝ
  past : Asset → Ω → ℝ
  next : Asset → Ω → ℝ
  past_mem : ∀ i, MemLp (past i) 2 P
  next_mem : ∀ i, MemLp (next i) 2 P
  past_mean : ∀ i, ∫ ω, past i ω ∂P = 12 * mean i
  next_mean : ∀ i, ∫ ω, next i ω ∂P = mean i

namespace Markets

variable {P : Measure Ω} (M : Markets P Asset)

/-- `Ω` of the paper: how the past year of market `i` moves together with the next month of market `j`. -/
noncomputable def covariance (i j : Asset) : ℝ := ∫ ω, (M.past i ω - 12 * M.mean i) * (M.next j ω - M.mean j) ∂P

/-- Gain of the trend follower, who holds `past i / N` of every market. -/
noncomputable def trendGain (ω : Ω) : ℝ := average fun i => M.past i ω * M.next i ω

/-- Gain of the relative trader, who holds `(past i - average) / N` of every market. -/
noncomputable def relativeGain (ω : Ω) : ℝ := average fun i => (M.past i ω - average fun j => M.past j ω) * M.next i ω

/-- Gain of a trend follower who trades only the average of all markets, as if it were a single one. -/
noncomputable def averageMarketGain (ω : Ω) : ℝ := (average fun i => M.past i ω) * average fun i => M.next i ω

end Markets

/-- The two traders differ by the trend in the average of all markets, on every single day. -/
theorem gains_differ {P : Measure Ω} (M : Markets P Asset) (ω : Ω) :
    M.trendGain ω = M.relativeGain ω + M.averageMarketGain ω := by
  simp only [Markets.trendGain, Markets.relativeGain, Markets.averageMarketGain, average, sub_mul, sum_sub_distrib, ← mul_sum]
  ring

variable {P : Measure Ω} [IsProbabilityMeasure P] (M : Markets P Asset)

/-- Expected product of the past of one market and the future of another. -/
theorem expected_product (i j : Asset) :
    ∫ ω, M.past i ω * M.next j ω ∂P = M.covariance i j + 12 * (M.mean i * M.mean j) := by
  have p := (M.past_mem i).integrable one_le_two
  have n := (M.next_mem j).integrable one_le_two
  have pn : Integrable (fun ω => M.past i ω * M.next j ω) P := (M.past_mem i).integrable_mul (M.next_mem j)
  have expand : (fun ω => (M.past i ω - 12 * M.mean i) * (M.next j ω - M.mean j)) = fun ω =>
      M.past i ω * M.next j ω - M.mean j * M.past i ω - (12 * M.mean i) * M.next j ω + 12 * M.mean i * M.mean j := by
    funext ω
    ring
  rw [Markets.covariance, expand, integral_add (by fun_prop) (by fun_prop), integral_sub (by fun_prop) (by fun_prop),
    integral_sub pn (by fun_prop)]
  simp only [integral_const_mul, integral_const, probReal_univ, one_smul, M.past_mean, M.next_mean]
  ring

/-- **Equation (7).** Trend following earns the average covariance of a market with its own past, plus
twelve times the average squared expected return. The second part needs no trend at all. -/
theorem trend_following_earns :
    ∫ ω, M.trendGain ω ∂P = (average fun i => M.covariance i i) + 12 * average fun i => M.mean i ^ 2 := by
  have product (i : Asset) : Integrable (fun ω => M.past i ω * M.next i ω) P := (M.past_mem i).integrable_mul (M.next_mem i)
  simp only [Markets.trendGain, average]
  rw [integral_div, integral_finsetSum _ fun i _ => product i]
  simp only [expected_product, sum_add_distrib, ← mul_sum, sq]
  ring

omit [IsProbabilityMeasure P] in
/-- The same gain as a double sum over all pairs of markets. -/
theorem averageMarketGain_eq : M.averageMarketGain
    = fun ω => (∑ i, ∑ j, M.past i ω * M.next j ω) / (Fintype.card Asset : ℝ) ^ 2 := by
  funext ω
  simp only [Markets.averageMarketGain, average, ← sum_mul_sum]
  ring

/-- Expected gain of trend following on the average of all markets: every past with every future. -/
theorem average_market_earns :
    ∫ ω, M.averageMarketGain ω ∂P
      = (∑ i, ∑ j, M.covariance i j) / (Fintype.card Asset : ℝ) ^ 2 + 12 * average M.mean ^ 2 := by
  have product (i j : Asset) : Integrable (fun ω => M.past i ω * M.next j ω) P := (M.past_mem i).integrable_mul (M.next_mem j)
  rw [averageMarketGain_eq, integral_div, integral_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => product i j]
  simp only [integral_finsetSum _ fun j _ => product _ j, expected_product, sum_add_distrib]
  simp only [average, ← mul_sum, ← sum_mul]
  ring

/-- **Equation (6).** Relative momentum earns the same average covariance, less the trend in the average
of all markets (every past with every future, its own included), plus twelve times the variance of expected returns across markets. -/
theorem relative_momentum_earns [Nonempty Asset] :
    ∫ ω, M.relativeGain ω ∂P = (average fun i => M.covariance i i)
      - (∑ i, ∑ j, M.covariance i j) / (Fintype.card Asset : ℝ) ^ 2 + 12 * dispersion M.mean := by
  have size : (Fintype.card Asset : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  have product (i j : Asset) : Integrable (fun ω => M.past i ω * M.next j ω) P := (M.past_mem i).integrable_mul (M.next_mem j)
  have trend : Integrable M.trendGain P := (integrable_finsetSum _ fun i _ => product i i).div_const _
  have market : Integrable M.averageMarketGain P := by
    rw [averageMarketGain_eq]
    exact (integrable_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => product i j).div_const _
  have split : M.relativeGain = fun ω => M.trendGain ω - M.averageMarketGain ω := by
    funext ω
    rw [gains_differ M ω]
    ring
  have spread : dispersion M.mean = (average fun i => M.mean i ^ 2) - average M.mean ^ 2 := by
    simp only [dispersion, average, sub_sq, sum_add_distrib, sum_sub_distrib, ← sum_mul, ← mul_sum, sum_const, card_univ, nsmul_eq_mul]
    field_simp
    ring
  rw [split, integral_sub trend market, trend_following_earns, average_market_earns, spread]
  ring

/-- **What each market's own past must do.** Where no market has an expected return, trend following earns
something on average exactly when markets, on average, continue their own past year. On a random walk it earns nothing. -/
theorem gain_needs_continuation (no_reward : ∀ i, M.mean i = 0) :
    0 < ∫ ω, M.trendGain ω ∂P ↔ 0 < average fun i => M.covariance i i := by
  rw [trend_following_earns]
  simp [no_reward, average]

end TimeSeriesMomentum
