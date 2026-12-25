module

public import Mathlib.Analysis.Calculus.Deriv.Mul
public import Mathlib.Analysis.Calculus.LocalExtr.Basic
public import Mathlib.Analysis.SpecialFunctions.Sqrt
public import Mathlib.Probability.Moments.Variance

/-!
# Lucca and Moench (2015): when does a calendar beat holding the market always?

The paper finds that a few known days earn most of the premium of the market without being riskier than other days, and that
holding only those days has the better Sharpe ratio. Three questions follow, and each has an exact answer.

* When do chosen days beat holding always? When their share of the premium exceeds the square root of their share of the variance.
* When does no timetable at all beat holding always? When every day pays in proportion to the risk that it adds. This is what a
  reward for risk would look like if all days had the same investors, and it is what the paper rejects.
* How many investors must step aside before the announcement for the others to ask for such a premium (the model of
  Duffie that the authors discuss)? And would it be wise to step aside? It would not, as the authors object.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset

namespace PreFomcDrift

/-! ## Timetables -/

section Timetables

variable {Ω Day : Type*} [MeasurableSpace Ω] [Fintype Day]

/-- What a timetable earns above bills: on day `d` it holds `h d` units of the market, whose return above bills is `r d`. Any size is allowed, even
none or a short position; what counts is that it is fixed in advance, as a calendar is. -/
def gain (r : Day → Ω → ℝ) (h : Day → ℝ) (ω : Ω) : ℝ := ∑ d, h d * r d ω

/-- Hold the market on every day. -/
def always : Day → ℝ := fun _ => 1

open Classical in
/-- Hold the market on the chosen days and bills on all others. -/
noncomputable def only (S : Finset Day) : Day → ℝ := fun d => if d ∈ S then 1 else 0

/-- Expected gain divided by its standard deviation. -/
noncomputable def sharpe (P : Measure Ω) (x : Ω → ℝ) : ℝ := (∫ ω, x ω ∂P) / √Var[x; P]

/-- The premium of a day. -/
noncomputable def premium (P : Measure Ω) (r : Day → Ω → ℝ) (d : Day) : ℝ := ∫ ω, r d ω ∂P

variable {P : Measure Ω} [IsProbabilityMeasure P] {r : Day → Ω → ℝ}

omit [IsProbabilityMeasure P] in
theorem gain_mem (mem : ∀ d, MemLp (r d) 2 P) (h : Day → ℝ) : MemLp (gain r h) 2 P :=
  memLp_finsetSum _ fun d _ => (mem d).const_mul (h d)

theorem mean_gain (mem : ∀ d, MemLp (r d) 2 P) (h : Day → ℝ) : ∫ ω, gain r h ω ∂P = ∑ d, h d * premium P r d := by
  simp only [gain, premium]
  rw [integral_finsetSum _ fun d _ => ((mem d).integrable one_le_two).const_mul (h d)]
  simp only [integral_const_mul]

/-- The covariance of a timetable with any other gain is the sum over its days. -/
theorem cov_gain_left (mem : ∀ d, MemLp (r d) 2 P) (h : Day → ℝ) {y : Ω → ℝ} (hy : MemLp y 2 P) :
    cov[gain r h, y; P] = ∑ d, h d * cov[r d, y; P] := by
  have : gain r h = ∑ d, fun ω => h d * r d ω := by
    funext ω
    simp [gain]
  rw [this, covariance_sum_left (fun d => (mem d).const_mul (h d)) hy]
  simp only [covariance_const_mul_left]

omit [IsProbabilityMeasure P] in
theorem var_gain (mem : ∀ d, MemLp (r d) 2 P) (h : Day → ℝ) : Var[gain r h; P] = cov[gain r h, gain r h; P] :=
  (covariance_self (gain_mem mem h).aestronglyMeasurable.aemeasurable).symm

