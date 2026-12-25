module

public import Mathlib.MeasureTheory.Function.ConditionalExpectation.PullOut
public import Mathlib.Probability.ConditionalExpectation
public import Mathlib.Probability.Moments.Variance

/-!
# Liu and Tsyvinski (2021): the regression, the groups of weeks and who pays

The paper shows the momentum of Bitcoin twice: as the slope of next week's return on this week's (Table 14) and as the gap between the weeks that
follow good and bad weeks (Table 15). Both are the profit of somebody who changes their position with this week's return, in different units. And
because every coin has an owner, that profit is paid by those who hold less after good weeks.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory

namespace BitcoinMomentum

variable {Ω : Type*} [everything : MeasurableSpace Ω]

/-- The returns of Bitcoin in two consecutive weeks. `known` is what investors can know when the
first week ends; its return is part of it, the next return need not be. Both returns have a finite
variance, and the price moves: the first return is not a constant. -/
structure Weeks (P : Measure Ω) where
  known : MeasurableSpace Ω
  known_le : known ≤ everything
  current : Ω → ℝ
  next : Ω → ℝ
  current_known : StronglyMeasurable[known] current
  current_mem : MemLp current 2 P
  next_mem : MemLp next 2 P
  price_moves : Var[current; P] ≠ 0

namespace Weeks

variable {P : Measure Ω} (W : Weeks P)

/-- Table 14: the slope of the regression of next week's return on this week's. -/
noncomputable def slope : ℝ := cov[W.current, W.next; P] / Var[W.current; P]

/-- A position in Bitcoin held over the next week. It uses only what is known, so it cannot look
ahead, and its risk is finite. -/
structure Rule (position : Ω → ℝ) : Prop where
  uses_only_the_known : StronglyMeasurable[W.known] position
  mem : MemLp position 2 P

/-- What the position is expected to earn next week beyond somebody who always holds its average.
This is the gain from choosing the weeks, not from owning Bitcoin. -/
noncomputable def timingProfit (position : Ω → ℝ) : ℝ :=
  ∫ ω, position ω * W.next ω ∂P - (∫ ω, position ω ∂P) * ∫ ω, W.next ω ∂P

/-- Table 15: the average of `x` over a group of weeks. -/
noncomputable def average (_ : Weeks P) (x : Ω → ℝ) (group : Set Ω) : ℝ := (∫ ω in group, x ω ∂P) / P.real group

/-- The forecasting model behind the regression: given everything known, the expected return of
next week is `a + b` times this week's return. This is the strong assumption of the file: nobody knows more than the return
says, and the gain grows evenly with it. The data make the second part doubtful, since most of the gain follows the best weeks. -/
def LinearForecast (a b : ℝ) : Prop := P[W.next | W.known] =ᵐ[P] fun ω => a + b * W.current ω

end Weeks

variable {P : Measure Ω} [IsProbabilityMeasure P] (W : Weeks P)

theorem timingProfit_eq_cov {position : Ω → ℝ} (rule : W.Rule position) :
    W.timingProfit position = cov[position, W.next; P] :=
  (covariance_eq_sub rule.mem W.next_mem).symm

/-- The rule of the regression: `base` dollars and `tilt` more for each unit of this week's return. -/
theorem line_is_rule (base tilt : ℝ) : W.Rule fun ω => base + tilt * W.current ω :=
  ⟨stronglyMeasurable_const.add (W.current_known.const_mul tilt), (memLp_const base).add (W.current_mem.const_mul tilt)⟩

/-- **The slope is a profit.** Whoever holds `base` dollars and adds `tilt` dollars per unit of this
week's return earns, from the timing alone, `tilt` times the slope times the variance. No model
of the forecast is needed, and the base does not matter: with a large one nobody sells short. -/
theorem slope_is_timing_profit (base tilt : ℝ) :
    W.timingProfit (fun ω => base + tilt * W.current ω) = tilt * W.slope * Var[W.current; P] := by
  have integrable : Integrable (fun ω => tilt * W.current ω) P := (W.current_mem.integrable one_le_two).const_mul tilt
  rw [timingProfit_eq_cov W (line_is_rule W base tilt), covariance_const_add_left integrable, covariance_const_mul_left,
    Weeks.slope, mul_assoc, div_mul_cancel₀ _ W.price_moves]

