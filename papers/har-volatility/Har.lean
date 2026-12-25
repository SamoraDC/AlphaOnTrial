module

public import Mathlib.Probability.ConditionalExpectation
public import Mathlib.Probability.Process.Filtration

/-!
# Corsi (2009), section 2.3: why three averages, and how long their memory lasts

Traders with a daily, a weekly and a monthly horizon each cause a part of the volatility. Each group
reacts to the past volatility over its own horizon and, except for the monthly one, to what it expects
of the group with the next longer horizon. Then the best forecast of
tomorrow's volatility is a regression on its averages over one day, one week and one month: equations
(6) to (8). Such a forecast forgets much more slowly than one that knows yesterday alone, yet in the
end it does forget: the model only looks like long memory.
-/

@[expose] public section

open MeasureTheory Finset Filter Topology

namespace Har

variable {Ω : Type*} [m0 : MeasurableSpace Ω]

/-- Average of the last `n` days, equation (4). -/
noncomputable def average (n : ℕ) (x : ℤ → Ω → ℝ) (t : ℤ) (ω : Ω) : ℝ := (∑ i ∈ range n, x (t - i) ω) / n

/-- The market of section 2.3. `D`, `W` and `M` stand for the daily, weekly and monthly traders. -/
structure Market (Ω : Type*) [m0 : MeasurableSpace Ω] where
  /-- the constants `c` of the three equations -/
  (cD cW cM : ℝ)
  /-- reaction to the realized volatility seen at the group's own horizon, `φ` in the paper -/
  (φD φW φM : ℝ)
  /-- reaction to what is expected at the next longer horizon, `γ` in the paper -/
  (γD γW : ℝ)
  /-- what is known at the end of a day -/
  known : Filtration ℤ m0
  /-- realized volatility of a day -/
  rv : ℤ → Ω → ℝ
  /-- news that changes the volatility caused by each group -/
  (newsD newsW newsM : ℤ → Ω → ℝ)
  /-- measurement error of the realized volatility of day `t + 1`, `ω` in equation (7) -/
  error : ℤ → Ω → ℝ

namespace Market

variable (P : Measure Ω) (M : Market Ω)

/-- Volatility caused by the monthly traders over the month after day `t`. -/
noncomputable def nextMonth (t : ℤ) (ω : Ω) : ℝ := M.cM + M.φM * average 22 M.rv t ω + M.newsM t ω

/-- Volatility caused by the weekly traders, who also look at the month ahead. -/
noncomputable def nextWeek (t : ℤ) (ω : Ω) : ℝ :=
  M.cW + M.φW * average 5 M.rv t ω + M.γW * (P[M.nextMonth t | M.known t]) ω + M.newsW t ω

/-- Volatility caused by the daily traders, who also look at the week ahead: the volatility of the next day. -/
noncomputable def nextDay (t : ℤ) (ω : Ω) : ℝ :=
  M.cD + M.φD * M.rv t ω + M.γD * (P[M.nextWeek P t | M.known t]) ω + M.newsD t ω

/-- The constant and the three weights of equation (6). -/
def constant : ℝ := M.cD + M.γD * M.cW + M.γD * M.γW * M.cM
def βD : ℝ := M.φD
def βW : ℝ := M.γD * M.φW
def βM : ℝ := M.γD * M.γW * M.φM

/-- The sum of the weights. -/
def total : ℝ := M.βD + M.βW + M.βM

/-- The volatility to which the forecast returns. -/
noncomputable def mean : ℝ := M.constant / (1 - M.total)

/-- What the regression of equation (8) says on day `t` about the next day. -/
noncomputable def regression (t : ℤ) (ω : Ω) : ℝ :=
  M.constant + M.βD * M.rv t ω + M.βW * average 5 M.rv t ω + M.βM * average 22 M.rv t ω

/-- What is expected on day `t` of the volatility of day `s`. -/
noncomputable def forecast (t s : ℤ) : Ω → ℝ := P[M.rv s | M.known t]

/-- The weight of each of the last 22 days: a function with three steps. -/
noncomputable def weight (i : ℕ) : ℝ := (if i = 0 then M.βD else 0) + (if i < 5 then M.βW / 5 else 0) + M.βM / 22

/-- The volatility still to come. `x i` is how far volatility was above its mean `i` days ago. Each average counts that day again until it is 5 or
22 days old; dividing by one minus the sum of the weights adds the effect of the forecasts on later ones. -/
noncomputable def stillToCome (x : ℕ → ℝ) : ℝ :=
  (M.βD * x 0 + M.βW * ∑ i ∈ range 5, (5 - i) / 5 * x i + M.βM * ∑ i ∈ range 22, (22 - i) / 22 * x i) / (1 - M.total)

