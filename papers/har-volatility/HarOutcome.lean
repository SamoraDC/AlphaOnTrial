module

public import Har

/-!
# Corsi (2009) after the sample: a wild day adds as much as before, a wild month is forgotten sooner

After 2007 the regression gave less weight to the month and more to the day, while the three weights added up to almost the same number. In the
model this sum alone decides how much of a month of wild days is still expected tomorrow, and how much one wild day adds to all later forecasts
together. How long the effect of the wild month lasts also depends on how old the days are that carry the weight, and they became younger. This
fits what we measured: tomorrow is forecast as well as before, while the longer averages save less two weeks ahead. It does not prove those two
numbers. The weights are estimates, here taken as exact and constant, and nothing here says why they moved.
-/

@[expose] public section

open MeasureTheory Finset

namespace HarOutcome

variable {Ω : Type*} [m0 : MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P] {M : Har.Market Ω}

omit [IsProbabilityMeasure P] in
theorem weight_nonneg (nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM) (i : ℕ) : 0 ≤ M.weight i := by
  obtain ⟨d, w, m⟩ := nonneg
  unfold Har.Market.weight
  positivity

/-- The more volatility on any of the last 22 days, the more is still to come. -/
theorem stillToCome_mono (nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM) (stable : M.total < 1) {x y : ℕ → ℝ}
    (le : ∀ i < 22, x i ≤ y i) : M.stillToCome x ≤ M.stillToCome y := by
  rw [Har.Market.stillToCome_eq, Har.Market.stillToCome_eq]
  refine div_le_div_of_nonneg_right (sum_le_sum fun i hi => mul_le_mul_of_nonneg_left
    (sum_le_sum fun j hj => le j ?_) (weight_nonneg nonneg i)) (by linarith)
  have := mem_range.1 hi; have := mem_range.1 hj; omega

