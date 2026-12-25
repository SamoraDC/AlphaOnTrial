module

public import Common
public import Mathlib.Probability.Independence.Integration

/-!
# Cont, Kukanov and Stoikov (2014) after the sample: a law that holds and pays nobody

The order flow of ten seconds explains the price change of the same ten seconds. To earn money with it, one would have to know the flow of the next
ten. `forecast_is_law_times_repetition` says how much of the next price change the present flow can forecast: the fit of the law times the repetition
of the flow. It also says how far a real market can be from this product. `an_exact_law_can_forecast_nothing` is the extreme case. The last two
theorems put our measured averages into the conditions under which a follower and a resting order gain.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory

namespace OrderFlowImbalanceOutcome

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}

/-- Correlation. Its square is the R² of the regression of one variable on the other. -/
noncomputable def correlation (x y : Ω → ℝ) (P : Measure Ω) : ℝ := cov[x, y; P] / √(Var[x; P] * Var[y; P])

/-- The slope of the law: the regression of the price change on the flow of the same interval. -/
noncomputable def slope (flow price : Ω → ℝ) (P : Measure Ω) : ℝ := cov[flow, price; P] / Var[flow; P]

/-- What the law leaves unexplained. -/
noncomputable def rest (flow price : Ω → ℝ) (P : Measure Ω) : Ω → ℝ := fun ω => price ω - slope flow price P * flow ω

/-- A covariance is at most the product of the two standard deviations. -/
theorem covariance_sq_le [IsProbabilityMeasure P] {x y : Ω → ℝ} (hx : MemLp x 2 P) (hy : MemLp y 2 P) :
    cov[x, y; P] ^ 2 ≤ Var[x; P] * Var[y; P] := by
  have line : ∀ t : ℝ, 0 ≤ Var[y; P] * (t * t) + (-2 * cov[x, y; P]) * t + Var[x; P] := fun t => by
    have := variance_nonneg (x - fun ω => t * y ω) P
    rw [variance_sub hx (hy.const_mul t), variance_const_mul, covariance_const_mul_right] at this
    linarith
  have := discrim_le_zero line
  rw [discrim] at this
  linarith

theorem covariance_rest [IsProbabilityMeasure P] {x flow price : Ω → ℝ} (hx : MemLp x 2 P) (hf : MemLp flow 2 P) (hp : MemLp price 2 P) :
    cov[x, rest flow price P; P] = cov[x, price; P] - slope flow price P * cov[x, flow; P] := by
  have : rest flow price P = price - fun ω => slope flow price P * flow ω := rfl
  rw [this, covariance_sub_right hx hp (hf.const_mul _), covariance_const_mul_right]