/-- The same, weight by weight. -/
theorem stillToCome_eq (x : ℕ → ℝ) :
    M.stillToCome x = (∑ i ∈ range 22, M.weight i * ∑ j ∈ range (i + 1), x j) / (1 - M.total) := by
  rw [stillToCome]
  congr 1
  simp [weight, Finset.sum_range_succ]
  ring

end Market

/-- The assumptions of the paper. News and errors cannot be foreseen; news that is independent of the
past and has mean zero, as in the paper, has this property (`unforeseen_of_independent`). The paper also
cuts off bad news so that volatility stays positive; nothing below needs that. -/
structure Cascade (P : Measure Ω) (M : Market Ω) : Prop where
  seen : ∀ t, StronglyMeasurable[M.known t] (M.rv t)
  rv_int : ∀ t, Integrable (M.rv t) P
  newsD_int : ∀ t, Integrable (M.newsD t) P
  newsW_int : ∀ t, Integrable (M.newsW t) P
  newsM_int : ∀ t, Integrable (M.newsM t) P
  error_int : ∀ t, Integrable (M.error t) P
  newsD_unforeseen : ∀ t, P[M.newsD t | M.known t] =ᵐ[P] 0
  newsW_unforeseen : ∀ t, P[M.newsW t | M.known t] =ᵐ[P] 0
  newsM_unforeseen : ∀ t, P[M.newsM t | M.known t] =ᵐ[P] 0
  error_unforeseen : ∀ t, P[M.error t | M.known t] =ᵐ[P] 0
  /-- equation (7): realized volatility is the true one up to an error -/
  measured : ∀ t, M.rv (t + 1) =ᵐ[P] fun ω => M.nextDay P t ω - M.error t ω

/-- Independent news with mean zero cannot be foreseen. -/
theorem unforeseen_of_independent {P : Measure Ω} [IsProbabilityMeasure P] {news : Ω → ℝ} (measurable : Measurable news)
    (zero : ∫ ω, news ω ∂P = 0) {past : MeasurableSpace Ω} (le : past ≤ m0)
    (independent : ProbabilityTheory.Indep (MeasurableSpace.comap news Real.measurableSpace) past P) :
    P[news | past] =ᵐ[P] 0 := by
  filter_upwards [condExp_indep_eq measurable.comap_le le (comap_measurable news).stronglyMeasurable independent] with ω e
  simpa [zero] using e

/-! ### From the cascade to the regression -/

section Regression

variable {P : Measure Ω} [IsProbabilityMeasure P] {M : Market Ω}

/-- What is known stays, what cannot be foreseen drops out. -/
theorem expect_known_plus_news {past : MeasurableSpace Ω} (le : past ≤ m0) {f news : Ω → ℝ}
    (known : StronglyMeasurable[past] f) (f_int : Integrable f P) (news_int : Integrable news P)
    (unforeseen : P[news | past] =ᵐ[P] 0) : P[fun ω => f ω + news ω | past] =ᵐ[P] f := by
  change P[f + news | past] =ᵐ[P] f
  filter_upwards [condExp_add f_int news_int past, unforeseen] with ω h₁ h₂
  simp [h₁, h₂, condExp_of_stronglyMeasurable le known f_int]

omit [IsProbabilityMeasure P] in
theorem average_known (h : Cascade P M) (n : ℕ) (t : ℤ) : StronglyMeasurable[M.known t] (average n M.rv t) := by
  unfold average
  simp only [div_eq_mul_inv]
  refine StronglyMeasurable.mul_const (Finset.stronglyMeasurable_fun_sum _ fun i _ => ?_) _
  exact (h.seen (t - i)).mono (M.known.mono (by omega))

omit [IsProbabilityMeasure P] in
theorem average_int (h : Cascade P M) (n : ℕ) (t : ℤ) : Integrable (average n M.rv t) P := by
  unfold average
  exact (integrable_finsetSum _ fun (i : ℕ) _ => h.rv_int (t - i)).div_const _

theorem expect_month (h : Cascade P M) (t : ℤ) :
    P[M.nextMonth t | M.known t] =ᵐ[P] fun ω => M.cM + M.φM * average 22 M.rv t ω :=
  expect_known_plus_news (M.known.le t) (stronglyMeasurable_const.add ((average_known h 22 t).const_mul _))
    ((integrable_const _).add ((average_int h 22 t).const_mul _)) (h.newsM_int t) (h.newsM_unforeseen t)

