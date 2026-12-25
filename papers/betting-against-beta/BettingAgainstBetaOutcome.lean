module

public import Common
public import BettingAgainstBeta

/-!
# Frazzini and Pedersen (2014) after the sample: the bet must buy more than it sells, and it pays costs on both sides

The model of the paper has no costs. Here a trader who is too small to move prices pays them. The investors of the model still trade free of cost, so
the theorems do not say how costs would change the expected returns themselves.

* `without_borrowing_it_loses`: dollar for dollar, calm stocks are expected to earn less than wild ones, even before costs. The gain needs
  unequal sides: the calm side is made larger with borrowed money and the wild side smaller, so that both move as much as the market.
* `the_hurdle`: this does not raise gain and cost alike. The gain grows with the difference between the dollars bought and sold,
  `1 / β_L - 1 / β_H`, the cost with their sum. If the borrowing limits are worth no more than the interest gap
  plus the cost of a dollar of positions, no two betas are far enough apart.
* `the_cost_decides`: with the positions of the paper and the gain since April 2012, the two measured costs lie on the two sides of the hurdle.
* `forty_years`: why the small gain that is left at the lower cost is not a proven gain.

The monthly cost of a dollar of positions is taken as given, not explained. It is the turnover times the cost of a dollar traded, and it is high
because the factor holds many shares of the smallest companies. A fee for borrowing shares is not included.
-/

@[expose] public section

open Common MeasureTheory BettingAgainstBeta

namespace BettingAgainstBetaOutcome

variable {Ω Investor Security : Type*} [MeasurableSpace Ω] [Fintype Investor] [Fintype Security] {P : Measure Ω}
  {S : Securities P Security} {low high : Security → ℝ}

/-- **With equal dollars on both sides, so that nothing is borrowed, the bet loses.** In every equilibrium of the model, whether limits bind or not, a
dollar in low-beta stocks is expected to earn less than a dollar in high-beta stocks. Limits that bind take `ψ` off the return per unit of beta
(`security_market_line`), but they cannot reverse its sign. -/
theorem without_borrowing_it_loses [IsProbabilityMeasure P] (E : Equilibrium S Investor) (low_priced : S.cost low ≠ 0)
    (high_priced : S.cost high ≠ 0) (spread : E.beta low < E.beta high) :
    ∫ ω, S.ret low ω ∂P < ∫ ω, S.ret high ω ∂P := by
  obtain ⟨calm, slope, -⟩ := E.security_market_line low_priced
  rw [calm, E.expected_ret high_priced]
  linarith [mul_lt_mul_of_pos_right spread slope]

/-- The factor after costs. It holds `1 / β_L` dollars of low-beta stocks and is short `1 / β_H` dollars of high-beta stocks. A dollar of positions
costs `cost` per period, on average over all of them; the difference between the two sides is borrowed, at `gap` above the riskless rate. -/
noncomputable def netBab (E : Equilibrium S Investor) (low high : Security → ℝ) (cost gap : ℝ) (ω : Ω) : ℝ :=
  E.bab low high ω - cost * (1 / E.beta low + 1 / E.beta high) - gap * (1 / E.beta low - 1 / E.beta high)

theorem mean_netBab [IsProbabilityMeasure P] (E : Equilibrium S Investor) (cost gap : ℝ) :
    ∫ ω, netBab E low high cost gap ω ∂P
      = ∫ ω, E.bab low high ω ∂P - cost * (1 / E.beta low + 1 / E.beta high) - gap * (1 / E.beta low - 1 / E.beta high) := by
  have ret (x) : Integrable (S.ret x) P := (((S.payout_mem x).integrable one_le_two).div_const _).sub (integrable_const _)
  have bab : Integrable (E.bab low high) P :=
    (((ret low).sub (integrable_const _)).div_const _).sub (((ret high).sub (integrable_const _)).div_const _)
  simp only [netBab]
  rw [integral_sub (f := fun ω => E.bab low high ω - _) (bab.sub (integrable_const _)) (integrable_const _),
    integral_sub bab (integrable_const _)]
  simp