/-- The same rule when every dollar traded costs `fee`. The position changes with the difference between
this week's return and the `previous` one, so the costs can be taken from the slope. This is the number
"after trading costs" of the report. -/
theorem slope_after_costs (base fee : ℝ) {tilt : ℝ} (positive : 0 < tilt) (previous : Ω → ℝ) :
    W.timingProfit (fun ω => base + tilt * W.current ω)
        - fee * ∫ ω, |(base + tilt * W.current ω) - (base + tilt * previous ω)| ∂P
      = tilt * Var[W.current; P] * (W.slope - fee * (∫ ω, |W.current ω - previous ω| ∂P) / Var[W.current; P]) := by
  have traded : ∀ ω, |(base + tilt * W.current ω) - (base + tilt * previous ω)| = tilt * |W.current ω - previous ω| := by
    intro ω
    rw [add_sub_add_left_eq_sub, ← mul_sub, abs_mul, abs_of_pos positive]
  have moves := W.price_moves
  simp only [slope_is_timing_profit, traded, integral_const_mul]
  field_simp

/-- All that next week brings after a group of weeks that investors can recognise, under the forecasting model. -/
theorem total_of_forecast {a b : ℝ} (forecast : W.LinearForecast a b) {group : Set Ω}
    (recognised : MeasurableSet[W.known] group) :
    ∫ ω in group, W.next ω ∂P = a * P.real group + b * ∫ ω in group, W.current ω ∂P := by
  have x := (W.current_mem.integrable one_le_two).integrableOn (s := group)
  rw [← setIntegral_condExp W.known_le (W.next_mem.integrable one_le_two) recognised,
    setIntegral_congr_ae (W.known_le _ recognised) (forecast.mono fun ω h _ => h),
    integral_add (integrable_const a) (x.const_mul b), integral_const_mul, setIntegral_const, smul_eq_mul, mul_comm a]

/-- Under the forecasting model the profit of any rule, not only of a straight line, is `b` times the
covariance of the position with this week's return, whatever else the position depends on. -/
theorem profit_of_forecast {a b : ℝ} (forecast : W.LinearForecast a b) {position : Ω → ℝ} (rule : W.Rule position) :
    W.timingProfit position = b * cov[position, W.current; P] := by
  have p := rule.mem.integrable one_le_two
  have px : Integrable (fun ω => position ω * W.current ω) P := rule.mem.integrable_mul W.current_mem
  have pull := condExp_mul_of_stronglyMeasurable_left rule.uses_only_the_known (rule.mem.integrable_mul W.next_mem)
    (W.next_mem.integrable one_le_two)
  have product : ∫ ω, position ω * W.next ω ∂P = a * ∫ ω, position ω ∂P + b * ∫ ω, position ω * W.current ω ∂P := by
    have step : ∫ ω, position ω * W.next ω ∂P = ∫ ω, (a * position ω + b * (position ω * W.current ω)) ∂P := by
      rw [← integral_condExp W.known_le (f := fun ω => position ω * W.next ω)]
      refine integral_congr_ae ?_
      filter_upwards [pull, forecast] with ω h₁ h₂
      calc _ = position ω * (P[W.next | W.known]) ω := h₁
        _ = _ := by rw [h₂]; ring
    rw [step, integral_add (p.const_mul a) (px.const_mul b), integral_const_mul, integral_const_mul]
  have mean := total_of_forecast W forecast MeasurableSet.univ
  simp only [setIntegral_univ, probReal_univ, mul_one] at mean
  have expand := covariance_eq_sub rule.mem W.current_mem
  simp only [Pi.mul_apply] at expand
  rw [Weeks.timingProfit, product, mean, expand]
  ring