theorem expect_week (h : Cascade P M) (t : ℤ) :
    P[M.nextWeek P t | M.known t] =ᵐ[P] fun ω =>
      M.cW + M.φW * average 5 M.rv t ω + M.γW * (M.cM + M.φM * average 22 M.rv t ω) := by
  have week := expect_known_plus_news
    (f := fun ω => M.cW + M.φW * average 5 M.rv t ω + M.γW * (P[M.nextMonth t | M.known t]) ω) (M.known.le t)
    ((stronglyMeasurable_const.add ((average_known h 5 t).const_mul _)).add (stronglyMeasurable_condExp.const_mul _))
    (((integrable_const _).add ((average_int h 5 t).const_mul _)).add (integrable_condExp.const_mul _))
    (h.newsW_int t) (h.newsW_unforeseen t)
  filter_upwards [week, expect_month h t] with ω h₁ h₂
  rw [← h₂]
  exact h₁

/-- **Equations (6) and (8).** Realized volatility is the regression on its three averages plus noise. -/
theorem equation_eight (h : Cascade P M) (t : ℤ) :
    M.rv (t + 1) =ᵐ[P] fun ω => M.regression t ω + (M.newsD t ω - M.error t ω) := by
  filter_upwards [h.measured t, expect_week h t] with ω h₁ h₂
  rw [h₁, Market.nextDay, h₂]
  simp only [Market.regression, Market.constant, Market.βD, Market.βW, Market.βM]
  ring

/-- **The cascade is a regression.** Among everything known on day `t`, the best forecast of tomorrow's
volatility needs only its averages over the last day, week and month. -/
theorem cascade_is_a_regression (h : Cascade P M) (t : ℤ) : M.forecast P t (t + 1) =ᵐ[P] M.regression t := by
  have noise : P[fun ω => M.newsD t ω - M.error t ω | M.known t] =ᵐ[P] 0 := by
    change P[M.newsD t - M.error t | M.known t] =ᵐ[P] 0
    filter_upwards [condExp_sub (h.newsD_int t) (h.error_int t) (M.known t), h.newsD_unforeseen t, h.error_unforeseen t]
      with ω h₁ h₂ h₃
    simp [h₁, h₂, h₃]
  refine (condExp_congr_ae (equation_eight h t)).trans ?_
  exact expect_known_plus_news (M.known.le t)
    (((stronglyMeasurable_const.add ((h.seen t).const_mul _)).add ((average_known h 5 t).const_mul _)).add
      ((average_known h 22 t).const_mul _))
    ((((integrable_const _).add ((h.rv_int t).const_mul _)).add ((average_int h 5 t).const_mul _)).add
      ((average_int h 22 t).const_mul _))
    ((h.newsD_int t).sub (h.error_int t)) noise

end Regression

/-! ### How long the memory lasts -/

section Memory

/-- A path in which every step is a weighted sum of the last 22 values, with weights that add up to `s`. -/
structure Path (w : ℕ → ℝ) (s : ℝ) (g : ℤ → ℝ) : Prop where
  nonneg : ∀ i, 0 ≤ w i
  sum : ∑ i ∈ range 22, w i = s
  le_one : s ≤ 1
  step : ∀ h : ℕ, g (h + 1) = ∑ i ∈ range 22, w i * g (h - i)

variable {w : ℕ → ℝ} {s : ℝ} {g : ℤ → ℝ}

theorem Path.sum_nonneg (p : Path w s g) : 0 ≤ s := p.sum ▸ Finset.sum_nonneg fun i _ => p.nonneg i