/-- A step from one timetable towards another changes the mean along a straight line and the variance along a parabola. -/
theorem var_step (mem : ∀ d, MemLp (r d) 2 P) (g h : Day → ℝ) (a b : ℝ) :
    Var[gain r fun d => a * g d + b * h d; P]
      = a ^ 2 * Var[gain r g; P] + 2 * a * b * cov[gain r h, gain r g; P] + b ^ 2 * Var[gain r h; P] := by
  have mg := gain_mem mem g
  have mh := gain_mem mem h
  have split : (gain r fun d => a * g d + b * h d) = (fun ω => a * gain r g ω) + fun ω => b * gain r h ω := by
    funext ω
    simp only [gain, Pi.add_apply, mul_sum, ← sum_add_distrib]
    exact sum_congr rfl fun d _ => by ring
  rw [split, variance_add (mg.const_mul a) (mh.const_mul b), variance_const_mul, variance_const_mul,
    covariance_const_mul_left, covariance_const_mul_right, covariance_comm (gain r g)]
  ring

theorem mean_step (mem : ∀ d, MemLp (r d) 2 P) (g h : Day → ℝ) (a b : ℝ) :
    ∫ ω, gain r (fun d => a * g d + b * h d) ω ∂P = a * ∫ ω, gain r g ω ∂P + b * ∫ ω, gain r h ω ∂P := by
  simp only [mean_gain mem, mul_sum, ← sum_add_distrib]
  exact sum_congr rfl fun d _ => by ring

/-- Without covariances between different days, the variance of a timetable is the sum over its days. -/
theorem var_uncorrelated (mem : ∀ d, MemLp (r d) 2 P) (apart : ∀ d e, d ≠ e → cov[r d, r e; P] = 0) (h : Day → ℝ) :
    Var[gain r h; P] = ∑ d, h d ^ 2 * Var[r d; P] := by
  rw [var_gain mem, cov_gain_left mem h (gain_mem mem h)]
  refine sum_congr rfl fun d _ => ?_
  rw [covariance_comm, cov_gain_left mem h (mem d), sum_eq_single d (fun e _ other => by rw [apart e d other, mul_zero])
    (by simp), covariance_self (mem d).aestronglyMeasurable.aemeasurable]
  ring

theorem cov_always (mem : ∀ d, MemLp (r d) 2 P) (apart : ∀ d e, d ≠ e → cov[r d, r e; P] = 0) (d : Day) :
    cov[r d, gain r always; P] = Var[r d; P] := by
  rw [covariance_comm, cov_gain_left mem always (mem d), sum_eq_single d (fun e _ other => by rw [apart e d other, mul_zero])
    (by simp), covariance_self (mem d).aestronglyMeasurable.aemeasurable, always, one_mul]

/-- The comparison in one line: for a positive total, a part of the premium `a` with a part of the variance `u` has the better ratio
exactly when its share of the premium exceeds the root of its share of the variance. -/
theorem ratio_iff {a u m v : ℝ} (total : 0 < m) (part : 0 < u) (all : 0 < v) : m / √v < a / √u ↔ √(u / v) < a / m := by
  have hu := Real.sqrt_pos.mpr part
  have hv := Real.sqrt_pos.mpr all
  rw [Real.sqrt_div part.le, div_lt_div_iff₀ hv hu, div_lt_div_iff₀ hv total, mul_comm m]

/-- **When a calendar beats holding always.** Returns of different days are uncorrelated, and the market earns something in total.
Then holding only the days `S` has the better Sharpe ratio exactly when their share of the premium exceeds the square root of their
share of the variance. The days may differ in risk and in premium as they like, and no distribution is assumed. -/
theorem calendar_beats_always_iff (mem : ∀ d, MemLp (r d) 2 P) (apart : ∀ d e, d ≠ e → cov[r d, r e; P] = 0) (S : Finset Day)
    (earns : 0 < ∑ d, premium P r d) (risky : 0 < ∑ d ∈ S, Var[r d; P]) :
    sharpe P (gain r always) < sharpe P (gain r (only S))
      ↔ √((∑ d ∈ S, Var[r d; P]) / ∑ d, Var[r d; P]) < (∑ d ∈ S, premium P r d) / ∑ d, premium P r d := by
  have all : 0 < ∑ d, Var[r d; P] :=
    risky.trans_le (sum_le_sum_of_subset_of_nonneg (subset_univ S) fun d _ _ => variance_nonneg _ _)
  simp only [sharpe, mean_gain mem, var_uncorrelated mem apart, always, only, ite_pow, one_pow, ne_eq, OfNat.ofNat_ne_zero,
    not_false_eq_true, zero_pow, ite_mul, one_mul, zero_mul, sum_ite_mem, univ_inter]
  exact ratio_iff earns risky all

