module

public import Common
public import BitcoinMomentum

/-!
# Liu and Tsyvinski (2021) after the sample: calmer prices pay less for the same trades

The rule of `BitcoinMomentum.lean` holds more Bitcoin the better the past week was. When all returns shrink by the same factor, its gain shrinks with
the square of the factor and the money that it moves only with the factor. So there is a swing of prices below which it does not pay its costs. By the
measured averages Bitcoin still swings more than that: what is missing for a profit is certainty.

Returns, swings and fees are in percent.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory BitcoinMomentum

namespace BitcoinMomentumOutcome

variable {Ω Ω' : Type*} [MeasurableSpace Ω] [MeasurableSpace Ω'] {P : Measure Ω} {P' : Measure Ω'}

/-- The weekly swing of the price: the standard deviation of a week's return. -/
noncomputable def swing (W : Weeks P) : ℝ := √Var[W.current; P]

/-- The average size (absolute value) of the change from one week's return to the next, in units of the swing. It depends on the shape of the
returns (on wild weeks and on how weeks follow each other), not on their size. The return of the `previous` week must have a finite mean,
or the integral says nothing. -/
noncomputable def churn (W : Weeks P) (previous : Ω → ℝ) : ℝ := (∫ ω, |W.current ω - previous ω| ∂P) / swing W

/-- What the rule earns per week by its timing when every dollar moved costs `fee`. It holds `base` dollars and `tilt` more per unit of this
week's return, and moves the difference to what it wanted a week ago. As in the study, the price's own effect on the position is left out. -/
noncomputable def profitAfterCosts (W : Weeks P) (previous : Ω → ℝ) (base tilt fee : ℝ) : ℝ :=
  W.timingProfit (fun ω => base + tilt * W.current ω) - fee * ∫ ω, |(base + tilt * W.current ω) - (base + tilt * previous ω)| ∂P

/-- The highest fee per dollar moved that the rule can bear. -/
noncomputable def bearable (slope churn swing : ℝ) : ℝ := slope * swing / churn