/-- If the last 22 values are at least `δ`, the value after `h` steps is at least `s ^ h * δ`. -/
theorem Path.floor (p : Path w s g) {δ : ℝ} (pos : 0 ≤ δ) (start : ∀ i < 22, δ ≤ g (-(i : ℕ))) (h : ℕ) :
    s ^ h * δ ≤ g h := by
  induction h using Nat.strong_induction_on with
  | _ h ih =>
    rcases h with _ | h
    · simpa using start 0 (by norm_num)
    · have each : ∀ i ∈ range 22, w i * (s ^ h * δ) ≤ w i * g (h - i) := fun i hi => by
        refine mul_le_mul_of_nonneg_left ?_ (p.nonneg i)
        rcases le_or_gt i h with le | gt
        · have := ih (h - i) (by omega)
          rw [Nat.cast_sub le] at this
          exact (mul_le_mul_of_nonneg_right
            (pow_le_pow_of_le_one p.sum_nonneg p.le_one (Nat.sub_le h i)) pos).trans this
        · have := start (i - h) (by have := mem_range.mp hi; omega)
          rw [Nat.cast_sub gt.le, neg_sub] at this
          exact (mul_le_of_le_one_left pos (pow_le_one₀ p.sum_nonneg p.le_one)).trans this
      have total := Finset.sum_le_sum each
      rw [← Finset.sum_mul, p.sum] at total
      rw [Nat.cast_succ, p.step, pow_succ']
      linarith

/-- If the last 22 values are at most `δ`, the value after `h` steps is at most `s ^ ⌈h / 22⌉ * δ`. -/
theorem Path.ceiling (p : Path w s g) {δ : ℝ} (pos : 0 ≤ δ) (start : ∀ i < 22, g (-(i : ℕ)) ≤ δ) (h : ℕ) :
    g h ≤ s ^ ((h + 21) / 22) * δ := by
  induction h using Nat.strong_induction_on with
  | _ h ih =>
    rcases h with _ | h
    · simpa using start 0 (by norm_num)
    · have each : ∀ i ∈ range 22, w i * g (h - i) ≤ w i * (s ^ (h / 22) * δ) := fun i hi => by
        have small := mem_range.mp hi
        refine mul_le_mul_of_nonneg_left ?_ (p.nonneg i)
        rcases le_or_gt i h with le | gt
        · have := ih (h - i) (by omega)
          rw [Nat.cast_sub le] at this
          exact this.trans (mul_le_mul_of_nonneg_right
            (pow_le_pow_of_le_one p.sum_nonneg p.le_one (by omega)) pos)
        · have := start (i - h) (by omega)
          rw [Nat.cast_sub gt.le, neg_sub] at this
          rwa [Nat.div_eq_of_lt (by omega), pow_zero, one_mul]
      have total := Finset.sum_le_sum each
      rw [← Finset.sum_mul, p.sum] at total
      rw [Nat.cast_succ, p.step, show (h + 1 + 21) / 22 = h / 22 + 1 by omega, pow_succ']
      linarith

/-- Adding up a series that lags by `i` days: `i + 1` old values come in, the `i + 1` newest are not there yet. -/
theorem sum_lagged (f : ℤ → ℝ) (i n : ℕ) :
    ∑ k ∈ range n, f (k - i)
      = ∑ k ∈ range n, f (k + 1) + ∑ j ∈ range (i + 1), f (-(j : ℤ)) - ∑ j ∈ range (i + 1), f (n - j) := by
  induction n with
  | zero => simp
  | succ n ih =>
    have shift : ∑ j ∈ range (i + 1), f ((n + 1 : ℕ) - j) = f (n + 1) + ∑ j ∈ range (i + 1), f (n - j) - f (n - i) := by
      rw [Finset.sum_range_succ', Finset.sum_range_succ (fun j : ℕ => f (n - j))]
      have : ∀ j : ℕ, f ((n + 1 : ℕ) - (j + 1 : ℕ)) = f (n - j) := fun j => by congr 1; push_cast; ring
      simp only [this]
      push_cast
      simp
      ring
    rw [Finset.sum_range_succ (fun k : ℕ => f (k - i)), ih, shift, Finset.sum_range_succ (fun k : ℕ => f (k + 1))]
    ring

/-- The sum of all later values of a path, from the 22 it starts with: each weight takes the values that it still has to pass. -/
theorem Path.hasSum (p : Path w s g) (stable : s < 1) :
    HasSum (fun k : ℕ => g (k + 1)) ((∑ i ∈ range 22, w i * ∑ j ∈ range (i + 1), g (-(j : ℤ))) / (1 - s)) := by
  have room : 0 < 1 - s := by linarith
  have bound : Summable fun k : ℕ => |g (k + 1)| := by
    refine summable_of_sum_range_le (c := (∑ i ∈ range 22, w i * ∑ j ∈ range (i + 1), |g (-(j : ℤ))|) / (1 - s))
      (fun _ => abs_nonneg _) fun n => ?_
    rw [le_div_iff₀ room]
    have one : ∑ k ∈ range n, |g (k + 1)| ≤ ∑ i ∈ range 22, w i * ∑ k ∈ range n, |g (k - i)| := by
      simp only [Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_le_sum fun k _ => ?_
      rw [p.step]
      refine (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum fun i _ => ?_)
      rw [abs_mul, abs_of_nonneg (p.nonneg i)]
    have two : ∑ i ∈ range 22, w i * ∑ k ∈ range n, |g (k - i)|
        ≤ ∑ i ∈ range 22, w i * (∑ k ∈ range n, |g (k + 1)| + ∑ j ∈ range (i + 1), |g (-(j : ℤ))|) := by
      refine Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left ?_ (p.nonneg i)
      rw [sum_lagged fun z => |g z|]
      exact sub_le_self _ (Finset.sum_nonneg fun _ _ => abs_nonneg _)
    simp only [mul_add, Finset.sum_add_distrib, ← Finset.sum_mul, p.sum] at two
    linarith
  have all : Summable fun k : ℕ => g (k + 1) := bound.of_abs
  rw [all.hasSum_iff_tendsto_nat]
  have gone : Tendsto (fun n : ℕ => g n) atTop (𝓝 0) :=
    (tendsto_add_atTop_iff_nat (f := fun n : ℕ => g n) 1).1 (by simpa using all.tendsto_atTop_zero)
  have exact (n : ℕ) : ∑ k ∈ range n, g (k + 1)
      = (∑ i ∈ range 22, w i * ∑ j ∈ range (i + 1), g (-(j : ℤ))
        - ∑ i ∈ range 22, w i * ∑ j ∈ range (i + 1), g (n - j)) / (1 - s) := by
    rw [eq_div_iff room.ne']
    have : ∑ k ∈ range n, g (k + 1) = ∑ i ∈ range 22, w i * ∑ k ∈ range n, g (k - i) := by
      simp only [Finset.mul_sum]
      rw [Finset.sum_comm]
      exact Finset.sum_congr rfl fun k _ => p.step k
    simp only [sum_lagged g, mul_add, mul_sub, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.sum_mul, p.sum] at this
    linarith
  have last (j : ℕ) : Tendsto (fun n : ℕ => g (n - j)) atTop (𝓝 0) := by
    refine (tendsto_add_atTop_iff_nat (f := fun n : ℕ => g (n - j)) j).1 ?_
    simpa using gone
  have rest : Tendsto (fun n : ℕ => ∑ i ∈ range 22, w i * ∑ j ∈ range (i + 1), g (n - j)) atTop (𝓝 0) := by
    simpa using tendsto_finsetSum (range 22) fun i _ =>
      (tendsto_finsetSum (range (i + 1)) fun j _ => last j).const_mul (w i)
  simp only [exact]
  simpa using (rest.const_sub _).div_const (1 - s)

variable {P : Measure Ω} [IsProbabilityMeasure P] {M : Market Ω}

/-- **An autoregression with three steps.** The regression weights each of the last 22 days by `Market.weight`. -/
theorem regression_eq_sum (M : Market Ω) (t : ℤ) (ω : Ω) :
    M.regression t ω = M.constant + ∑ i ∈ range 22, M.weight i * M.rv (t - i) ω := by
  simp [Market.regression, average, Market.weight, Finset.sum_range_succ]
  ring

theorem weight_sum (M : Market Ω) : ∑ i ∈ range 22, M.weight i = M.total := by
  simp [Market.weight, Market.total, Finset.sum_range_succ]
  ring

/-- The forecast for `h + 1` days is the regression on the forecasts for the days before. -/
theorem forecast_step (h : Cascade P M) (t : ℤ) (k : ℕ) :
    M.forecast P t (t + (k + 1)) =ᵐ[P] fun ω =>
      M.constant + ∑ i ∈ range 22, M.weight i * M.forecast P t (t + (k - i)) ω := by
  have tower := condExp_condExp_of_le (μ := P) (f := M.rv (t + k + 1))
    (M.known.mono (show t ≤ t + k by omega)) (M.known.le (t + k))
  have inner : P[P[M.rv (t + k + 1) | M.known (t + k)] | M.known t]
      =ᵐ[P] P[(fun _ => M.constant) + ∑ i ∈ range 22, M.weight i • M.rv (t + k - i) | M.known t] := by
    refine condExp_congr_ae ((cascade_is_a_regression h (t + k)).trans (ae_of_all _ fun ω => ?_))
    simp [regression_eq_sum]
  have sum_int : ∀ i ∈ range 22, Integrable (M.weight i • M.rv (t + k - i)) P := fun i _ => (h.rv_int _).smul _
  have each : ∀ᵐ ω ∂P, ∀ i : ℕ,
      (P[M.weight i • M.rv (t + k - i) | M.known t]) ω = M.weight i * (P[M.rv (t + k - i) | M.known t]) ω := by
    rw [ae_all_iff]
    intro i
    filter_upwards [condExp_smul (μ := P) (M.weight i) (M.rv (t + k - i)) (M.known t)] with ω e
    simpa using e
  filter_upwards [tower, inner, condExp_add (integrable_const M.constant) (integrable_finsetSum' _ sum_int) (M.known t),
    condExp_finsetSum sum_int (M.known t), each] with ω h₁ h₂ h₃ h₄ h₅
  rw [Market.forecast, show t + ((k : ℤ) + 1) = t + k + 1 by ring, ← h₁, h₂, h₃, Pi.add_apply, h₄,
    condExp_const (M.known.le t)]
  simp only [Finset.sum_apply, h₅, Market.forecast]
  refine congrArg _ (Finset.sum_congr rfl fun i _ => ?_)
  rw [show t + ((k : ℤ) - i) = t + k - i by ring]

/-- Distance of the forecast from the mean, day after day. -/
theorem forecast_path (h : Cascade P M) (nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM) (stable : M.total < 1) (t : ℤ) :
    ∀ᵐ ω ∂P, Path M.weight M.total fun k => M.forecast P t (t + k) ω - M.mean := by
  have all : ∀ᵐ ω ∂P, ∀ k : ℕ, M.forecast P t (t + (k + 1)) ω
      = M.constant + ∑ i ∈ range 22, M.weight i * M.forecast P t (t + (k - i)) ω := by
    rw [ae_all_iff]
    exact fun k => forecast_step h t k
  filter_upwards [all] with ω step
  refine ⟨fun i => ?_, weight_sum M, stable.le, fun k => ?_⟩
  · obtain ⟨d, w, m⟩ := nonneg
    unfold Market.weight
    positivity
  · have fixed : M.constant = M.mean * (1 - M.total) := by
      rw [Market.mean, div_mul_cancel₀ _ (by linarith)]
    simp only [step k, mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul, weight_sum, fixed]
    ring

/-- What has already happened is known. -/
theorem forecast_past (h : Cascade P M) (t : ℤ) (i : ℕ) : M.forecast P t (t + -(i : ℤ)) = M.rv (t - i) := by
  rw [Market.forecast, ← sub_eq_add_neg]
  exact condExp_of_stronglyMeasurable (M.known.le t) ((h.seen _).mono (M.known.mono (by omega))) (h.rv_int _)

/-- **Long but finite memory.** Let `s < 1` be the sum of the three weights. If volatility was between
`near` and `far` above its mean on each of the last 22 days, the forecast for `k` days ahead is still at least
`s ^ k * near` and at most `s ^ ⌈k / 22⌉ * far` above it. So the model forgets no faster than an
autoregression that puts the whole weight `s` on yesterday, and at most 22 times more slowly. -/
theorem memory_between_two_bounds (h : Cascade P M) (nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM)
    (stable : M.total < 1) (t : ℤ) :
    ∀ᵐ ω ∂P, ∀ near far : ℝ, 0 ≤ near →
      (∀ i : ℕ, i < 22 → near ≤ M.rv (t - i) ω - M.mean ∧ M.rv (t - i) ω - M.mean ≤ far) →
      ∀ k : ℕ, M.total ^ k * near ≤ M.forecast P t (t + k) ω - M.mean ∧
        M.forecast P t (t + k) ω - M.mean ≤ M.total ^ ((k + 21) / 22) * far := by
  filter_upwards [forecast_path h nonneg stable t] with ω path near far pos start k
  have far_pos : 0 ≤ far := pos.trans ((start 0 (by norm_num)).1.trans (start 0 (by norm_num)).2)
  exact ⟨path.floor pos (fun i hi => by simpa only [forecast_past h] using (start i hi).1) k,
    path.ceiling far_pos (fun i hi => by simpa only [forecast_past h] using (start i hi).2) k⟩

/-- **No true long memory: how much volatility is still to come.** Add up over all later days how far the forecast is above its mean
(below counts as negative). If no weight is negative and their sum is below one, this total is finite whatever happened, is
`Market.stillToCome` of the last 22 days, and the forecast returns to the mean. In a true long-memory model a single shock already
adds an infinite total. Weights that change, or a mean that moves, are outside the model. -/
theorem memory_is_finite (h : Cascade P M) (nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM) (stable : M.total < 1) (t : ℤ) :
    ∀ᵐ ω ∂P, HasSum (fun k : ℕ => M.forecast P t (t + (k + 1)) ω - M.mean) (M.stillToCome fun i => M.rv (t - i) ω - M.mean) ∧
      Tendsto (fun k : ℕ => M.forecast P t (t + k) ω) atTop (𝓝 M.mean) := by
  filter_upwards [forecast_path h nonneg stable t] with ω path
  have later := path.hasSum stable
  refine ⟨?_, ?_⟩
  · convert later using 1
    rw [Market.stillToCome_eq]
    simp only [forecast_past h]
  · have gone := (tendsto_add_atTop_iff_nat (f := fun k : ℕ => M.forecast P t (t + k) ω - M.mean) 1).1
      (by simpa using later.summable.tendsto_atTop_zero)
    simpa using gone.add_const M.mean

/-- **Yesterday alone forgets fast.** If the daily traders ignore the others, the model is the first-order
autoregression, and after `k` days exactly the share `φ ^ k` of a distance from the mean is left. -/
theorem yesterday_alone_forgets (h : Cascade P M) (alone : M.γD = 0) (stable : M.φD ≠ 1) (t : ℤ) :
    ∀ᵐ ω ∂P, ∀ k : ℕ, M.forecast P t (t + k) ω - M.mean = M.φD ^ k * (M.rv t ω - M.mean) := by
  have all : ∀ᵐ ω ∂P, ∀ k : ℕ, M.forecast P t (t + (k + 1)) ω
      = M.constant + ∑ i ∈ range 22, M.weight i * M.forecast P t (t + (k - i)) ω := by
    rw [ae_all_iff]
    exact fun k => forecast_step h t k
  filter_upwards [all] with ω step k
  have fixed : M.constant = M.mean * (1 - M.φD) := by
    have total : M.total = M.φD := by simp [Market.total, Market.βD, Market.βW, Market.βM, alone]
    rw [Market.mean, total, div_mul_cancel₀ _ (sub_ne_zero.mpr stable.symm)]
  induction k with
  | zero => simpa using congrArg (fun f => f ω - M.mean) (forecast_past h t 0)
  | succ k ih =>
    have one := step k
    simp only [Market.weight, Market.βD, Market.βW, Market.βM, alone, zero_mul, zero_div, ite_self, add_zero, ite_mul,
      Finset.sum_ite_eq', mem_range, Nat.ofNat_pos, ite_true, Nat.cast_zero, sub_zero] at one
    rw [Nat.cast_succ, one, fixed, pow_succ', mul_assoc, ← ih]
    ring

end Memory

/-! ### The assumptions are possible together -/

/-- With such weights there is a share `l`: if it is left of the distance from the mean every day, the regression is exact. -/
theorem steady_decay {D W B : ℝ} (day : 0 ≤ D) (week : 0 ≤ W) (month : 0 < B) (stable : D + W + B < 1) :
    ∃ l : ℝ, 0 < l ∧ D + W * ((∑ i ∈ range 5, l⁻¹ ^ i) / 5) + B * ((∑ i ∈ range 22, l⁻¹ ^ i) / 22) = l := by
  let f : ℝ → ℝ := fun l => D + W * ((∑ i ∈ range 5, l⁻¹ ^ i) / 5) + B * ((∑ i ∈ range 22, l⁻¹ ^ i) / 22) - l
  have low : 0 < B / 22 := by positivity
  have smooth : ContinuousOn f (Set.Icc (B / 22) 1) := by
    have inverse : ContinuousOn (fun l : ℝ => l⁻¹) (Set.Icc (B / 22) 1) :=
      continuousOn_id.inv₀ fun l hl => (low.trans_le hl.1).ne'
    fun_prop
  have at_one : f 1 ≤ 0 := by simp [f]; linarith
  have at_low : 0 ≤ f (B / 22) := by
    have positive : 0 < (B / 22)⁻¹ := inv_pos.2 low
    have one : (B / 22)⁻¹ ≤ ∑ i ∈ range 22, (B / 22)⁻¹ ^ i := by
      simpa using single_le_sum (f := fun i : ℕ => (B / 22)⁻¹ ^ i) (fun i _ => (pow_pos positive i).le)
        (mem_range.2 (by norm_num : 1 < 22))
    have weekly : 0 ≤ W * ((∑ i ∈ range 5, (B / 22)⁻¹ ^ i) / 5) :=
      mul_nonneg week (div_nonneg (sum_nonneg fun i _ => (pow_pos positive i).le) (by norm_num))
    have monthly := mul_le_mul_of_nonneg_left one low.le
    rw [mul_inv_cancel₀ low.ne'] at monthly
    simp only [f]
    linarith
  obtain ⟨l, inside, zero⟩ := intermediate_value_Icc' (show B / 22 ≤ 1 by linarith) smooth ⟨at_one, at_low⟩
  exact ⟨l, low.trans_le inside.1, by simp only [f] at zero; linarith⟩

/-- Take any three weights of which none is negative, that of the month is above zero and the sum is below one. There is a market with these
weights in which all assumptions hold and volatility is above its mean on every day. So the theorems are not empty, even with measured weights. -/
theorem assumptions_are_possible (P : Measure Ω) [IsProbabilityMeasure P] {D W B : ℝ} (day : 0 ≤ D) (week : 0 ≤ W)
    (month : 0 < B) (stable : D + W + B < 1) :
    ∃ M : Market Ω, Cascade P M ∧ (M.βD = D ∧ M.βW = W ∧ M.βM = B) ∧ ∀ t ω, M.mean < M.rv t ω := by
  obtain ⟨l, positive, decay⟩ := steady_decay day week month stable
  let M : Market Ω :=
    { cD := 1 - (D + W + B), cW := 0, cM := 0, φD := D, φW := W, φM := B, γD := 1, γW := 1, known := Filtration.const ℤ m0 le_rfl
      rv := fun t _ => 1 + l ^ t, newsD := fun _ _ => 0, newsW := fun _ _ => 0, newsM := fun _ _ => 0, error := fun _ _ => 0 }
  have constant (c : ℝ) (t : ℤ) : P[fun _ => c | M.known t] = fun _ => c := condExp_const (M.known.le t) c
  have zero (t : ℤ) : P[(fun _ => 0 : Ω → ℝ) | M.known t] =ᵐ[P] 0 := by rw [constant]; rfl
  have finite (c : ℝ) : Integrable (fun _ => c : Ω → ℝ) P := integrable_const c
  have mean (n : ℕ) (pos : 0 < n) (t : ℤ) : average n M.rv t = fun _ => 1 + l ^ t * ((∑ i ∈ range n, l⁻¹ ^ i) / n) := by
    funext ω
    have each (i : ℕ) : l ^ (t - i) = l ^ t * l⁻¹ ^ i := by rw [zpow_sub₀ positive.ne', zpow_natCast, inv_pow, div_eq_mul_inv]
    have : (n : ℝ) ≠ 0 := by exact_mod_cast pos.ne'
    simp only [average, M, each, sum_add_distrib, ← mul_sum]
    simp
    field_simp
  have month (t : ℤ) : M.nextMonth t = fun _ => 0 + B * (1 + l ^ t * ((∑ i ∈ range 22, l⁻¹ ^ i) / (22 : ℕ))) + 0 := by
    funext ω; rw [Market.nextMonth, mean 22 (by norm_num)]
  have week (t : ℤ) : M.nextWeek P t = fun _ => 0 + W * (1 + l ^ t * ((∑ i ∈ range 5, l⁻¹ ^ i) / (5 : ℕ)))
      + 1 * (0 + B * (1 + l ^ t * ((∑ i ∈ range 22, l⁻¹ ^ i) / (22 : ℕ))) + 0) + 0 := by
    funext ω; rw [Market.nextWeek, month, constant, mean 5 (by norm_num)]
  refine ⟨M, ⟨fun _ => stronglyMeasurable_const, fun _ => finite _, fun _ => finite _, fun _ => finite _, fun _ => finite _,
    fun _ => finite _, zero, zero, zero, zero, fun t => ae_of_all _ fun ω => ?_⟩, ⟨rfl, ?_, ?_⟩, fun t ω => ?_⟩
  · simp only [Market.nextDay, week, constant]
    change 1 + l ^ (t + 1) = 1 - (D + W + B) + D * (1 + l ^ t) + 1 * _ + 0 - 0
    rw [zpow_add_one₀ positive.ne']
    push_cast
    linear_combination (-l ^ t) * decay
  · simp [Market.βW, M]
  · simp [Market.βM, M]
  · have : M.mean = 1 := by
      have : (1 - (D + W + B)) ≠ 0 := by linarith
      simp [Market.mean, Market.constant, Market.total, Market.βD, Market.βW, Market.βM, M, this]
    rw [this]
    have : 0 < l ^ t := zpow_pos positive t
    change 1 < 1 + l ^ t
    linarith

end Har