/-- **The hurdle.** After costs the bet pays exactly when the tightness `ψ` of the borrowing limits exceeds the interest gap by more than the cost of
a dollar of positions times `(β_H + β_L) / (β_H - β_L)`. This factor is above one, and large if the betas are similar. So if
`ψ` is not above the interest gap plus the cost of one dollar, and trading costs anything, the bet loses with any two betas above zero. -/
theorem the_hurdle [IsProbabilityMeasure P] (E : Equilibrium S Investor) (low_priced : S.cost low ≠ 0) (high_priced : S.cost high ≠ 0)
    (low_pos : 0 < E.beta low) (spread : E.beta low < E.beta high) (cost gap : ℝ) :
    (0 < ∫ ω, netBab E low high cost gap ω ∂P
        ↔ gap + cost * ((E.beta high + E.beta low) / (E.beta high - E.beta low)) < E.tightness)
      ∧ (0 < cost → E.tightness ≤ gap + cost → ∫ ω, netBab E low high cost gap ω ∂P < 0) := by
  have high_pos := low_pos.trans spread
  have apart : 0 < E.beta high - E.beta low := sub_pos.mpr spread
  have size : 0 < (E.beta high - E.beta low) / (E.beta low * E.beta high) := div_pos apart (mul_pos low_pos high_pos)
  have mean : ∫ ω, netBab E low high cost gap ω ∂P = (E.beta high - E.beta low) / (E.beta low * E.beta high)
      * (E.tightness - (gap + cost * ((E.beta high + E.beta low) / (E.beta high - E.beta low)))) := by
    rw [mean_netBab, E.expected_bab low_priced high_priced low_pos high_pos]
    have := apart.ne'
    field_simp
    ring
  rw [mean]
  refine ⟨by rw [mul_pos_iff_of_pos_left size, sub_pos], fun costly small => mul_neg_of_pos_of_neg size ?_⟩
  have above : 1 < (E.beta high + E.beta low) / (E.beta high - E.beta low) := by
    rw [one_lt_div apart]
    linarith
  linarith [mul_lt_mul_of_pos_left above costly]

-- measured: factor.after_sample.estimate
/-- Gain before costs since April 2012, percent per month. -/
noncomputable def gain : ℝ := 0.498123
-- measured: net_returns[Bet = As in the paper; Cost measured in = 1968 to 2017][Trading cost %]
/-- Average cost of trading the factor from 1968 to 2017, percent per month (Novy-Marx and Velikov). -/
noncomputable def oldCost : ℝ := 0.6
-- measured: net_returns[Bet = As in the paper; Cost measured in = 2008 to 2017][Trading cost %]
/-- The same for the last ten of these years. -/
noncomputable def newCost : ℝ := 0.26
/-- Dollars bought and dollars sold short, on average in the paper (p. 9). They are not among our results, and
the file of the factor does not show them for the later years. -/
noncomputable def bought : ℝ := 1.4
noncomputable def sold : ℝ := 0.7
/-- What banks paid above the Treasury, percent per month: 0.587 points a year (Table B6 of the paper). -/
noncomputable def interest : ℝ := 0.587 / 12

/-- **The cost decides.** Take a market of the model in which the factor has the positions of the paper and is expected to earn what it earned since
April 2012. Then the hurdle is the interest gap plus three times the cost of a dollar of positions, and with the paper's gap (`interest`) the bet
breaks even when each dollar of positions costs 0.22% per month. The cost of 2008 to 2017 (0.26% on 2.10 dollars) is below that, the one of 1968 to
2017 (0.60%) above it. -/
theorem the_cost_decides [IsProbabilityMeasure P] (E : Equilibrium S Investor)
    (long : E.beta low = 1 / bought) (short : E.beta high = 1 / sold) (earned : ∫ ω, E.bab low high ω ∂P = gain / 100) :
    (E.beta high + E.beta low) / (E.beta high - E.beta low) = 3
      ∧ (∀ cost, 0.221 ≤ cost → ∫ ω, netBab E low high (cost / 100) (interest / 100) ω ∂P < 0)
      ∧ (∀ cost ≤ 0.22, 0 < ∫ ω, netBab E low high (cost / 100) (interest / 100) ω ∂P)
      ∧ newCost / (bought + sold) < 0.22 ∧ 0.221 < oldCost / (bought + sold) := by
  have net (cost : ℝ) : ∫ ω, netBab E low high (cost / 100) (interest / 100) ω ∂P
      = (gain - cost * (bought + sold) - interest * (bought - sold)) / 100 := by
    rw [mean_netBab, earned, long, short, one_div_one_div, one_div_one_div]
    ring
  refine ⟨?_, fun cost much => ?_, fun cost little => ?_, ?_, ?_⟩
  · rw [long, short]; norm_num [bought, sold]
  · rw [net]; norm_num [gain, bought, sold, interest] at *; linarith
  · rw [net]; norm_num [gain, bought, sold, interest] at *; linarith
  · norm_num [newCost, bought, sold]
  · norm_num [oldCost, bought, sold]