theorem swing_pos (W : Weeks P) : 0 < swing W :=
  Real.sqrt_pos.2 ((variance_nonneg _ _).lt_of_ne' W.price_moves)

/-- **The condition between gain and loss.** If good weeks announce better ones, the rule earns more than its costs exactly when prices swing by
more than `fee * churn / slope`. Neither `base` nor `tilt` matters: a larger position does not help. Nothing is assumed about the
distribution of the returns, except that their variance is finite. -/
theorem pays_iff_prices_swing_enough [IsProbabilityMeasure P] (W : Weeks P) (previous : Ω → ℝ) (base fee : ℝ) {tilt : ℝ}
    (positive : 0 < tilt) (momentum : 0 < W.slope) :
    0 < profitAfterCosts W previous base tilt fee ↔ fee * churn W previous / W.slope < swing W := by
  have moves := swing_pos W
  have square : Var[W.current; P] = swing W ^ 2 := (Real.sq_sqrt (variance_nonneg _ _)).symm
  have moved : ∫ ω, |W.current ω - previous ω| ∂P = churn W previous * swing W := (div_mul_cancel₀ _ moves.ne').symm
  have split : tilt * swing W ^ 2 * (W.slope - fee * (churn W previous * swing W) / swing W ^ 2)
      = tilt * swing W * (W.slope * swing W - fee * churn W previous) := by field_simp
  rw [profitAfterCosts, slope_after_costs W base fee positive previous, moved, square, split,
    mul_pos_iff_of_pos_left (mul_pos positive moves), sub_pos, div_lt_iff₀' momentum]

/-- The same market with all returns multiplied by `k`: the same news, but smaller moves if `k < 1`. -/
noncomputable def resized (W : Weeks P) (k : ℝ) (some : k ≠ 0) : Weeks P where
  known := W.known
  known_le := W.known_le
  current := fun ω => k * W.current ω
  next := fun ω => k * W.next ω
  current_known := W.current_known.const_mul k
  current_mem := W.current_mem.const_mul k
  next_mem := W.next_mem.const_mul k
  price_moves := by
    rw [variance_const_mul]
    exact mul_ne_zero (pow_ne_zero 2 some) W.price_moves

theorem resized_slope (W : Weeks P) {k : ℝ} (some : k ≠ 0) : (resized W k some).slope = W.slope := by
  have moves := W.price_moves
  simp only [Weeks.slope, resized, covariance_const_mul_left, covariance_const_mul_right, variance_const_mul]
  field_simp

theorem resized_swing (W : Weeks P) {k : ℝ} (positive : 0 < k) : swing (resized W k positive.ne') = k * swing W := by
  simp only [swing, resized, variance_const_mul]
  rw [Real.sqrt_mul (sq_nonneg k), Real.sqrt_sq positive.le]

theorem resized_churn (W : Weeks P) (previous : Ω → ℝ) {k : ℝ} (positive : 0 < k) :
    churn (resized W k positive.ne') (fun ω => k * previous ω) = churn W previous := by
  have size : ∀ ω, |k * W.current ω - k * previous ω| = k * |W.current ω - previous ω| := fun ω => by
    rw [← mul_sub, abs_mul, abs_of_pos positive]
  rw [churn, resized_swing W positive]
  simp only [resized, size, integral_const_mul]
  exact mul_div_mul_left _ _ positive.ne'

/-- **Calmer prices pay less for the same trades.** Multiply all returns by `k` and change nothing else. The slope stays the same, the gain of
the same rule is multiplied by `k ^ 2` and the money that it moves by `k`. So with the same fee per dollar the rule pays only as long as `k`
times the old swing is above the threshold, and the threshold is above zero whenever the fee and `churn` are. Real markets change more than the
size: `churn` and the fee move too. -/
theorem calmer_prices_pay_less [IsProbabilityMeasure P] (W : Weeks P) (previous : Ω → ℝ) (base fee : ℝ) {tilt k : ℝ} (positive : 0 < tilt)
    (momentum : 0 < W.slope) (size : 0 < k) :
    (resized W k size.ne').slope = W.slope
      ∧ profitAfterCosts (resized W k size.ne') (fun ω => k * previous ω) base tilt fee
        = k ^ 2 * W.timingProfit (fun ω => base + tilt * W.current ω)
          - fee * (k * ∫ ω, |(base + tilt * W.current ω) - (base + tilt * previous ω)| ∂P)
      ∧ (0 < profitAfterCosts (resized W k size.ne') (fun ω => k * previous ω) base tilt fee
        ↔ fee * churn W previous / W.slope < k * swing W) := by
  refine ⟨resized_slope W size.ne', ?_, ?_⟩
  · have gain : Var[(resized W k size.ne').current; P] = k ^ 2 * Var[W.current; P] := variance_const_mul k _ _
    have moved : ∀ ω, |(base + tilt * (resized W k size.ne').current ω) - (base + tilt * (k * previous ω))|
        = k * |(base + tilt * W.current ω) - (base + tilt * previous ω)| := fun ω => by
      have : (base + tilt * (resized W k size.ne').current ω) - (base + tilt * (k * previous ω))
          = k * ((base + tilt * W.current ω) - (base + tilt * previous ω)) := by simp only [resized]; ring
      rw [this, abs_mul, abs_of_pos size]
    rw [profitAfterCosts, slope_is_timing_profit, slope_is_timing_profit, resized_slope, gain]
    simp only [moved, integral_const_mul]
    ring
  · rw [pays_iff_prices_swing_enough _ _ base fee positive (by rwa [resized_slope]), resized_slope, resized_swing W size,
      resized_churn W previous size]

-- measured: weekly_slope.in_sample.estimate
noncomputable def slopeBefore : ℝ := 0.19334
-- measured: weekly_slope.after_sample.estimate
noncomputable def slopeAfter : ℝ := 0.117391
-- measured: weekly_slope.in_sample.details.one_standard_deviation_pct
/-- What a week that is one swing better announces for the next one, in percent, in the sample: the slope times the swing. -/
noncomputable def announcedBefore : ℝ := 3.22212
-- measured: weekly_slope.after_sample.details.one_standard_deviation_pct
noncomputable def announcedAfter : ℝ := 0.984624
-- measured: weekly_slope.in_sample.details.break_even_cost_pct
/-- Fee per dollar moved, in percent, at which nothing was left in the sample. -/
noncomputable def bearableBefore : ℝ := 3.8538
-- measured: weekly_slope.after_sample.details.break_even_cost_pct
noncomputable def bearableAfter : ℝ := 0.972446
-- measured: weekly_slope.after_sample.net.t
noncomputable def tAfterCosts : ℝ := 1.35336
-- measured: weekly_slope.after_sample.net.n
noncomputable def weeksAfter : ℝ := 447
/-- Fee per dollar moved in percent: an assumption of the study, entered in study.toml and not measured. -/
noncomputable def chargedFee : ℝ := 0.375

/-- **What took the most.** Take the measured numbers of both periods as the true ones. The fee that the rule can bear is the product of slope,
swing and 1 / churn, and it fell to a quarter. The later swings alone would have left half of it, the later slope alone 61%, the later
churn alone 83%. -/
theorem calmer_prices_did_more {W : Weeks P} {V : Weeks P'} {previous : Ω → ℝ} {previous' : Ω' → ℝ}
    (slope : W.slope = slopeBefore) (slope' : V.slope = slopeAfter)
    (announced : W.slope * swing W = announcedBefore) (announced' : V.slope * swing V = announcedAfter)
    (able : bearable W.slope (churn W previous) (swing W) = bearableBefore)
    (able' : bearable V.slope (churn V previous') (swing V) = bearableAfter) :
    bearableAfter < 0.26 * bearableBefore
      ∧ bearable W.slope (churn W previous) (swing V) < 0.51 * bearableBefore
      ∧ 0.60 * bearableBefore < bearable V.slope (churn W previous) (swing W)
      ∧ 0.82 * bearableBefore < bearable W.slope (churn V previous') (swing W) := by
  have s : swing W = announcedBefore / slopeBefore := by rw [← announced, slope, mul_div_cancel_left₀ _ (by norm_num [slopeBefore])]
  have s' : swing V = announcedAfter / slopeAfter := by rw [← announced', slope', mul_div_cancel_left₀ _ (by norm_num [slopeAfter])]
  have c : churn W previous = announcedBefore / bearableBefore := by
    rw [← able, bearable, announced, div_div_cancel₀ (by norm_num [announcedBefore])]
  have c' : churn V previous' = announcedAfter / bearableAfter := by
    rw [← able', bearable, announced', div_div_cancel₀ (by norm_num [announcedAfter])]
  rw [s, s', c, c', slope, slope']
  refine ⟨?_, ?_, ?_, ?_⟩ <;>
    norm_num [bearable, slopeBefore, slopeAfter, announcedBefore, announcedAfter, bearableBefore, bearableAfter]

/-- **On the paying side, but not surely.** Take the later numbers as the true ones. Then the rule pays the charged fee, and the swing it needs is
39% of the actual one. But the 447 weeks gave a t-value of only 1.35 after costs. If the profit and its `noise` per week stay as they are, a
t-value of 2 is to be expected only from more than 976 weeks, over eighteen years. -/
theorem pays_on_average_not_surely [IsProbabilityMeasure P] {W : Weeks P} {previous : Ω → ℝ} {base tilt noise n : ℝ} (positive : 0 < tilt)
    (slope : W.slope = slopeAfter) (able : bearable W.slope (churn W previous) (swing W) = bearableAfter) (noisy : 0 < noise)
    (found : Common.expectedT (profitAfterCosts W previous base tilt chargedFee) noise weeksAfter = tAfterCosts) (weeks : 0 ≤ n) :
    0 < profitAfterCosts W previous base tilt chargedFee
      ∧ chargedFee * churn W previous / W.slope < 0.39 * swing W
      ∧ (2 ≤ Common.expectedT (profitAfterCosts W previous base tilt chargedFee) noise n → 976 < n) := by
  have momentum : 0 < W.slope := by rw [slope]; norm_num [slopeAfter]
  have some : churn W previous ≠ 0 := fun zero => by
    rw [zero, bearable, div_zero] at able
    norm_num [bearableAfter] at able
  have total : W.slope * swing W = bearableAfter * churn W previous := by rw [← able, bearable, div_mul_cancel₀ _ some]
  have moves := swing_pos W
  have turns : 0 < churn W previous := by
    refine pos_of_mul_pos_right (a := bearableAfter) ?_ (by norm_num [bearableAfter])
    rw [← total]
    exact mul_pos momentum moves
  have side : chargedFee * churn W previous / W.slope < 0.39 * swing W := by
    rw [div_lt_iff₀ momentum]
    have : 0.39 * swing W * W.slope = 0.39 * bearableAfter * churn W previous := by linear_combination 0.39 * total
    rw [this]
    exact mul_lt_mul_of_pos_right (by norm_num [chargedFee, bearableAfter]) turns
  have pays := (pays_iff_prices_swing_enough W previous base chargedFee positive momentum).2 (by linarith)
  refine ⟨pays, side, fun sure => ?_⟩
  have needed := (Common.observations_needed pays noisy (show 0 < weeksAfter by norm_num [weeksAfter]) weeks two_pos).1 sure
  rw [found] at needed
  exact lt_of_lt_of_le (by norm_num [weeksAfter, tAfterCosts]) needed

/-- The assumptions can hold together, for the numbers of either period and any others: the price goes up or down by `s`, each half of the time,
the next return is `b` times this one, and the previous one was `1 - c` times it. -/
example {b s c : ℝ} (moves : 0 < s) (turns : 0 ≤ c) :
    ∃ (P : Measure ℝ) (_ : IsProbabilityMeasure P) (W : Weeks P) (previous : ℝ → ℝ), W.slope = b ∧ swing W = s ∧ churn W previous = c := by
  let P : Measure ℝ := (1 / 2 : ENNReal) • Measure.dirac (-1) + (1 / 2 : ENNReal) • Measure.dirac 1
  have probability : IsProbabilityMeasure P := ⟨by simp [P, ENNReal.inv_two_add_inv_two]⟩
  have average (f : ℝ → ℝ) : ∫ x, f x ∂P = (f (-1) + f 1) / 2 := by
    have finite (a : ℝ) : Integrable f ((1 / 2 : ENNReal) • Measure.dirac a) := (integrable_dirac (by simp)).smul_measure (by simp)
    rw [integral_add_measure (finite _) (finite _)]
    simp
    ring
  have mem (k : ℝ) : MemLp (fun x : ℝ => k * x) 2 P := by
    refine MemLp.const_mul (MemLp.of_bound (f := fun x : ℝ => x) measurable_id.aestronglyMeasurable 1 ?_) k
    simp [P, ae_dirac_eq]
  have variance : Var[fun x : ℝ => s * x; P] = s ^ 2 := by
    rw [variance_eq_integral (mem s).aemeasurable, average, average]
    ring
  let W : Weeks P :=
    { known := inferInstance, known_le := le_rfl, current := fun x => s * x, next := fun x => b * (s * x),
      current_known := (measurable_id.const_mul s).stronglyMeasurable, current_mem := mem s, next_mem := (mem s).const_mul b,
      price_moves := by rw [variance]; positivity }
  have size : swing W = s := by rw [swing, show Var[W.current; P] = s ^ 2 from variance, Real.sqrt_sq moves.le]
  refine ⟨P, probability, W, fun x => (1 - c) * (s * x), ?_, size, ?_⟩
  · rw [Weeks.slope, show cov[W.current, W.next; P] = b * Var[W.current; P] from by
      rw [show W.next = fun x => b * W.current x from rfl, covariance_const_mul_right, covariance_self (mem s).aemeasurable]]
    exact mul_div_cancel_right₀ _ W.price_moves
  · rw [churn, size, average]
    have first : W.current (-1) - (1 - c) * (s * -1) = -(c * s) := by simp only [W]; ring
    have second : W.current 1 - (1 - c) * (s * 1) = c * s := by simp only [W]; ring
    rw [first, second, abs_neg, abs_of_nonneg (mul_nonneg turns moves.le)]
    field_simp
    ring

end BitcoinMomentumOutcome