/-- **How much a law of the same ten seconds can forecast.** `now` is the flow that is known, `next` the flow of the following interval and `price`
the price change of that interval. (1) If the present flow predicts nothing of what the law leaves unexplained, then its correlation with the next
price change is the product of two correlations: of the flow with the next flow, and of the law. This holds then and only then.
(2) In any market with finite variances, whether the rest is predicted or not, the correlation differs from this product by at most what the other two
leave open. -/
theorem forecast_is_law_times_repetition [IsProbabilityMeasure P] {now next price : Ω → ℝ} (hn : MemLp now 2 P) (hx : MemLp next 2 P)
    (hp : MemLp price 2 P) (now_varies : 0 < Var[now; P]) (next_varies : 0 < Var[next; P]) (price_varies : 0 < Var[price; P]) :
    (cov[now, rest next price P; P] = 0
        ↔ correlation now price P = correlation now next P * correlation next price P)
      ∧ |correlation now price P - correlation now next P * correlation next price P|
          ≤ √((1 - correlation now next P ^ 2) * (1 - correlation next price P ^ 2)) := by
  -- the correlation that is left once the next flow is known, up to the scale of the two variables
  have gap : correlation now price P - correlation now next P * correlation next price P
      = cov[now, rest next price P; P] / √(Var[now; P] * Var[price; P]) := by
    have a := Real.sqrt_ne_zero'.2 now_varies
    have b := Real.sqrt_ne_zero'.2 next_varies
    have c := Real.sqrt_ne_zero'.2 price_varies
    rw [covariance_rest hn hx hp, correlation, correlation, correlation, slope, Real.sqrt_mul now_varies.le, Real.sqrt_mul now_varies.le,
      Real.sqrt_mul next_varies.le]
    nth_rw 3 [← Real.sq_sqrt next_varies.le]
    field_simp
  refine ⟨?_, ?_⟩
  · rw [← sub_eq_zero (a := correlation now price P), gap, div_eq_zero_iff, or_iff_left (Real.sqrt_pos.2 (mul_pos now_varies price_varies)).ne']
  · -- Cauchy-Schwarz for what the next flow does not explain of the present flow and of the price
    have now_rest : MemLp (rest next now P) 2 P := hn.sub (hx.const_mul _)
    have price_rest : MemLp (rest next price P) 2 P := hp.sub (hx.const_mul _)
    have orthogonal : ∀ {y : Ω → ℝ}, MemLp y 2 P → cov[next, rest next y P; P] = 0 := fun hy => by
      rw [covariance_rest hx hx hy, covariance_self hx.aemeasurable, slope, div_mul_cancel₀ _ next_varies.ne', sub_self]
    have left : ∀ {y : Ω → ℝ}, MemLp y 2 P → ∀ {z : Ω → ℝ}, MemLp z 2 P →
        cov[rest next y P, rest next z P; P] = cov[y, rest next z P; P] := fun {y} hy {z} hz => by
      have hz' : MemLp (rest next z P) 2 P := hz.sub (hx.const_mul _)
      rw [covariance_comm, covariance_rest hz' hx hy, covariance_comm _ next, orthogonal hz, mul_zero, sub_zero, covariance_comm]
    have left_over : ∀ {y : Ω → ℝ}, MemLp y 2 P → Var[rest next y P; P] = Var[y; P] - cov[next, y; P] ^ 2 / Var[next; P] := fun {y} hy => by
      have h2 : MemLp (rest next y P) 2 P := hy.sub (hx.const_mul _)
      rw [← covariance_self h2.aemeasurable, left hy hy, covariance_rest hy hx hy, covariance_self hy.aemeasurable, slope, covariance_comm y next]
      ring
    have bound := covariance_sq_le now_rest price_rest
    rw [left hn hp, left_over hn, left_over hp] at bound
    have square : ∀ {x y : Ω → ℝ}, 0 < Var[x; P] → 0 < Var[y; P] → correlation x y P ^ 2 = cov[x, y; P] ^ 2 / (Var[x; P] * Var[y; P]) :=
      fun vx vy => by rw [correlation, div_pow, Real.sq_sqrt (mul_pos vx vy).le]
    refine Real.abs_le_sqrt ?_
    rw [gap, div_pow, Real.sq_sqrt (mul_pos now_varies price_varies).le, square now_varies next_varies, square next_varies price_varies,
      div_le_iff₀ (mul_pos now_varies price_varies)]
    refine bound.trans_eq ?_
    rw [covariance_comm next now]
    field_simp

-- measured: order_flow.after_sample.estimate
/-- Share of the price changes that the order flow of the same ten seconds explained on Binance, in %. -/
noncomputable def explained : ℝ := 67.7043

/-- A market where the law explains what we measured (there the average of regressions over half-hours). If the flow does not repeat itself, the
present flow forecasts at most the third that the law leaves open. If the present flow predicts nothing of that third, and one flow has a correlation
of at most 0.1 with the next, it forecasts less than 0.7%. -/
theorem the_measured_law_forecasts_little [IsProbabilityMeasure P] {now next price : Ω → ℝ} (hn : MemLp now 2 P) (hx : MemLp next 2 P)
    (hp : MemLp price 2 P) (now_varies : 0 < Var[now; P]) (next_varies : 0 < Var[next; P]) (price_varies : 0 < Var[price; P])
    (law : correlation next price P ^ 2 = explained / 100) :
    (correlation now next P = 0 → correlation now price P ^ 2 ≤ 1 - explained / 100)
      ∧ (cov[now, rest next price P; P] = 0 → |correlation now next P| ≤ 0.1 → correlation now price P ^ 2 < 0.007) := by
  obtain ⟨same, bound⟩ := forecast_is_law_times_repetition hn hx hp now_varies next_varies price_varies
  refine ⟨fun none => ?_, fun unforeseen small => ?_⟩
  · rw [none, law, zero_mul, sub_zero, zero_pow two_ne_zero, sub_zero, one_mul] at bound
    rw [← sq_abs, ← Real.sq_sqrt (show 0 ≤ 1 - explained / 100 by norm_num [explained])]
    exact pow_le_pow_left₀ (abs_nonneg _) bound 2
  · rw [same.1 unforeseen, mul_pow, law, ← sq_abs]
    have : |correlation now next P| ^ 2 ≤ 0.1 ^ 2 := pow_le_pow_left₀ (abs_nonneg _) small 2
    norm_num [explained] at this ⊢
    linarith

/-- If the next flow is balanced on average and independent of the present flow, no rule that trades on the present flow gains anything on average,
even where the law is exact and before any cost. `rule` turns the flow into a position and may have any shape. As always, an average that does not
exist counts as zero in Lean, so this says something about rules and flows whose averages are finite. -/
theorem an_exact_law_can_forecast_nothing {now next : Ω → ℝ} (measurable_now : AEMeasurable now P)
    (measurable_next : AEStronglyMeasurable next P) (no_repetition : now ⟂ᵢ[P] next) (balanced : ∫ ω, next ω ∂P = 0)
    {rule : ℝ → ℝ} (measurable_rule : Measurable rule) (β : ℝ) :
    ∫ ω, rule (now ω) * (β * next ω) ∂P = 0 := by
  have apart : (fun ω => rule (now ω)) ⟂ᵢ[P] next := no_repetition.comp measurable_rule measurable_id
  have product : ∫ ω, rule (now ω) * next ω ∂P = (∫ ω, rule (now ω) ∂P) * ∫ ω, next ω ∂P :=
    apart.integral_fun_mul_eq_mul_integral (measurable_rule.comp_aemeasurable measurable_now).aestronglyMeasurable measurable_next
  have shape : (fun ω => rule (now ω) * (β * next ω)) = fun ω => β * (rule (now ω) * next ω) := by
    funext ω; ring
  rw [shape, integral_const_mul, product, balanced, mul_zero, mul_zero]

-- measured: sides[Who = Follower of a strong imbalance, one minute][Result]
/-- Average gain at mid-prices, one minute after a strong imbalance, in basis points. -/
noncomputable def followed : ℝ := 0.407277
-- measured: sides[Who = Fee of a market order][Result]
noncomputable def marketFee : ℝ := -5

/-- **When following pays.** `position` is what the follower holds: 1 after strong buying, -1 after strong selling, 0 otherwise; every round trip
costs `cost`. The price change is the slope `β` times the flow still to come, plus a rest. (1) Followers gain on average exactly when the slope times
the flow that they caught, plus what they predicted of the rest, is more than their costs. Whether they predict the rest is left open. (2) With two
market fees they lose even if both sources together gave 24 times what we measured for each round trip, at mid-prices. -/
theorem following_does_not_pay {position next rest : Ω → ℝ} {β cost : ℝ} (trades : Integrable position P)
    (caught : Integrable (fun ω => position ω * next ω) P) (other : Integrable (fun ω => position ω * rest ω) P)
    (some_trades : 0 < ∫ ω, |position ω| ∂P) :
    (0 < ∫ ω, (position ω * (β * next ω + rest ω) - cost * |position ω|) ∂P
        ↔ cost * ∫ ω, |position ω| ∂P < β * ∫ ω, position ω * next ω ∂P + ∫ ω, position ω * rest ω ∂P)
      ∧ (β * ∫ ω, position ω * next ω ∂P + ∫ ω, position ω * rest ω ∂P ≤ 24 * followed * ∫ ω, |position ω| ∂P →
          -(2 * marketFee) ≤ cost → ∫ ω, (position ω * (β * next ω + rest ω) - cost * |position ω|) ∂P < 0) := by
  have shape : (fun ω => position ω * (β * next ω + rest ω) - cost * |position ω|)
      = fun ω => (β * (position ω * next ω) + position ω * rest ω) - cost * |position ω| := by
    funext ω; ring
  have both : Integrable (fun ω => β * (position ω * next ω) + position ω * rest ω) P := (caught.const_mul β).add other
  rw [shape, integral_sub both (trades.abs.const_mul cost), integral_add (caught.const_mul β) other,
    integral_const_mul, integral_const_mul, sub_pos, sub_neg]
  refine ⟨Iff.rfl, fun gain fees => gain.trans_lt (mul_lt_mul_of_pos_right (lt_of_lt_of_le ?_ fees) some_trades)⟩
  norm_num [followed, marketFee]

/-- When resting orders pay. Fill `i` has the value `value i`; it earned `earned i` against the mid-price just before it, and later the price
stood `moved i` against it. The fills `withFlow` came from trades in the direction of the last imbalance and have the share `share` of the
value. If the two kinds lose `lossWith` and `lossAgainst` on average, then with a rebate for every fill (a fee is a negative one) the fills
together do not lose exactly when the rebate covers the average of the two losses. -/
theorem resting_pays_iff {Fill : Type*} [Fintype Fill] [DecidableEq Fill] (value earned moved : Fill → ℝ) (withFlow : Finset Fill)
    {rebate lossWith lossAgainst share : ℝ} (some_value : 0 < ∑ i, value i)
    (part : ∑ i ∈ withFlow, value i = share * ∑ i, value i)
    (hit_with : ∑ i ∈ withFlow, value i * (moved i - earned i) = lossWith * ∑ i ∈ withFlow, value i)
    (hit_against : ∑ i ∈ withFlowᶜ, value i * (moved i - earned i) = lossAgainst * ∑ i ∈ withFlowᶜ, value i) :
    0 ≤ ∑ i, value i * (earned i - moved i + rebate) ↔ share * lossWith + (1 - share) * lossAgainst ≤ rebate := by
  have others : ∑ i ∈ withFlowᶜ, value i = (1 - share) * ∑ i, value i := by
    have := Finset.sum_add_sum_compl withFlow value
    linarith
  have total : ∑ i, value i * (earned i - moved i + rebate)
      = (rebate - (share * lossWith + (1 - share) * lossAgainst)) * ∑ i, value i := by
    have parts := Finset.sum_add_sum_compl withFlow fun i => value i * (moved i - earned i)
    have : ∑ i, value i * (earned i - moved i + rebate) = rebate * ∑ i, value i - ∑ i, value i * (moved i - earned i) := by
      rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
      exact Finset.sum_congr rfl fun i _ => by ring
    rw [this, ← parts, hit_with, hit_against, others, part]
    ring
  rw [total, mul_nonneg_iff_of_pos_right some_value, sub_nonneg]

-- measured: sides[Who = … hit by a trade with the last imbalance][Result]
/-- Average result of a resting order that was hit in the direction of the last imbalance, in basis points, before any fee. -/
noncomputable def resultWith : ℝ := -0.771114
-- measured: sides[Who = … hit by a trade against it][Result]
noncomputable def resultAgainst : ℝ := -0.437778
-- measured: sides[Who = … hit by a trade with the last imbalance][Share of value %]
/-- Share of the value that was hit in the direction of the last imbalance, in %. -/
noncomputable def marketShare : ℝ := 55.9865

/-- The highest rebate that Binance paid from January 2024 on, in basis points: not a measurement, the source is in the report. -/
noncomputable def topRebate : ℝ := 0.5

/-- **What a resting order would have needed.** A dealer has any mix of the two kinds of fills, and each kind loses what we measured for it.
(1) Without a rebate above 0.43 basis points the dealer loses, whatever the mix. (2) With the highest rebate the dealer breaks even only if less than
a fifth of these fills, by value, came with the flow: less than half of the share that we measured for the whole market. -/
theorem resting_needs_a_rebate {Fill : Type*} [Fintype Fill] [DecidableEq Fill] (value earned moved : Fill → ℝ) (withFlow : Finset Fill)
    {rebate share : ℝ} (some_value : 0 < ∑ i, value i) (mix : 0 ≤ share) (part : ∑ i ∈ withFlow, value i = share * ∑ i, value i)
    (hit_with : ∑ i ∈ withFlow, value i * (moved i - earned i) = -resultWith * ∑ i ∈ withFlow, value i)
    (hit_against : ∑ i ∈ withFlowᶜ, value i * (moved i - earned i) = -resultAgainst * ∑ i ∈ withFlowᶜ, value i)
    (even : 0 ≤ ∑ i, value i * (earned i - moved i + rebate)) :
    0.43 < rebate ∧ (rebate ≤ topRebate → share < 1 / 5 ∧ 2 * share < marketShare / 100) := by
  have needed := (resting_pays_iff value earned moved withFlow some_value part hit_with hit_against).1 even
  norm_num [resultWith, resultAgainst, topRebate, marketShare] at needed ⊢
  refine ⟨by linarith, fun top => ⟨by linarith, by linarith⟩⟩

/-- The assumptions of the last theorem can hold: ten equal fills, one of them with the flow, and the highest rebate. -/
example : ∃ (value earned moved : Fin 10 → ℝ) (withFlow : Finset (Fin 10)), 0 < ∑ i, value i
    ∧ ∑ i ∈ withFlow, value i = 0.1 * ∑ i, value i
    ∧ ∑ i ∈ withFlow, value i * (moved i - earned i) = -resultWith * ∑ i ∈ withFlow, value i
    ∧ ∑ i ∈ withFlowᶜ, value i * (moved i - earned i) = -resultAgainst * ∑ i ∈ withFlowᶜ, value i
    ∧ 0 ≤ ∑ i, value i * (earned i - moved i + topRebate) := by
  refine ⟨fun _ => 1, fun _ => 0, fun i => if i = 0 then -resultWith else -resultAgainst, {0}, ?_, ?_, ?_, ?_, ?_⟩
  · simp
  · norm_num
  · simp
  · have each : ∀ i ∈ ({0} : Finset (Fin 10))ᶜ, 1 * ((if i = 0 then -resultWith else -resultAgainst) - 0) = -resultAgainst * 1 := fun i hi => by
      have : i ≠ 0 := by simpa using hi
      simp [this]
    rw [Finset.sum_congr rfl each, Finset.mul_sum]
  · norm_num [Fin.sum_univ_succ, resultWith, resultAgainst, topRebate]

end OrderFlowImbalanceOutcome