section Example

/-- The tightness `ψ` that would produce the measured gain, 0.71% per month. -/
noncomputable def ψ : ℝ := gain / 100 / (bought - sold)

/-- A calm security that gains or loses one, and a wild one that gains or loses two around a higher mean. Both cost 1 today. -/
noncomputable def calmAndWild : Securities coins (Fin 2) where
  payoff := ![![9 + ψ, 9 + ψ, 7 + ψ, 7 + ψ], ![17 + ψ, 17 + ψ, 13 + ψ, 13 + ψ]]
  price := ![1, 1]
  riskless := 0
  payoff_mem _ := MemLp.of_discrete

theorem example_cost (x : Fin 2 → ℝ) : calmAndWild.cost x = x 0 + x 1 := by simp [Securities.cost, calmAndWild]

theorem example_reward (x : Fin 2 → ℝ) : calmAndWild.reward x = (7 + ψ) * x 0 + (14 + ψ) * x 1 := by
  simp [Securities.reward, Securities.payout, Securities.cost, calmAndWild, mean_coins]
  ring

theorem example_covar (x y : Fin 2 → ℝ) : calmAndWild.covar x y = (x 0 + 2 * x 1) * (y 0 + 2 * y 1) := by
  simp [Securities.covar, Securities.payout, ProbabilityTheory.covariance, calmAndWild, mean_coins]
  ring

/-- One investor with five dollars who may not borrow. -/
noncomputable def oneInvestor : Equilibrium calmAndWild (Fin 1) where
  supply := ![3, 2]
  aversion _ := 1
  margin _ := 1
  wealth _ := 5
  holding _ := ![3, 2]
  aversion_pos _ := one_pos
  margin_nonneg _ := zero_le_one
  affordable _ := by simp [example_cost]; norm_num
  best _ x h := by
    have : 0 < ψ := by norm_num [ψ, gain, bought, sold]
    simp [example_cost, Securities.utility, example_reward, example_covar] at h ⊢
    nlinarith [sq_nonneg (x 0 + 2 * x 1 - 7), mul_le_mul_of_nonneg_left h this.le]
  clearing := by simp
  value_pos := by simp [example_cost]; norm_num
  risk_pos := by simp [example_covar]; norm_num

/-- **The assumptions of `the_cost_decides` can hold together.** -/
example : ∃ low high : Fin 2 → ℝ, oneInvestor.beta low = 1 / bought
    ∧ oneInvestor.beta high = 1 / sold ∧ ∫ ω, oneInvestor.bab low high ω ∂coins = gain / 100 := by
  have calm : oneInvestor.beta (Pi.single 0 1) = 1 / bought := by
    have := oneInvestor.beta_mul_cost (x := Pi.single 0 1) (by simp [example_cost])
    simp [example_cost, example_covar, oneInvestor] at this
    simp [oneInvestor, this]
    norm_num [bought]
  have wild : oneInvestor.beta (Pi.single 1 1) = 1 / sold := by
    have := oneInvestor.beta_mul_cost (x := Pi.single 1 1) (by simp [example_cost])
    simp [example_cost, example_covar, oneInvestor] at this
    simp [oneInvestor, this]
    norm_num [sold]
  refine ⟨_, _, calm, wild, ?_⟩
  simp only [Equilibrium.bab, calm, wild]
  simp [mean_coins, Securities.ret, Securities.payout, Securities.cost, calmAndWild]
  norm_num [ψ, gain, bought, sold]

end Example

-- measured: factor.after_sample.n
/-- Months since April 2012. -/
noncomputable def months : ℝ := 175
-- measured: net_returns[Bet = As in the paper; Cost measured in = 2008 to 2017][After the sample t]
noncomputable def t : ℝ := 1.19263

/-- Even at the lower cost, a remaining gain of this size and variation is expected to stand out (t-value of two) only after more than 490 months, 40
years. -/
theorem forty_years {mean σ m : ℝ} (positive : 0 < mean) (noise : 0 < σ) (time : 0 ≤ m) (seen : expectedT mean σ months = t)
    (clear : 2 ≤ expectedT mean σ m) : 490 < m := by
  have := (observations_needed (n := months) positive noise (by norm_num [months]) time (by norm_num : (0 : ℝ) < 2)).1 clear
  rw [seen] at this
  refine lt_of_lt_of_le ?_ this
  norm_num [months, t]

end BettingAgainstBetaOutcome