/-- **When no timetable beats holding always.** Nothing is assumed about the days; their returns may also be related. Holding always is at least as
good as every timetable exactly when the market earns no less than bills and every day pays in proportion to its covariance with the whole, which is
the risk that this day adds. So if the market earns more than bills, a calendar that wins shows a day that pays more than its share of the risk, and
the other way round: such a day always gives a timetable that wins. -/
theorem no_timetable_beats_always_iff (mem : ∀ d, MemLp (r d) 2 P) (risky : 0 < Var[gain r always; P]) :
    (∀ h, sharpe P (gain r h) ≤ sharpe P (gain r always))
      ↔ 0 ≤ ∫ ω, gain r always ω ∂P
        ∧ ∀ d, premium P r d * Var[gain r always; P] = (∫ ω, gain r always ω ∂P) * cov[r d, gain r always; P] := by
  classical
  set v := Var[gain r always; P] with hv
  set m := ∫ ω, gain r always ω ∂P with hm
  have root : 0 < √v := Real.sqrt_pos.mpr risky
  constructor
  · intro best
    refine ⟨?_, fun d => ?_⟩
    · have := best fun _ => 0
      simp only [sharpe, mean_gain mem, zero_mul, sum_const_zero, zero_div] at this
      rw [← hv, ← mean_gain mem, ← hm] at this
      exact (div_nonneg_iff.mp this).elim (fun h => h.1) fun h => absurd h.2 (not_le.mpr root)
    · -- a little more of one day must not help
      set e : Day → ℝ := Pi.single d 1 with he
      have single : gain r e = r d := by
        funext ω
        simp [gain, he, Pi.single_apply]
      let V : ℝ → ℝ := fun t => v + 2 * t * cov[r d, gain r always; P] + t ^ 2 * Var[r d; P]
      have step (t : ℝ) : (m + t * premium P r d) / √(V t) ≤ m / √v := by
        have := best fun x => 1 * always x + t * e x
        simp only [sharpe, var_step mem, mean_step mem] at this
        rw [single, ← hv, ← hm] at this
        simpa [V, premium] using this
      have slope : HasDerivAt V (2 * cov[r d, gain r always; P]) 0 := by
        have h1 := ((hasDerivAt_id (0 : ℝ)).const_mul 2).mul_const cov[r d, gain r always; P]
        have h2 := ((hasDerivAt_id (0 : ℝ)).pow 2).mul_const Var[r d; P]
        simpa [V] using (h1.const_add v).fun_add h2
      have start : V 0 = v := by simp [V]
      have near : ∀ᶠ t in nhds (0 : ℝ), 0 < V t :=
        slope.continuousAt.eventually (lt_mem_nhds (by rw [start]; exact risky))
      let f : ℝ → ℝ := fun t => m / √v * √(V t) - (m + t * premium P r d)
      have lowest : IsLocalMin f 0 := by
        filter_upwards [near] with t positive
        have := (div_le_iff₀ (Real.sqrt_pos.mpr positive)).mp (step t)
        have zero : f 0 = 0 := by simp [f, start, div_mul_cancel₀ m root.ne']
        rw [zero]
        simp only [f]
        linarith
      have change : HasDerivAt f (m / √v * (2 * cov[r d, gain r always; P] / (2 * √(V 0))) - premium P r d) 0 := by
        have h1 := (slope.sqrt (by rw [start]; exact risky.ne')).const_mul (m / √v)
        have h2 := ((hasDerivAt_id (0 : ℝ)).mul_const (premium P r d)).const_add m
        simpa [f] using h1.fun_sub h2
      have flat := lowest.hasDerivAt_eq_zero change
      rw [start] at flat
      have square : √v * √v = v := Real.mul_self_sqrt risky.le
      field_simp at flat
      rw [Real.sq_sqrt risky.le] at flat
      linarith
  · rintro ⟨earns, fair⟩ h
    set c := cov[gain r h, gain r always; P] with hc
    set w := Var[gain r h; P] with hw
    have mean : (∫ ω, gain r h ω ∂P) * v = m * c := by
      rw [mean_gain mem, hc, cov_gain_left mem h (gain_mem mem always), sum_mul, mul_sum]
      exact sum_congr rfl fun d _ => by rw [mul_assoc, fair d]; ring
    have cauchy : c ^ 2 ≤ v * w := by
      have := variance_nonneg (gain r fun d => (-c) * always d + v * h d) P
      rw [var_step mem, ← hv, ← hw, ← hc] at this
      have : 0 ≤ v * (v * w - c ^ 2) := by nlinarith
      linarith [nonneg_of_mul_nonneg_right this risky]
    have bound : c ≤ √v * √w := by
      rw [← Real.sqrt_mul risky.le]
      exact Real.le_sqrt_of_sq_le cauchy
    simp only [sharpe]
    rw [← hv, ← hm, ← hw]
    rcases (variance_nonneg (gain r h) P).eq_or_lt with none | some
    · rw [hw, ← none, Real.sqrt_zero, div_zero]
      exact div_nonneg earns root.le
    · have rw' : 0 < √w := Real.sqrt_pos.mpr some
      rw [div_le_div_iff₀ rw' root]
      have square : √v * √v = v := Real.mul_self_sqrt risky.le
      have : (∫ ω, gain r h ω ∂P) * √v * √v ≤ m * √w * √v := by
        rw [mul_assoc, square, mean]
        nlinarith [mul_le_mul_of_nonneg_left bound earns]
      exact le_of_mul_le_mul_right this root

/-- For uncorrelated days the condition is the plain one: the same premium per unit of variance on every day. -/
theorem same_price_of_risk (mem : ∀ d, MemLp (r d) 2 P) (apart : ∀ d e, d ≠ e → cov[r d, r e; P] = 0)
    (risky : 0 < ∑ d, Var[r d; P]) :
    (∀ h, sharpe P (gain r h) ≤ sharpe P (gain r always))
      ↔ 0 ≤ ∑ d, premium P r d ∧ ∀ d, premium P r d * ∑ e, Var[r e; P] = (∑ e, premium P r e) * Var[r d; P] := by
  have v : Var[gain r always; P] = ∑ d, Var[r d; P] := by simp [var_uncorrelated mem apart, always]
  have m : ∫ ω, gain r always ω ∂P = ∑ d, premium P r d := by simp [mean_gain mem, always]
  rw [no_timetable_beats_always_iff mem (by rwa [v]), v, m]
  simp only [cov_always mem apart]

/-- **What a chosen day must earn.** All days are equally risky, a chosen day earns `a` and any other day `b`. Holding only the chosen
days, `k` of `n`, beats holding always exactly when `a` is more than `1 + √(n/k)` times `b`. For 8 days in 252 that is 6.6 times. -/
theorem what_a_day_must_earn (mem : ∀ d, MemLp (r d) 2 P) (apart : ∀ d e, d ≠ e → cov[r d, r e; P] = 0) (S : Finset Day)
    {a b v : ℝ} (risk : ∀ d, Var[r d; P] = v) (positive : 0 < v) (chosen : ∀ d ∈ S, premium P r d = a)
    (other : ∀ d ∉ S, premium P r d = b) (some_days : S.Nonempty) (not_all : #S < Fintype.card Day)
    (earns : 0 < ∑ d, premium P r d) :
    sharpe P (gain r always) < sharpe P (gain r (only S)) ↔ (1 + √(Fintype.card Day / #S)) * b < a := by
  classical
  have k : (0 : ℝ) < #S := by exact_mod_cast some_days.card_pos
  have n : (#S : ℝ) < Fintype.card Day := by exact_mod_cast not_all
  have n0 := k.trans n
  have part : ∑ d ∈ S, premium P r d = #S * a := by rw [sum_congr rfl chosen, sum_const, nsmul_eq_mul]
  have rest : ∑ d ∈ Sᶜ, premium P r d = (Fintype.card Day - #S) * b := by
    rw [sum_congr rfl fun d hd => other d (mem_compl.mp hd), sum_const, card_compl, nsmul_eq_mul, Nat.cast_sub not_all.le]
  have total : ∑ d, premium P r d = #S * a + (Fintype.card Day - #S) * b := by rw [← sum_add_sum_compl S, part, rest]
  rw [calendar_beats_always_iff mem apart S earns (by simp only [risk, sum_const, nsmul_eq_mul]; positivity), part, total]
  rw [total] at earns
  simp only [risk, sum_const, nsmul_eq_mul, card_univ]
  rw [mul_div_mul_right _ _ positive.ne', lt_div_iff₀ earns]
  set s := √((Fintype.card Day : ℝ) / #S) with hs
  have inverse : √((#S : ℝ) / Fintype.card Day) = s⁻¹ := by rw [hs, ← Real.sqrt_inv, inv_div]
  have square : s ^ 2 * #S = Fintype.card Day := by rw [hs, Real.sq_sqrt (by positivity), div_mul_cancel₀ _ k.ne']
  have big : 1 < s := by rw [hs]; exact Real.lt_sqrt_of_sq_lt (by rw [one_pow]; exact (one_lt_div k).mpr n)
  have s0 := one_pos.trans big
  rw [inverse, inv_mul_lt_iff₀ s0, ← square]
  have factor : s * (#S * a) - (#S * a + (s ^ 2 * #S - #S) * b) = #S * (s - 1) * (a - (1 + s) * b) := by ring
  have scale : 0 < (#S : ℝ) * (s - 1) := mul_pos k (sub_pos.mpr big)
  constructor
  · intro h
    have : 0 < #S * (s - 1) * (a - (1 + s) * b) := by linarith
    linarith [pos_of_mul_pos_right this scale.le]
  · intro h
    have := mul_pos scale (sub_pos.mpr h)
    linarith

end Timetables

/-! ## Who is on the other side: investors who step aside -/

section StepAside

variable {Investor : Type*}

/-- What `x` units of the market are worth for one day to an investor with risk tolerance `τ`: expected gain minus a penalty for variance. -/
noncomputable def worth (τ premium variance x : ℝ) : ℝ := premium * x - variance * x ^ 2 / (2 * τ)

/-- A day on which the investors `A` are present: each holds what is best for them and together they hold all shares. -/
structure Clears (τ : Investor → ℝ) (A : Finset Investor) (premium variance supply : ℝ) (hold : Investor → ℝ) : Prop where
  best : ∀ i ∈ A, ∀ y, worth (τ i) premium variance y ≤ worth (τ i) premium variance (hold i)
  all_held : ∑ i ∈ A, hold i = supply

/-- The premium that makes those who are present hold everything: the fewer they are, the higher it is. -/
theorem premium_of_the_day {τ : Investor → ℝ} {A : Finset Investor} {premium variance supply : ℝ} {hold : Investor → ℝ}
    (tolerant : ∀ i ∈ A, 0 < τ i) (risky : 0 < variance) (day : Clears τ A premium variance supply hold) :
    premium * ∑ i ∈ A, τ i = variance * supply := by
  rw [← day.all_held, mul_sum, mul_sum]
  refine sum_congr rfl fun i hi => ?_
  have t := tolerant i hi
  have better := day.best i hi (premium * τ i / variance)
  have gap : worth (τ i) premium variance (premium * τ i / variance) - worth (τ i) premium variance (hold i)
      = (variance * hold i - premium * τ i) ^ 2 / (2 * τ i * variance) := by
    simp only [worth]
    field_simp
    ring
  have : (variance * hold i - premium * τ i) ^ 2 / (2 * τ i * variance) ≤ 0 := by linarith
  have : (variance * hold i - premium * τ i) ^ 2 ≤ 0 := by
    by_contra h
    exact absurd this (not_le.mpr (div_pos (not_le.mp h) (by positivity)))
  nlinarith [sq_eq_zero_iff.mp (le_antisymm this (sq_nonneg _))]

/-- **How many must step aside.** On an ordinary day all investors `B` are present, before an announcement only `A`. The share of the
capacity to bear risk that is absent is one minus the ordinary premium per unit of variance divided by that before the announcement. -/
theorem absent_share {τ : Investor → ℝ} {A B : Finset Investor} {a b u v supply : ℝ} {hold usual : Investor → ℝ}
    (tolerant : ∀ i, 0 < τ i) (hu : 0 < u) (hv : 0 < v) (shares : 0 < supply)
    (announcement : Clears τ A a u supply hold) (ordinary : Clears τ B b v supply usual) :
    1 - (∑ i ∈ A, τ i) / ∑ i ∈ B, τ i = 1 - (b / v) / (a / u) := by
  have few := premium_of_the_day (fun i _ => tolerant i) hu announcement
  have all := premium_of_the_day (fun i _ => tolerant i) hv ordinary
  have hA : (0 : ℝ) ≤ ∑ i ∈ A, τ i := sum_nonneg fun i _ => (tolerant i).le
  have hB : (0 : ℝ) ≤ ∑ i ∈ B, τ i := sum_nonneg fun i _ => (tolerant i).le
  have a0 : a ≠ 0 := by rintro rfl; rw [zero_mul] at few; exact (mul_pos hu shares).ne few
  have b0 : ∑ i ∈ B, τ i ≠ 0 := by intro h; rw [h, mul_zero] at all; exact (mul_pos hv shares).ne all
  congr 1
  rw [div_div_div_eq, div_eq_div_iff b0 (mul_ne_zero hv.ne' a0)]
  have : supply * ((∑ i ∈ A, τ i) * (v * a)) = supply * (b * u * ∑ i ∈ B, τ i) := by
    linear_combination supply * v * few - supply * u * all
  exact mul_left_cancel₀ shares.ne' this

/-- **The authors' objection.** Whoever steps aside does worse than if they had simply kept their usual holding, whenever the day pays
at least the usual premium per unit of variance. So stepping aside needs another reason than this comparison. -/
theorem staying_is_better {τ a b u v : ℝ} (tolerant : 0 < τ) (hu : 0 < u) (hv : 0 < v) (hb : 0 < b) (pays : b / v ≤ a / u) :
    worth τ a u 0 < worth τ a u (τ * b / v) := by
  have price : 0 < b / v := div_pos hb hv
  have value : worth τ a u (τ * b / v) = τ * (b / v) * u * (a / u - b / v / 2) := by
    simp only [worth]
    field_simp
  rw [value]
  have : 0 < a / u - b / v / 2 := by linarith
  simp only [worth, mul_zero, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow, zero_div, sub_zero]
  positivity

end StepAside

/-! ## The hypotheses can hold together -/

/-- Two days with independent coins, equally risky. The first earns 9 on average and the second 1, so the first earns more than `1 + √2` times as
much and the calendar wins. -/
example : ∃ (P : Measure (Bool × Bool)) (_ : IsProbabilityMeasure P) (r : Fin 2 → Bool × Bool → ℝ),
    (∀ d, MemLp (r d) 2 P) ∧ (∀ d e, d ≠ e → cov[r d, r e; P] = 0) ∧ (∀ d, Var[r d; P] = 1)
      ∧ sharpe P (gain r always) < sharpe P (gain r (only {0})) := by
  let P : Measure (Bool × Bool) := (4 : ENNReal)⁻¹ • Measure.count
  let coin : Bool → ℝ := fun b => if b then 1 else -1
  let r : Fin 2 → Bool × Bool → ℝ := fun d ω => ![9 + coin ω.1, 1 + coin ω.2] d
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
  have first : premium P r 0 = 9 := by simp only [premium, mean]; norm_num [r, coin]
  have second : premium P r 1 = 1 := by simp only [premium, mean]; norm_num [r, coin]
  refine ⟨P, inferInstance, r, mem, apart, risk, ?_⟩
  rw [what_a_day_must_earn mem apart {0} risk one_pos (a := 9) (b := 1) (by simpa using first)
    (fun d hd => by fin_cases d <;> simp_all) (by simp) (by simp) (by rw [Fin.sum_univ_two, first, second]; norm_num)]
  have : √(2 : ℝ) < 2 := by rw [Real.sqrt_lt' (by norm_num)]; norm_num
  norm_num
  linarith

/-- Two equal investors hold two shares at a premium of 1. When one of them steps aside, the other holds both at a premium of 2. -/
example : Clears (fun _ : Fin 2 => (1 : ℝ)) univ 1 1 2 (fun _ => 1) ∧ Clears (fun _ : Fin 2 => (1 : ℝ)) {0} 2 1 2 (fun _ => 2) := by
  refine ⟨⟨fun i _ y => ?_, by simp⟩, ⟨fun i _ y => ?_, by simp⟩⟩ <;> simp only [worth] <;> nlinarith [sq_nonneg (y - 1), sq_nonneg (y - 2)]

end PreFomcDrift