/-- The regression finds the slope of the model. -/
theorem slope_of_forecast {a b : ℝ} (forecast : W.LinearForecast a b) : W.slope = b := by
  have straight : W.Rule W.current := ⟨W.current_known, W.current_mem⟩
  have both := (timingProfit_eq_cov W straight).symm.trans (profit_of_forecast W forecast straight)
  rw [Weeks.slope, both, covariance_self W.current_mem.aemeasurable, mul_div_cancel_right₀ _ W.price_moves]

/-- **The groups show the same number.** Take two groups of weeks that can be recognised when the week ends,
such as the best and the worst fifth. Under the forecasting model the average returns of the weeks that
follow them differ by the slope times the difference between the average returns of the two groups. -/
theorem groups_show_the_slope {a b : ℝ} (forecast : W.LinearForecast a b) {best worst : Set Ω}
    (best_recognised : MeasurableSet[W.known] best) (worst_recognised : MeasurableSet[W.known] worst)
    (best_happens : P best ≠ 0) (worst_happens : P worst ≠ 0) :
    W.average W.next best - W.average W.next worst
      = W.slope * (W.average W.current best - W.average W.current worst) := by
  have size {group : Set Ω} (happens : P group ≠ 0) : P.real group ≠ 0 := by
    simpa [Measure.real, ENNReal.toReal_eq_zero_iff] using happens
  have h₁ := size best_happens
  have h₂ := size worst_happens
  simp only [Weeks.average, slope_of_forecast W forecast, total_of_forecast W forecast best_recognised,
    total_of_forecast W forecast worst_recognised]
  field_simp
  ring

/-- **Who pays.** The investors own all coins between them: next week investor `i` holds the share `share i` of all coins, for whatever reason, and
the shares add up to one. Then the timing profits, as shares of the value of all coins, add up to zero. Under the forecasting model with a positive
slope, whoever tends to hold more after better weeks gains, and whoever tends to hold less, for example because they sell after a rise, loses. -/
theorem who_pays {Investor : Type*} [Fintype Investor] {a b : ℝ} (forecast : W.LinearForecast a b)
    (momentum : 0 < W.slope) (share : Investor → Ω → ℝ) (rules : ∀ i, W.Rule (share i))
    (all_coins : ∀ ω, ∑ i, share i ω = 1) :
    ∑ i, W.timingProfit (share i) = 0
      ∧ (∀ i, 0 < cov[share i, W.current; P] → 0 < W.timingProfit (share i))
      ∧ ∀ i, cov[share i, W.current; P] < 0 → W.timingProfit (share i) < 0 := by
  rw [slope_of_forecast W forecast] at momentum
  refine ⟨?_, fun i buyer => ?_, fun i seller => ?_⟩
  · simp only [fun i => timingProfit_eq_cov W (rules i)]
    rw [← covariance_fun_sum_left (fun i => (rules i).mem) W.next_mem]
    simp only [all_coins, covariance_const_left]
  · rw [profit_of_forecast W forecast (rules i)]
    exact mul_pos momentum buyer
  · rw [profit_of_forecast W forecast (rules i)]
    exact mul_neg_of_pos_of_neg momentum seller

/-- The forecasting model is possible: it holds whenever next week's return is a line in this week's plus
news that has mean zero and is independent of everything known. -/
theorem forecast_of_independent_news (a b : ℝ) {news : Ω → ℝ} (measurable : Measurable news) (integrable : Integrable news P)
    (centred : ∫ ω, news ω ∂P = 0) (independent : Indep (MeasurableSpace.comap news inferInstance) W.known P)
    (model : W.next = fun ω => (a + b * W.current ω) + news ω) : W.LinearForecast a b := by
  have line := line_is_rule W a b
  have surprise := condExp_indep_eq measurable.comap_le W.known_le (comap_measurable news).stronglyMeasurable independent
  have split := condExp_add (line.mem.integrable one_le_two) integrable W.known
  rw [condExp_of_stronglyMeasurable W.known_le line.uses_only_the_known (line.mem.integrable one_le_two)] at split
  rw [Weeks.LinearForecast, model]
  filter_upwards [split, surprise] with ω h₁ h₂
  calc _ = (a + b * W.current ω) + (P[news | W.known]) ω := h₁
    _ = _ := by rw [h₂, centred, add_zero]

end BitcoinMomentum
