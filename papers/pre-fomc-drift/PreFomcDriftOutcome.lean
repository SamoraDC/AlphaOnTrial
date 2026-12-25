module

public import PreFomcDrift

/-!
# Lucca and Moench (2015) after the sample: two ways to use the same days, and the bar that each must pass

Somebody who believes in the meeting days can do two things. They can *replace*: hold the market only on these days instead of always. Or they can
go on holding it always and hold *more* on these days. The first theorem says what the days must earn for the first plan, and the second theorem
says it for the second plan. Both hold for any number of days, any distribution with a variance and any cost. The first bar rises with what the
market pays on all the other days, so a calendar can lose although its own days pay as before. The third theorem puts the measured numbers in.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset PreFomcDrift

namespace PreFomcDriftOutcome

variable {Ω Day : Type*} [MeasurableSpace Ω] [Fintype Day]

open Classical in
/-- Hold one unit of the market on every day and `t` units more on the chosen days. -/
noncomputable def more (S : Finset Day) (t : ℝ) : Day → ℝ := fun d => 1 + if d ∈ S then t else 0

/-- What the chosen days must earn before holding only them beats holding always: `root` is the square root of their share of the variance,
`others` what the market earns on all other days, `cost` what the trades cost. -/
noncomputable def bar (root others cost : ℝ) : ℝ := (root * others + cost) / (1 - root)

/-- The more the other days pay, the higher the bar. -/
theorem bar_rises {root others others' cost : ℝ} (some_risk : 0 < root) (not_all : root < 1) (better : others < others') :
    bar root others cost < bar root others' cost := by
  have : root * others < root * others' := mul_lt_mul_of_pos_left better some_risk
  exact div_lt_div_of_pos_right (by linarith) (by linarith)

variable {P : Measure Ω} [IsProbabilityMeasure P] {r : Day → Ω → ℝ}

theorem sharpe_minus_cost (mem : ∀ d, MemLp (r d) 2 P) (h : Day → ℝ) (cost : ℝ) :
    sharpe P (fun ω => gain r h ω - cost) = (∑ d, h d * premium P r d - cost) / √Var[gain r h; P] := by
  have m := gain_mem mem h
  rw [sharpe, integral_sub (m.integrable one_le_two) (integrable_const _), mean_gain mem,
    variance_sub_const m.aestronglyMeasurable cost]
  simp