/-- The part of the newest day, and the rest. -/
theorem stillToCome_newest (M : Har.Market Ω) (x : ℕ → ℝ) :
    M.stillToCome x = M.total / (1 - M.total) * x 0 + M.stillToCome fun i => if i = 0 then 0 else x i := by
  simp only [Har.Market.stillToCome, Har.Market.total, sum_range_succ', sum_range_zero]
  norm_num
  ring

/-- The same distance on all 22 days. -/
theorem stillToCome_level (M : Har.Market Ω) (level : ℝ) :
    M.stillToCome (fun _ => level) = (M.βD + 3 * M.βW + 11.5 * M.βM) / (1 - M.total) * level := by
  simp only [Har.Market.stillToCome, ← sum_mul]
  norm_num [sum_range_succ]
  ring

/-- **One day against a whole month.** Add up over all later days how far the forecast is above its mean. Today's distance from the mean
enters this total with the factor `s / (1 - s)`, where `s` is the sum of the weights, however they are divided among day, week and month;
the rest depends on the days before today only. If volatility was between `near` and `far` above the mean on each of 22 days, the division
matters: the weight of the day counts once, that of the week 3 times and that of the month 11.5 times, the average age of the days in each
average, today counted as 1. -/
theorem a_day_and_a_month (h : Har.Cascade P M) (nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM) (stable : M.total < 1) (t : ℤ) :
    ∀ᵐ ω ∂P, ∑' k : ℕ, (M.forecast P t (t + (k + 1)) ω - M.mean)
        = M.total / (1 - M.total) * (M.rv t ω - M.mean)
          + M.stillToCome (fun i => if i = 0 then 0 else M.rv (t - i) ω - M.mean) ∧
      ∀ near far : ℝ, (∀ i : ℕ, i < 22 → near ≤ M.rv (t - i) ω - M.mean ∧ M.rv (t - i) ω - M.mean ≤ far) →
        (M.βD + 3 * M.βW + 11.5 * M.βM) / (1 - M.total) * near ≤ ∑' k : ℕ, (M.forecast P t (t + (k + 1)) ω - M.mean) ∧
          ∑' k : ℕ, (M.forecast P t (t + (k + 1)) ω - M.mean) ≤ (M.βD + 3 * M.βW + 11.5 * M.βM) / (1 - M.total) * far := by
  filter_upwards [Har.memory_is_finite h nonneg stable t] with ω sum
  rw [sum.1.tsum_eq]
  refine ⟨by simpa using stillToCome_newest M fun i => M.rv (t - i) ω - M.mean, fun near far start => ?_⟩
  rw [← stillToCome_level, ← stillToCome_level]
  exact ⟨stillToCome_mono nonneg stable fun i hi => (start i hi).1, stillToCome_mono nonneg stable fun i hi => (start i hi).2⟩

/-! ### A path that starts with 22 equal days -/

/-- What is left of a distance from the mean that was the same on each of the last 22 days: the regression, repeated `h` times,
newest value first. Values older than the list are 1. -/
def shares {K : Type*} [CommRing K] (w : ℕ → K) : ℕ → List K
  | 0 => [1]
  | h + 1 => (∑ i ∈ range 22, w i * (shares w h).getD i 1) :: shares w h

/-- The share left `i` days before day `h`. -/
def left {K : Type*} [CommRing K] (w : ℕ → K) (h i : ℕ) : K := (shares w h).getD i 1

section Left

theorem left_start {K : Type*} [CommRing K] {w : ℕ → K} (i : ℕ) : left w 0 i = 1 := by cases i <;> simp [left, shares]

theorem left_new {K : Type*} [CommRing K] {w : ℕ → K} (h : ℕ) : left w (h + 1) 0 = ∑ i ∈ range 22, w i * left w h i := by
  simp [left, shares]

theorem left_old {K : Type*} [CommRing K] {w : ℕ → K} (h i : ℕ) : left w (h + 1) (i + 1) = left w h i := by simp [left, shares]

/-- Lean computes with fractions; the result is the same for real numbers. -/
theorem left_cast (w : ℕ → ℚ) (h : ℕ) : ∀ i, ((left w h i : ℚ) : ℝ) = left (fun i => (w i : ℝ)) h i := by
  induction h with
  | zero => intro i; simp [left_start]
  | succ h ih =>
    rintro (_ | i)
    · rw [left_new, left_new]; push_cast; exact sum_congr rfl fun i _ => by rw [ih i]
    · rw [left_old, left_old]; exact ih i

variable {w : ℕ → ℝ} {s : ℝ}

/-- If no weight is negative, no share that is left is negative. -/
theorem left_nonneg (pos : ∀ i, 0 ≤ w i) (h : ℕ) : ∀ i, 0 ≤ left w h i := by
  induction h with
  | zero => intro i; rw [left_start]; exact zero_le_one
  | succ h ih =>
    rintro (_ | i)
    · rw [left_new]; exact sum_nonneg fun i _ => mul_nonneg (pos i) (ih i)
    · rw [left_old]; exact ih i

/-- If the weights add up to at most one, less is left on every later day. -/
theorem left_falls (pos : ∀ i, 0 ≤ w i) (sum : ∑ i ∈ range 22, w i ≤ 1) (h : ℕ) : ∀ i, left w h i ≤ left w h (i + 1) := by
  induction h with
  | zero => intro i; simp [left_start]
  | succ h ih =>
    rintro (_ | i)
    · rw [left_old]
      rcases h with _ | h
      · simpa [left_new, left_start] using sum
      · rw [left_new, left_new]
        exact sum_le_sum fun i _ => mul_le_mul_of_nonneg_left ((ih i).trans_eq (left_old h i)) (pos i)
    · rw [left_old, left_old]; exact ih i

/-- A path that starts at `level` or above stays above the shares of `level`. -/
theorem left_le {g : ℤ → ℝ} (p : Har.Path w s g) {level : ℝ} (start : ∀ i < 22, level ≤ g (-(i : ℕ))) (h : ℕ) :
    ∀ i : ℕ, i < 22 → left w h i * level ≤ g (h - i) := by
  induction h with
  | zero => intro i hi; simpa [left_start] using start i hi
  | succ h ih =>
    rintro (_ | i) hi
    · rw [left_new, sum_mul]
      have : g ((h + 1 : ℕ) - (0 : ℕ)) = ∑ i ∈ range 22, w i * g (h - i) := by simpa using p.step h
      rw [this]
      refine sum_le_sum fun i hi => ?_
      rw [mul_assoc]
      exact mul_le_mul_of_nonneg_left (ih i (mem_range.1 hi)) (p.nonneg i)
    · rw [left_old]
      have : ((h + 1 : ℕ) : ℤ) - (i + 1 : ℕ) = h - i := by push_cast; ring
      rw [this]
      exact ih i (by omega)

/-- A path that starts at `level` or below stays below them. -/
theorem le_left {g : ℤ → ℝ} (p : Har.Path w s g) {level : ℝ} (start : ∀ i < 22, g (-(i : ℕ)) ≤ level) (h : ℕ) :
    ∀ i : ℕ, i < 22 → g (h - i) ≤ left w h i * level := by
  have mirrored : Har.Path w s fun k => -g k :=
    ⟨p.nonneg, p.sum, p.le_one, fun k => by rw [p.step k, ← sum_neg_distrib]; simp⟩
  intro i hi
  have := left_le mirrored (level := -level) (fun i hi => neg_le_neg (start i hi)) h i hi
  linarith

end Left

/-- The regression repeated in one market: three weights and three averages. -/
theorem left_market (M : Har.Market Ω) (h : ℕ) :
    left M.weight (h + 1) 0 = M.βD * left M.weight h 0 + M.βW * ((∑ i ∈ range 5, left M.weight h i) / 5)
      + M.βM * ((∑ i ∈ range 22, left M.weight h i) / 22) := by
  rw [left_new]
  simp [Har.Market.weight, sum_range_succ]
  ring

variable {Ω' : Type*} [m0' : MeasurableSpace Ω'] {P' : Measure Ω'} [IsProbabilityMeasure P'] {M' : Har.Market Ω'}

/-- Less is left when the weight sits on younger days, because after 22 equal days what is left falls from day to day. -/
theorem left_younger (nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM) (nonneg' : 0 ≤ M'.βD ∧ 0 ≤ M'.βW ∧ 0 ≤ M'.βM)
    (stable : M.total < 1) (sum : M'.total ≤ M.total) (day : M.βD ≤ M'.βD) (month : M'.βM ≤ M.βM) (h : ℕ) :
    ∀ i, left M'.weight h i ≤ left M.weight h i := by
  induction h with
  | zero => intro i; simp [left_start]
  | succ h ih =>
    rintro (_ | i)
    · rw [left_market, left_market]
      have falls := left_falls (weight_nonneg nonneg) ((Har.weight_sum M).le.trans stable.le) h
      have older : Monotone (left M.weight h) := monotone_nat_of_le_succ falls
      have pos := left_nonneg (weight_nonneg nonneg) h
      have week : (∑ i ∈ range 5, left M'.weight h i) / 5 ≤ (∑ i ∈ range 5, left M.weight h i) / 5 := by
        gcongr with i; exact ih i
      have whole : (∑ i ∈ range 22, left M'.weight h i) / 22 ≤ (∑ i ∈ range 22, left M.weight h i) / 22 := by
        gcongr with i; exact ih i
      have first : left M.weight h 0 ≤ (∑ i ∈ range 5, left M.weight h i) / 5 := by
        rw [le_div_iff₀ (by norm_num)]
        have := card_nsmul_le_sum (range 5) (left M.weight h) _ fun i _ => older (Nat.zero_le i)
        simp at this; linarith
      have second : (∑ i ∈ range 5, left M.weight h i) / 5 ≤ (∑ i ∈ range 22, left M.weight h i) / 22 := by
        have low := sum_le_card_nsmul (range 5) (left M.weight h) (left M.weight h 5) fun i hi => older (mem_range.1 hi).le
        have high := card_nsmul_le_sum (range 17) (fun i => left M.weight h (5 + i)) (left M.weight h 5) fun i _ => older (by omega)
        rw [show 22 = 5 + 17 from rfl, sum_range_add]
        simp at low high ⊢
        linarith
      have some : 0 ≤ (∑ i ∈ range 5, left M.weight h i) / 5 := div_nonneg (sum_nonneg fun i _ => pos i) (by norm_num)
      have a := mul_le_mul_of_nonneg_left (ih 0) nonneg'.1
      have b := mul_le_mul_of_nonneg_left week nonneg'.2.1
      have c := mul_le_mul_of_nonneg_left whole nonneg'.2.2
      have d := mul_nonneg (sub_nonneg.2 day) (sub_nonneg.2 first)
      have e := mul_nonneg (sub_nonneg.2 month) (sub_nonneg.2 second)
      have f := mul_nonneg (sub_nonneg.2 sum) some
      simp only [Har.Market.total] at f
      linarith
    · rw [left_old, left_old]; exact ih i

/-- **Weight on younger days forgets sooner, at every horizon.** Two markets of the model, for example before and after a change. The
second gives no less weight to the day, no more to the month and no more to all three together. If volatility was at least `level`
above its mean on each of 22 days in the first and at most `level` in the second, then for no later day is the forecast of the second
further above its mean than that of the first. -/
theorem younger_weights_forget_faster (h : Har.Cascade P M) (h' : Har.Cascade P' M') (nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM)
    (nonneg' : 0 ≤ M'.βD ∧ 0 ≤ M'.βW ∧ 0 ≤ M'.βM) (stable : M.total < 1) (sum : M'.total ≤ M.total) (day : M.βD ≤ M'.βD)
    (month : M'.βM ≤ M.βM) (t t' : ℤ) :
    ∀ᵐ ω ∂P, ∀ᵐ ω' ∂P', ∀ level : ℝ, 0 ≤ level → (∀ i : ℕ, i < 22 → level ≤ M.rv (t - i) ω - M.mean) →
      (∀ i : ℕ, i < 22 → M'.rv (t' - i) ω' - M'.mean ≤ level) →
      ∀ k : ℕ, M'.forecast P' t' (t' + k) ω' - M'.mean ≤ M.forecast P t (t + k) ω - M.mean := by
  filter_upwards [Har.forecast_path h nonneg stable t] with ω path
  filter_upwards [Har.forecast_path h' nonneg' (sum.trans_lt stable) t'] with ω' path' level pos start start' k
  have low := left_le path (fun i hi => by simpa only [Har.forecast_past h] using start i hi) k 0 (by norm_num)
  have high := le_left path' (fun i hi => by simpa only [Har.forecast_past h'] using start' i hi) k 0 (by norm_num)
  have between := mul_le_mul_of_nonneg_right (left_younger nonneg nonneg' stable sum day month k 0) pos
  simp only [Nat.cast_zero, sub_zero] at low high
  linarith

/-! ### The measured weights -/

-- measured: series[Volatility from = Fund, five-minute returns; Numbers = Ours, in sample][Weight of the day]
def dayBefore : ℚ := 0.389717
-- measured: series[Volatility from = Fund, five-minute returns; Numbers = Ours, in sample][Weight of the week]
def weekBefore : ℚ := 0.28925
-- measured: series[Volatility from = Fund, five-minute returns; Numbers = Ours, in sample][Weight of the month]
def monthBefore : ℚ := 0.256514
-- measured: series[Volatility from = Fund, five-minute returns; Numbers = After the sample][Weight of the day]
def dayAfter : ℚ := 0.502356
-- measured: series[Volatility from = Fund, five-minute returns; Numbers = After the sample][Weight of the week]
def weekAfter : ℚ := 0.341534
-- measured: series[Volatility from = Fund, five-minute returns; Numbers = After the sample][Weight of the month]
def monthAfter : ℚ := 0.0922789

/-- The weight of each of the last 22 days, as in `Har.Market.weight`, for numbers that Lean can compute with. -/
def daily (D W M : ℚ) (i : ℕ) : ℚ := (if i = 0 then D else 0) + (if i < 5 then W / 5 else 0) + M / 22

theorem daily_cast {D W B : ℚ} (day : M.βD = D) (week : M.βW = W) (month : M.βM = B) :
    (fun i => (daily D W B i : ℝ)) = M.weight := by
  funext i
  simp only [daily, Har.Market.weight, day, week, month]
  split_ifs <;> push_cast <;> ring

/-- **What the shift did.** Take a market of the model with the weights from before August 2007 and one with those from after it. One more point of
volatility today adds 14.5 points to all later forecasts together in the first and 14.7 in the second, rounded to one decimal
(`a_day_and_a_month`). But after 22 days at least `level` above the mean the first still expects at least 70% of `level` twenty trading days later
and 65 times `level` in all. The second, after 22 days at most `level` above it, expects at most 60% and 41 times. The later sum is higher by
0.0007, so the previous theorem does not apply as it stands, and the numbers are computed. -/
theorem a_month_is_forgotten_sooner (h : Har.Cascade P M) (h' : Har.Cascade P' M')
    (before : M.βD = dayBefore ∧ M.βW = weekBefore ∧ M.βM = monthBefore)
    (after : M'.βD = dayAfter ∧ M'.βW = weekAfter ∧ M'.βM = monthAfter) (t t' : ℤ) :
    |M.total / (1 - M.total) - 14.5| < 0.05 ∧ |M'.total / (1 - M'.total) - 14.7| < 0.05
      ∧ (∀ᵐ ω ∂P, ∀ level : ℝ, 0 ≤ level → (∀ i : ℕ, i < 22 → level ≤ M.rv (t - i) ω - M.mean) →
        7 / 10 * level ≤ M.forecast P t (t + (20 : ℕ)) ω - M.mean
          ∧ 65 * level ≤ ∑' k : ℕ, (M.forecast P t (t + (k + 1)) ω - M.mean))
      ∧ ∀ᵐ ω ∂P', ∀ level : ℝ, 0 ≤ level → (∀ i : ℕ, i < 22 → M'.rv (t' - i) ω - M'.mean ≤ level) →
        M'.forecast P' t' (t' + (20 : ℕ)) ω - M'.mean ≤ 3 / 5 * level
          ∧ ∑' k : ℕ, (M'.forecast P' t' (t' + (k + 1)) ω - M'.mean) ≤ 41 * level := by
  obtain ⟨day, week, month⟩ := before
  obtain ⟨day', week', month'⟩ := after
  have total : M.total = 0.935481 := by
    rw [Har.Market.total, day, week, month]; norm_num [dayBefore, weekBefore, monthBefore]
  have total' : M'.total = 0.9361689 := by
    rw [Har.Market.total, day', week', month']; norm_num [dayAfter, weekAfter, monthAfter]
  have nonneg : 0 ≤ M.βD ∧ 0 ≤ M.βW ∧ 0 ≤ M.βM := by
    rw [day, week, month]; norm_num [dayBefore, weekBefore, monthBefore]
  have nonneg' : 0 ≤ M'.βD ∧ 0 ≤ M'.βW ∧ 0 ≤ M'.βM := by
    rw [day', week', month']; norm_num [dayAfter, weekAfter, monthAfter]
  have stable : M.total < 1 := by rw [total]; norm_num
  have stable' : M'.total < 1 := by rw [total']; norm_num
  have share : 7 / 10 ≤ left M.weight 20 0 := by
    have : (7 / 10 : ℚ) ≤ left (daily dayBefore weekBefore monthBefore) 20 0 := by decide +kernel
    rw [← daily_cast day week month, ← left_cast]
    simpa using (Rat.cast_le (K := ℝ)).2 this
  have share' : left M'.weight 20 0 ≤ 3 / 5 := by
    have : left (daily dayAfter weekAfter monthAfter) 20 0 ≤ (3 / 5 : ℚ) := by decide +kernel
    rw [← daily_cast day' week' month', ← left_cast]
    simpa using (Rat.cast_le (K := ℝ)).2 this
  refine ⟨by rw [total, abs_lt]; norm_num, by rw [total', abs_lt]; norm_num, ?_, ?_⟩
  · filter_upwards [Har.forecast_path h nonneg stable t, Har.memory_is_finite h nonneg stable t] with ω path sum level pos start
    have low := left_le path (fun i hi => by simpa only [Har.forecast_past h] using start i hi) 20 0 (by norm_num)
    have all := stillToCome_mono nonneg stable (x := fun _ => level) start
    rw [stillToCome_level, total, day, week, month] at all
    refine ⟨(mul_le_mul_of_nonneg_right share pos).trans (by simpa using low), ?_⟩
    rw [sum.1.tsum_eq]
    refine le_trans (mul_le_mul_of_nonneg_right ?_ pos) all
    norm_num [dayBefore, weekBefore, monthBefore]
  · filter_upwards [Har.forecast_path h' nonneg' stable' t', Har.memory_is_finite h' nonneg' stable' t'] with ω path sum level pos start
    have high := le_left path (fun i hi => by simpa only [Har.forecast_past h'] using start i hi) 20 0 (by norm_num)
    have all := stillToCome_mono nonneg' stable' (y := fun _ => level) start
    rw [stillToCome_level, total', day', week', month'] at all
    refine ⟨le_trans (by simpa using high) (mul_le_mul_of_nonneg_right share' pos), ?_⟩
    rw [sum.1.tsum_eq]
    refine all.trans (mul_le_mul_of_nonneg_right ?_ pos)
    norm_num [dayAfter, weekAfter, monthAfter]

/-- Both markets exist, with volatility above its mean on every day. -/
example (P : Measure Ω) [IsProbabilityMeasure P] :
    (∃ M : Har.Market Ω, Har.Cascade P M ∧ (M.βD = dayBefore ∧ M.βW = weekBefore ∧ M.βM = monthBefore)
        ∧ ∀ t ω, M.mean < M.rv t ω) ∧
      ∃ M : Har.Market Ω, Har.Cascade P M ∧ (M.βD = dayAfter ∧ M.βW = weekAfter ∧ M.βM = monthAfter)
        ∧ ∀ t ω, M.mean < M.rv t ω :=
  ⟨Har.assumptions_are_possible P (by norm_num [dayBefore]) (by norm_num [weekBefore]) (by norm_num [monthBefore])
      (by norm_num [dayBefore, weekBefore, monthBefore]),
    Har.assumptions_are_possible P (by norm_num [dayAfter]) (by norm_num [weekAfter]) (by norm_num [monthAfter])
      (by norm_num [dayAfter, weekAfter, monthAfter])⟩

end HarOutcome