/-- **Replacing: the days on which one stays out set the bar.** Returns of different days are uncorrelated, the market earns something in total,
and both the chosen days `S` and the others carry some risk. Holding only `S`, after costs, has a better Sharpe ratio than holding always exactly
when the chosen days earn more than `bar`. With the risks unchanged, this bar rises with every percent that the other days pay (`bar_rises`):
whoever stays out pays for it. -/
theorem replacing_pays_iff (mem : ∀ d, MemLp (r d) 2 P) (apart : ∀ d e, d ≠ e → cov[r d, r e; P] = 0) (S : Finset Day) (cost : ℝ)
    (earns : 0 < ∑ d, premium P r d) (risky : 0 < ∑ d ∈ S, Var[r d; P]) (rest : ∑ d ∈ S, Var[r d; P] < ∑ d, Var[r d; P]) :
    sharpe P (gain r always) < sharpe P (fun ω => gain r (only S) ω - cost)
      ↔ bar √((∑ d ∈ S, Var[r d; P]) / ∑ d, Var[r d; P]) (∑ d, premium P r d - ∑ d ∈ S, premium P r d) cost
          < ∑ d ∈ S, premium P r d := by
  have all := risky.trans rest
  have base := sharpe_minus_cost mem always 0
  simp only [sub_zero] at base
  rw [show gain r always = fun ω => gain r always ω from rfl, base, sharpe_minus_cost mem]
  simp only [var_uncorrelated mem apart, always, only, ite_pow, one_pow, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow,
    ite_mul, one_mul, zero_mul, sum_ite_mem, univ_inter]
  rw [ratio_iff earns risky all, lt_div_iff₀ earns, bar, div_lt_iff₀]
  · constructor <;> intro h <;> linarith
  · rw [sub_pos, Real.sqrt_lt' one_pos, one_pow, div_lt_one all]
    exact rest

/-- The algebra of holding a little more: `m`, `v` are premium and variance of holding always, `a` is what one unit more on the chosen days earns
after costs and `u` their variance. -/
theorem a_little_more {m v a u : ℝ} (hm : 0 < m) (hu : 0 < u) (le : u ≤ v) :
    (∃ t > 0, m / √v < (m + t * a) / √(v + (2 * t + t ^ 2) * u)) ↔ u / v < a / m := by
  have hv := hu.trans_le le
  rw [div_lt_div_iff₀ hv hm]
  have var (t : ℝ) (ht : 0 < t) : 0 < v + (2 * t + t ^ 2) * u := by positivity
  -- compare the squares
  have square (t : ℝ) (ht : 0 < t) (pos : 0 < m + t * a) :
      m / √v < (m + t * a) / √(v + (2 * t + t ^ 2) * u) ↔ m ^ 2 * (v + (2 * t + t ^ 2) * u) < (m + t * a) ^ 2 * v := by
    rw [div_lt_div_iff₀ (Real.sqrt_pos.2 hv) (Real.sqrt_pos.2 (var t ht)),
      ← pow_lt_pow_iff_left₀ (by positivity) (by positivity) two_ne_zero, mul_pow, mul_pow, Real.sq_sqrt (var t ht).le, Real.sq_sqrt hv.le]
  constructor
  · rintro ⟨t, ht, better⟩
    have pos : 0 < m + t * a := by
      have : 0 < (m + t * a) / √(v + (2 * t + t ^ 2) * u) := (by positivity : 0 < m / √v).trans better
      exact (div_pos_iff_of_pos_right (Real.sqrt_pos.2 (var t ht))).1 this
    rw [square t ht pos] at better
    by_contra h
    have h : a * v ≤ m * u := by linarith
    have one : (m + t * a) * v ≤ m * (v + t * u) := by nlinarith
    have two : ((m + t * a) * v) ^ 2 ≤ (m * (v + t * u)) ^ 2 := pow_le_pow_left₀ (by positivity) one 2
    have three : (v + t * u) ^ 2 ≤ v * (v + (2 * t + t ^ 2) * u) := by nlinarith [mul_nonneg (sq_nonneg t) (mul_nonneg hu.le (sub_nonneg.2 le))]
    have four : (m * (v + t * u)) ^ 2 ≤ m ^ 2 * (v * (v + (2 * t + t ^ 2) * u)) := by
      rw [mul_pow]; exact mul_le_mul_of_nonneg_left three (sq_nonneg m)
    nlinarith
  · intro h
    have gap : 0 < a * v - m * u := by linarith
    have a0 : 0 < a := pos_of_mul_pos_left ((by positivity : 0 < m * u).trans (by linarith)) hv.le
    refine ⟨(a * v - m * u) / (m * u), by positivity, ?_⟩
    set t := (a * v - m * u) / (m * u) with ht
    have t0 : 0 < t := by positivity
    rw [square t t0 (by positivity)]
    have size : t * (m * u) = a * v - m * u := div_mul_cancel₀ _ (by positivity)
    have : 0 < 2 * m * (a * v - m * u) + t * (a ^ 2 * v - m ^ 2 * u) := by
      have : t * (m ^ 2 * u) = m * (a * v - m * u) := by rw [← size]; ring
      nlinarith [mul_pos t0 (mul_pos (pow_pos a0 2) hv), mul_pos hm gap]
    nlinarith [mul_pos t0 this]

/-- **Holding more: a much lower bar.** Same days, same hypotheses. Somebody who holds the market always can improve the Sharpe ratio by holding a
little more on the days `S`, where one unit more costs `cost`, exactly when the share of the premium on these days, after that cost, exceeds their
share of the variance, not the square root of it. A share below one is smaller than its root, so days can deserve more weight and still not be good
enough to stay out on all the others. -/
theorem holding_more_pays_iff (mem : ∀ d, MemLp (r d) 2 P) (apart : ∀ d e, d ≠ e → cov[r d, r e; P] = 0) (S : Finset Day) (cost : ℝ)
    (earns : 0 < ∑ d, premium P r d) (risky : 0 < ∑ d ∈ S, Var[r d; P]) :
    (∃ t > 0, sharpe P (gain r always) < sharpe P (fun ω => gain r (more S t) ω - t * cost))
      ↔ (∑ d ∈ S, Var[r d; P]) / ∑ d, Var[r d; P] < (∑ d ∈ S, premium P r d - cost) / ∑ d, premium P r d := by
  classical
  have part : ∑ d ∈ S, Var[r d; P] ≤ ∑ d, Var[r d; P] :=
    sum_le_sum_of_subset_of_nonneg (subset_univ S) fun d _ _ => variance_nonneg _ _
  have base := sharpe_minus_cost mem always 0
  simp only [sub_zero, always, one_mul, var_uncorrelated mem apart, one_pow] at base
  have mean (t : ℝ) : ∑ d, more S t d * premium P r d = ∑ d, premium P r d + t * ∑ d ∈ S, premium P r d := by
    simp only [more, add_mul, one_mul, ite_mul, zero_mul, sum_add_distrib, sum_ite_mem, univ_inter, mul_sum]
  have risk (t : ℝ) : ∑ d, more S t d ^ 2 * Var[r d; P] = ∑ d, Var[r d; P] + (2 * t + t ^ 2) * ∑ d ∈ S, Var[r d; P] := by
    rw [mul_sum, ← univ_inter S, ← sum_ite_mem, ← sum_add_distrib]
    refine sum_congr rfl fun d _ => ?_
    by_cases h : d ∈ S <;> simp [more, h]
    ring
  rw [← a_little_more earns risky part]
  refine exists_congr fun t => and_congr_right fun _ => ?_
  rw [sharpe_minus_cost mem, var_uncorrelated mem apart, mean, risk]
  have same : sharpe P (gain r always) = (∑ d, premium P r d) / √(∑ d, Var[r d; P]) := base
  rw [same, show ∑ d, premium P r d + t * ∑ d ∈ S, premium P r d - t * cost
    = ∑ d, premium P r d + t * (∑ d ∈ S, premium P r d - cost) by ring]

/-! ## The hypotheses can hold together -/

/-- Two days with independent coins, equally risky; the first earns 2 on average and the second 1. The first day has two thirds of the premium and
half of the variance: enough to hold more on it, not enough (the root of one half is 0.71) to stay out on the second. -/
example : ∃ (P : Measure (Bool × Bool)) (_ : IsProbabilityMeasure P) (r : Fin 2 → Bool × Bool → ℝ),
    (∀ d, MemLp (r d) 2 P) ∧ (∀ d e, d ≠ e → cov[r d, r e; P] = 0)
      ∧ (∃ t > 0, sharpe P (gain r always) < sharpe P (fun ω => gain r (more {0} t) ω - t * 0))
      ∧ ¬ sharpe P (gain r always) < sharpe P (fun ω => gain r (only {0}) ω - 0) := by
  let P : Measure (Bool × Bool) := (4 : ENNReal)⁻¹ • Measure.count
  let coin : Bool → ℝ := fun b => if b then 1 else -1
  let r : Fin 2 → Bool × Bool → ℝ := fun d ω => ![2 + coin ω.1, 1 + coin ω.2] d
  have mean (f : Bool × Bool → ℝ) : ∫ ω, f ω ∂P = (f (true, true) + f (true, false) + f (false, true) + f (false, false)) / 4 := by
    simp [P, integral_smul_measure, integral_count, Fintype.sum_prod_type]
    ring
  have : IsProbabilityMeasure P := ⟨by simp [P, ENNReal.inv_mul_cancel]⟩
  have mem (d : Fin 2) : MemLp (r d) 2 P := MemLp.of_discrete
  have apart : ∀ d e, d ≠ e → cov[r d, r e; P] = 0 := by
    intro d e h
    simp only [covariance, mean]
    fin_cases d <;> fin_cases e <;> simp_all [r, coin] <;> norm_num
  have risk (d : Fin 2) : Var[r d; P] = 1 := by
    rw [variance_eq_integral (mem d).aestronglyMeasurable.aemeasurable]
    simp only [mean]
    fin_cases d <;> simp [r, coin] <;> norm_num
  have first : premium P r 0 = 2 := by simp only [premium, mean]; norm_num [r, coin]
  have second : premium P r 1 = 1 := by simp only [premium, mean]; norm_num [r, coin]
  have earns : 0 < ∑ d, premium P r d := by rw [Fin.sum_univ_two, first, second]; norm_num
  refine ⟨P, inferInstance, r, mem, apart, ?_, ?_⟩
  · rw [holding_more_pays_iff mem apart {0} 0 earns (by simp [risk])]
    simp only [sum_singleton, Fin.sum_univ_two, risk, first, second]
    norm_num
  · rw [replacing_pays_iff mem apart {0} 0 earns (by simp [risk]) (by simp [risk])]
    simp only [sum_singleton, Fin.sum_univ_two, risk, first, second, bar]
    have low : (0.7 : ℝ) < √(1 / (1 + 1)) := Real.lt_sqrt_of_sq_lt (by norm_num)
    have high : √(1 / (1 + 1)) < (1 : ℝ) := (Real.sqrt_lt' one_pos).2 (by norm_num)
    rw [not_lt, le_div_iff₀ (by linarith)]
    linarith

/-! ## The measured numbers -/

-- measured: meeting_day.in_sample.estimate
/-- Gain per meeting in the sample, in percent. -/
noncomputable def gainBefore : ℝ := 0.360606
-- measured: meeting_day.after_sample.estimate
noncomputable def gainAfter : ℝ := 0.130565
-- measured: meeting_day.after_sample.net.estimate
/-- The same after a round trip. -/
noncomputable def netAfter : ℝ := 0.030565
-- measured: meeting_day.in_sample.n
noncomputable def meetingsBefore : ℝ := 132
-- measured: meeting_day.after_sample.n
noncomputable def meetingsAfter : ℝ := 124
-- measured: sharpe_gain.in_sample.n
noncomputable def daysBefore : ℝ := 4175
-- measured: sharpe_gain.after_sample.n
noncomputable def daysAfter : ℝ := 3919
-- measured: shares[Days = The paper's sample][Gain on another day %]
noncomputable def otherBefore : ℝ := 0.0169676
-- measured: shares[Days = After the sample][Gain on another day %]
noncomputable def otherAfter : ℝ := 0.0482266
-- measured: shares[Days = The paper's sample][Share needed %]
/-- The square root of the meeting days' share of the variance, in percent. -/
noncomputable def rootBefore : ℝ := 16.1898
-- measured: shares[Days = After the sample][Share needed %]
noncomputable def rootAfter : ℝ := 19.2633

/-- The bar per meeting, before costs, when each of the other days pays `other`. -/
noncomputable def barPerMeeting (root other days meetings : ℝ) : ℝ := bar (root / 100) ((days - meetings) * other) 0 / meetings

/-- The share of the premium on the meeting days when a meeting pays `gain`; `cost` is taken from them only. -/
noncomputable def premiumShare (gain cost : ℝ) : ℝ :=
  meetingsAfter * (gain - cost) / (meetingsAfter * gain + (daysAfter - meetingsAfter) * otherAfter)

/-- **What went wrong.** If the measured averages were the true ones:

1. in the sample a meeting had to earn only 0.10% to 0.11% for the calendar to beat holding always, and it earned 0.36%;
2. afterwards it had to earn 0.35%, and it earned 0.13%;
3. neither change alone would have been enough: with the gain of the sample the later calendar would still be just above its bar, and with the low pay
   of the other days in the sample the smaller gain would be above it too;
4. holding a little more on the meeting days would have helped before costs but not after them. -/
theorem what_went_wrong :
    (0.10 < barPerMeeting rootBefore otherBefore daysBefore meetingsBefore ∧ barPerMeeting rootBefore otherBefore daysBefore meetingsBefore < 0.11
        ∧ 0.11 < gainBefore)
      ∧ (0.35 < barPerMeeting rootAfter otherAfter daysAfter meetingsAfter ∧ gainAfter < 0.35)
      ∧ (barPerMeeting rootAfter otherAfter daysAfter meetingsAfter < gainBefore
        ∧ barPerMeeting rootAfter otherBefore daysAfter meetingsAfter < gainAfter)
      ∧ ((rootAfter / 100) ^ 2 < premiumShare gainAfter 0 ∧ premiumShare gainAfter (gainAfter - netAfter) < (rootAfter / 100) ^ 2) := by
  norm_num [barPerMeeting, premiumShare, bar, gainBefore, gainAfter, netAfter, meetingsBefore, meetingsAfter, daysBefore, daysAfter,
    otherBefore, otherAfter, rootBefore, rootAfter]

end PreFomcDriftOutcome
