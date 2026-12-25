module

public import BitcoinLeadLag
public import Mathlib.MeasureTheory.Integral.Bochner.SumMeasure

/-!
# Albers, Cucuringu, Howison and Shestopaloff (2021) on later days: a good forecast of a move that is too small

The next half second of a slow Bitcoin contract can still be forecast, and trading on the forecast still loses. The reason is not the quality of
the forecast. A forecast can never be worth more than the move that it forecasts, and the usual move of half a second is a small part of what a
round trip costs.

* `worth_at_most` bounds what any forecast is worth, by the average size of the move and by the square root of the best R² times its usual size.
* `best_rule_earns` and `pays_iff_forecast_beats_cost`: the best rule trades only while the forecast is larger than the cost, so some rule pays exactly
  when the forecast is that large at some moments.
* `can_pay_only_if` contains everything that a trader could change: trade more rarely, hold longer, trade cheaper, forecast better.
* `no_contract_pays` and `what_the_main_contract_needs` put our averages into it.

"Usual size" is the square root of the mean square. All measured numbers are in basis points and are averages over the later days.
-/

@[expose] public section

open MeasureTheory Finset BitcoinLeadLag

namespace BitcoinLeadLagOutcome

section General

variable {Ω : Type*} {known all : MeasurableSpace Ω} {P : Measure[all] Ω} [IsProbabilityMeasure P]

/-- Expected profit of the position `side` (at most one unit, long or short) while the price moves by `r`, when a round trip of one unit costs
`cost`. `∫ |side|` is the share of all moments in which the rule trades. -/
noncomputable def profit (P : Measure[all] Ω) (cost : ℝ) (side r : Ω → ℝ) : ℝ := ∫ ω, side ω * r ω ∂P - cost * ∫ ω, |side ω| ∂P

/-- **What a forecast is worth at most.** Whatever is known and whatever rule makes a position of at most one unit from it: before costs it earns no
more than the average absolute move, and no more than the square root of the best R² times the usual size of the move. -/
theorem worth_at_most (less : known ≤ all) {r side : Ω → ℝ} (r_square : MemLp r 2 P) (moves : 0 < ∫ ω, r ω ^ 2 ∂P)
    (informed : StronglyMeasurable[known] side) (unit : ∀ ω, |side ω| ≤ 1) :
    ∫ ω, side ω * r ω ∂P ≤ ∫ ω, |r ω| ∂P ∧ ∫ ω, side ω * r ω ∂P ≤ √(bestR2 known P r) * √(∫ ω, r ω ^ 2 ∂P) := by
  have side_square : MemLp side 2 P := .of_bound (informed.mono less).aestronglyMeasurable 1 (.of_forall unit)
  have product : Integrable (fun ω => side ω * r ω) P := side_square.integrable_mul r_square
  constructor
  · refine integral_mono product (r_square.integrable one_le_two).abs fun ω => ?_
    calc side ω * r ω ≤ |side ω * r ω| := le_abs_self _
      _ = |side ω| * |r ω| := abs_mul _ _
      _ ≤ 1 * |r ω| := mul_le_mul_of_nonneg_right (unit ω) (abs_nonneg _)
      _ = |r ω| := one_mul _
  · have known_part : 0 ≤ bestR2 known P r := div_nonneg (integral_nonneg fun ω => sq_nonneg _) moves.le
    have most : ∫ ω, side ω ^ 2 ∂P ≤ 1 := by
      have := integral_mono (μ := P) side_square.integrable_sq (integrable_const 1) fun ω => (sq_le_one_iff_abs_le_one _).2 (unit ω)
      simpa using this
    rw [← Real.sqrt_mul known_part]
    refine Real.le_sqrt_of_sq_le ((gain_is_bounded less r_square moves informed unit).trans ?_)
    exact mul_le_of_le_one_left (mul_nonneg known_part moves.le) most

/-- **What the best rule earns.** The best use of what is `known` trades only while the forecast `P[r|known]` is larger than the cost of a round trip, and
earns the average of what is left above the cost. No other rule with at most one unit earns more. -/
theorem best_rule_earns (less : known ≤ all) {r : Ω → ℝ} (r_int : Integrable r P) {cost : ℝ} (costly : 0 ≤ cost) :
    IsGreatest {gain | ∃ side : Ω → ℝ, StronglyMeasurable[known] side ∧ (∀ ω, |side ω| ≤ 1) ∧ gain = profit P cost side r}
      (∫ ω, max (|(P[r|known]) ω| - cost) 0 ∂P) := by
  set f := P[r|known] with f_def
  have f_int : Integrable f P := integrable_condExp
  have f_known : StronglyMeasurable[known] f := stronglyMeasurable_condExp
  have left_over : Integrable (fun ω => max (|f ω| - cost) 0) P := (f_int.abs.sub (integrable_const cost)).pos_part
  have same {side : Ω → ℝ} (informed : StronglyMeasurable[known] side) (unit : ∀ ω, |side ω| ≤ 1) :
      Integrable (fun ω => side ω * f ω - cost * |side ω|) P ∧ profit P cost side r = ∫ ω, (side ω * f ω - cost * |side ω|) ∂P := by
    have side_all := (informed.mono less).aestronglyMeasurable (μ := P)
    have product : Integrable (side * r) P := r_int.bdd_mul side_all (.of_forall unit)
    have forecast : Integrable (fun ω => side ω * f ω) P := f_int.bdd_mul side_all (.of_forall unit)
    have size : Integrable (fun ω => cost * |side ω|) P := ((MemLp.of_bound side_all 1 (.of_forall unit)).integrable le_rfl).abs.const_mul cost
    have pull : P[side * r|known] =ᵐ[P] side * f := condExp_mul_of_stronglyMeasurable_left informed product r_int
    refine ⟨forecast.sub size, ?_⟩
    rw [profit, integral_sub forecast size, integral_const_mul]
    congr 1
    calc ∫ ω, side ω * r ω ∂P = ∫ ω, (P[side * r|known]) ω ∂P := (integral_condExp less).symm
      _ = ∫ ω, side ω * f ω ∂P := integral_congr_ae pull
  constructor
  · set side : Ω → ℝ := fun ω => if cost < f ω then 1 else if f ω < -cost then -1 else 0 with side_def
    have informed : StronglyMeasurable[known] side :=
      .ite (measurableSet_lt measurable_const f_known.measurable) stronglyMeasurable_const
        (.ite (measurableSet_lt f_known.measurable measurable_const) stronglyMeasurable_const stronglyMeasurable_const)
    have unit (ω : Ω) : |side ω| ≤ 1 := by simp only [side_def]; split_ifs <;> norm_num
    refine ⟨side, informed, unit, ?_⟩
    rw [(same informed unit).2]
    refine integral_congr_ae (.of_forall fun ω => ?_)
    simp only [side_def]
    split_ifs with h k
    · rw [abs_of_pos (costly.trans_lt h), max_eq_left (by linarith)]; simp
    · rw [abs_of_neg (by linarith : f ω < 0), max_eq_left (by linarith)]; norm_num
    · rw [max_eq_right]; · simp
      rw [sub_nonpos, abs_le]; constructor <;> linarith
  · rintro _ ⟨side, informed, unit, rfl⟩
    rw [(same informed unit).2]
    refine integral_mono (same informed unit).1 left_over fun ω => ?_
    have a : side ω * f ω ≤ |side ω| * |f ω| := (le_abs_self _).trans (abs_mul _ _).le
    have b : |side ω| * (|f ω| - cost) ≤ |side ω| * max (|f ω| - cost) 0 := mul_le_mul_of_nonneg_left (le_max_left _ _) (abs_nonneg _)
    have c : |side ω| * max (|f ω| - cost) 0 ≤ 1 * max (|f ω| - cost) 0 := mul_le_mul_of_nonneg_right (unit ω) (le_max_right _ _)
    change side ω * f ω - cost * |side ω| ≤ max (|f ω| - cost) 0
    linarith

/-- **When a forecast can pay.** Some rule on what is `known` earns something after costs exactly when the forecast itself is larger than the cost of
a round trip at some moments. Its average quality does not decide this. -/
theorem pays_iff_forecast_beats_cost (less : known ≤ all) {r : Ω → ℝ} (r_int : Integrable r P) {cost : ℝ} (costly : 0 ≤ cost) :
    (∃ side : Ω → ℝ, StronglyMeasurable[known] side ∧ (∀ ω, |side ω| ≤ 1) ∧ 0 < profit P cost side r) ↔ ¬ ∀ᵐ ω ∂P, |(P[r|known]) ω| ≤ cost := by
  obtain ⟨⟨best, informed, unit, value⟩, most⟩ := best_rule_earns less r_int costly
  have left_over : Integrable (fun ω => max (|(P[r|known]) ω| - cost) 0) P := (integrable_condExp.abs.sub (integrable_const cost)).pos_part
  have nothing : ∫ ω, max (|(P[r|known]) ω| - cost) 0 ∂P = 0 ↔ ∀ᵐ ω ∂P, |(P[r|known]) ω| ≤ cost := by
    refine (integral_eq_zero_iff_of_nonneg (fun ω => le_max_right (|(P[r|known]) ω| - cost) 0) left_over).trans ?_
    exact Filter.eventually_congr (.of_forall fun ω => by simp)
  rw [← nothing]
  constructor
  · rintro ⟨side, si, su, pays⟩ zero
    exact absurd (most ⟨side, si, su, rfl⟩) (by rw [zero]; exact not_le.2 pays)
  · intro some_left
    exact ⟨best, informed, unit, value ▸ lt_of_le_of_ne (integral_nonneg fun ω => le_max_right _ _) (Ne.symm some_left)⟩

/-- No forecast explains more than everything. -/
theorem bestR2_le_one (less : known ≤ all) {r : Ω → ℝ} (r_square : MemLp r 2 P) (moves : 0 < ∫ ω, r ω ^ 2 ∂P) : bestR2 known P r ≤ 1 := by
  set f := P[r|known] with f_def
  have f_square : MemLp f 2 P := .condExp one_le_two r_square
  have rf : Integrable (f * r) P := f_square.integrable_mul r_square
  have pull : P[f * r|known] =ᵐ[P] f * f := condExp_mul_of_stronglyMeasurable_left stronglyMeasurable_condExp rf (r_square.integrable one_le_two)
  have same : ∫ ω, f ω * r ω ∂P = ∫ ω, f ω ^ 2 ∂P := by
    calc ∫ ω, f ω * r ω ∂P = ∫ ω, (P[f * r|known]) ω ∂P := (integral_condExp less).symm
      _ = ∫ ω, f ω * f ω ∂P := integral_congr_ae pull
      _ = ∫ ω, f ω ^ 2 ∂P := by simp only [sq]
  have twice : 2 * ∫ ω, f ω * r ω ∂P ≤ ∫ ω, f ω ^ 2 ∂P + ∫ ω, r ω ^ 2 ∂P := by
    rw [← integral_const_mul, ← integral_add f_square.integrable_sq r_square.integrable_sq]
    refine integral_mono (rf.const_mul 2) (f_square.integrable_sq.add r_square.integrable_sq) fun ω => ?_
    change 2 * (f ω * r ω) ≤ f ω ^ 2 + r ω ^ 2
    nlinarith [sq_nonneg (f ω - r ω)]
  rw [bestR2, div_le_one moves]
  linarith

/-- The move over `n` steps. -/
def move (x : ℕ → Ω → ℝ) (n : ℕ) (ω : Ω) : ℝ := ∑ i ∈ range n, x i ω

omit [IsProbabilityMeasure P] in
/-- If the moves of the steps are unrelated, the mean square grows in proportion to the time. -/
theorem move_size {x : ℕ → Ω → ℝ} {v : ℝ} {n : ℕ} (square : ∀ i, MemLp (x i) 2 P) (same : ∀ i < n, ∫ ω, x i ω ^ 2 ∂P = v)
    (unrelated : ∀ i < n, ∀ j < n, i ≠ j → ∫ ω, x i ω * x j ω ∂P = 0) : ∫ ω, move x n ω ^ 2 ∂P = n * v := by
  have product (i j : ℕ) : Integrable (fun ω => x i ω * x j ω) P := (square i).integrable_mul (square j)
  have expand : (fun ω => move x n ω ^ 2) = fun ω => ∑ i ∈ range n, ∑ j ∈ range n, x i ω * x j ω := by
    funext ω; rw [move, sq, sum_mul_sum]
  rw [expand, integral_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => product i j]
  calc ∑ i ∈ range n, ∫ ω, ∑ j ∈ range n, x i ω * x j ω ∂P = ∑ i ∈ range n, v := by
        refine sum_congr rfl fun i hi => ?_
        rw [integral_finsetSum _ fun j _ => product i j, sum_eq_single_of_mem i hi fun j hj other =>
          unrelated i (mem_range.1 hi) j (mem_range.1 hj) other.symm]
        simpa only [sq] using same i (mem_range.1 hi)
    _ = n * v := by simp

/-- **When trades on a forecast can pay at all.** The moves `x` of the steps have the mean square `v` and are unrelated to each other. A rule trades in the
share `∫ |side|` of all moments, holds for `n` steps and pays `cost` per round trip. If it earns anything, the share times the squared cost is
below the R² for the `n` steps times `n * v`, and so below `n * v`, even if the forecast is perfect. -/
theorem can_pay_only_if (less : known ≤ all) {x : ℕ → Ω → ℝ} {v cost : ℝ} {n : ℕ} (square : ∀ i, MemLp (x i) 2 P)
    (same : ∀ i < n, ∫ ω, x i ω ^ 2 ∂P = v) (unrelated : ∀ i < n, ∀ j < n, i ≠ j → ∫ ω, x i ω * x j ω ∂P = 0) (some_steps : 0 < n) (moves : 0 < v)
    {side : Ω → ℝ} (informed : StronglyMeasurable[known] side) (unit : ∀ ω, |side ω| ≤ 1) (costly : 0 < cost)
    (trades : 0 < ∫ ω, |side ω| ∂P) (pays : 0 < profit P cost side (move x n)) :
    (∫ ω, |side ω| ∂P) * cost ^ 2 < bestR2 known P (move x n) * (n * v) ∧ bestR2 known P (move x n) * (n * v) ≤ n * v := by
  have whole : MemLp (move x n) 2 P := memLp_finsetSum _ fun i _ => square i
  have size := move_size square same unrelated
  have positive : 0 < (n : ℝ) * v := mul_pos (Nat.cast_pos.2 some_steps) moves
  have some_move : 0 < ∫ ω, move x n ω ^ 2 ∂P := size ▸ positive
  have bound := gain_is_bounded less whole some_move informed unit
  have side_square : MemLp side 2 P := .of_bound (informed.mono less).aestronglyMeasurable 1 (.of_forall unit)
  have small : ∫ ω, side ω ^ 2 ∂P ≤ ∫ ω, |side ω| ∂P :=
    integral_mono side_square.integrable_sq (side_square.integrable one_le_two).abs fun ω => by
      change side ω ^ 2 ≤ |side ω|
      rw [← sq_abs]; nlinarith [abs_nonneg (side ω), unit ω]
  have known_part : 0 ≤ bestR2 known P (move x n) := div_nonneg (integral_nonneg fun ω => sq_nonneg _) some_move.le
  rw [size] at bound
  set q := ∫ ω, |side ω| ∂P
  set g := ∫ ω, side ω * move x n ω ∂P
  set e := bestR2 known P (move x n) * (n * v)
  have earns : cost * q < g := by simpa [profit, sub_pos] using pays
  have squares : (cost * q) ^ 2 < g ^ 2 := pow_lt_pow_left₀ earns (by positivity) two_ne_zero
  have most : (∫ ω, side ω ^ 2 ∂P) * e ≤ q * e := mul_le_mul_of_nonneg_right small (mul_nonneg known_part positive.le)
  constructor
  · refine lt_of_mul_lt_mul_left (?_ : q * (q * cost ^ 2) < q * e) trades.le
    calc q * (q * cost ^ 2) = (cost * q) ^ 2 := by ring
      _ < q * e := squares.trans_le (bound.trans most)
  · exact mul_le_of_le_one_left positive.le (bestR2_le_one less whole some_move)

end General

section Possible

/-- Two fair coins: up or down by one in each of two steps. -/
noncomputable def coins : Measure (Bool × Bool) := (4 : ENNReal)⁻¹ • Measure.count

instance : IsProbabilityMeasure coins := ⟨by
  simp only [coins, smul_apply, smul_eq_mul, Measure.count_univ, ENat.card_eq_coe_fintype_card]
  norm_num [Fintype.card_prod]
  exact ENNReal.inv_mul_cancel (by norm_num) (by norm_num)⟩

def sign (b : Bool) : ℝ := if b then 1 else -1

def step (i : ℕ) (ω : Bool × Bool) : ℝ := if i = 0 then sign ω.1 else sign ω.2

/-- The hypotheses are possible together: whoever knows the first coin and pays half a unit per round trip earns something over the two steps. -/
example : (∀ i, MemLp (step i) 2 coins) ∧ StronglyMeasurable (step 0) ∧ (∀ i < 2, ∫ ω, step i ω ^ 2 ∂coins = 1) ∧
    (∀ i < 2, ∀ j < 2, i ≠ j → ∫ ω, step i ω * step j ω ∂coins = 0) ∧
    (∀ ω, |step 0 ω| ≤ 1) ∧ 0 < ∫ ω, |step 0 ω| ∂coins ∧ 0 < profit coins (1 / 2) (step 0) (move step 2) := by
  have average (f : Bool × Bool → ℝ) : ∫ ω, f ω ∂coins = (f (true, true) + f (true, false) + f (false, true) + f (false, false)) / 4 := by
    rw [coins, integral_smul_measure, integral_count]
    simp [Fintype.sum_prod_type]
    ring
  have small (i : ℕ) (ω : Bool × Bool) : |step i ω| ≤ 1 := by
    rcases ω with ⟨a, b⟩; unfold step; split <;> cases a <;> cases b <;> norm_num [sign]
  refine ⟨fun i => .of_bound (measurable_of_finite _).aestronglyMeasurable 1 (.of_forall (small i)), (measurable_of_finite _).stronglyMeasurable,
    fun i hi => ?_, fun i hi j hj other => ?_, small 0, ?_, ?_⟩
  · rw [average]; interval_cases i <;> norm_num [step, sign]
  · rw [average]; interval_cases i <;> interval_cases j <;> first | exact absurd rfl other | norm_num [step, sign]
  · rw [average]; norm_num [step, sign]
  · rw [profit, average, average]; norm_num [step, sign, move, sum_range_succ]

end Possible

section Measured

/-- The nine contracts: the inverse one of the paper and eight that are settled in USDT. -/
inductive Contract
  | inverse | btc | eth | xrp | doge | ltc | etc | rose | enj

-- measured: worth[Contract = BTCUSD][Usual move in 0.5 s, bp]
noncomputable def moveInverse : ℝ := 0.58623
-- measured: worth[Contract = BTCUSD][Cost of a round trip, bp]
noncomputable def costInverse : ℝ := 12.2264
-- measured: worth[Contract = BTCUSDT][Usual move in 0.5 s, bp]
noncomputable def moveBtc : ℝ := 0.581998
-- measured: worth[Contract = BTCUSDT][Cost of a round trip, bp]
noncomputable def costBtc : ℝ := 11.2435
-- measured: worth[Contract = ETHUSDT][Usual move in 0.5 s, bp]
noncomputable def moveEth : ℝ := 0.796306
-- measured: worth[Contract = ETHUSDT][Cost of a round trip, bp]
noncomputable def costEth : ℝ := 11.6174
-- measured: worth[Contract = XRPUSDT][Usual move in 0.5 s, bp]
noncomputable def moveXrp : ℝ := 0.996972
-- measured: worth[Contract = XRPUSDT][Cost of a round trip, bp]
noncomputable def costXrp : ℝ := 13.237
-- measured: worth[Contract = DOGEUSDT][Usual move in 0.5 s, bp]
noncomputable def moveDoge : ℝ := 1.14128
-- measured: worth[Contract = DOGEUSDT][Cost of a round trip, bp]
noncomputable def costDoge : ℝ := 14.1365
-- measured: worth[Contract = LTCUSDT][Usual move in 0.5 s, bp]
noncomputable def moveLtc : ℝ := 0.912747
-- measured: worth[Contract = LTCUSDT][Cost of a round trip, bp]
noncomputable def costLtc : ℝ := 15.8434
-- measured: worth[Contract = ETCUSDT][Usual move in 0.5 s, bp]
noncomputable def moveEtc : ℝ := 0.933695
-- measured: worth[Contract = ETCUSDT][Cost of a round trip, bp]
noncomputable def costEtc : ℝ := 19.7832
-- measured: worth[Contract = ROSEUSDT][Usual move in 0.5 s, bp]
noncomputable def moveRose : ℝ := 1.28617
-- measured: worth[Contract = ROSEUSDT][Cost of a round trip, bp]
noncomputable def costRose : ℝ := 50.4895
-- measured: worth[Contract = ENJUSDT][Usual move in 0.5 s, bp]
noncomputable def moveEnj : ℝ := 1.41672
-- measured: worth[Contract = ENJUSDT][Cost of a round trip, bp]
noncomputable def costEnj : ℝ := 51.1032

/-- Usual size of the move of the mid-price in half a second. -/
noncomputable def usual : Contract → ℝ
  | .inverse => moveInverse | .btc => moveBtc | .eth => moveEth | .xrp => moveXrp | .doge => moveDoge
  | .ltc => moveLtc | .etc => moveEtc | .rose => moveRose | .enj => moveEnj

/-- What a round trip of 10,000 dollars costs: the way through the book and two fees of a regular client. -/
noncomputable def roundTrip : Contract → ℝ
  | .inverse => costInverse | .btc => costBtc | .eth => costEth | .xrp => costXrp | .doge => costDoge
  | .ltc => costLtc | .etc => costEtc | .rose => costRose | .enj => costEnj

-- measured: inverse.after_sample.estimate
/-- Share of the next half second of the inverse contract that our regression explained, in percent. -/
noncomputable def explained : ℝ := 4.25454

variable {Ω : Type*} {known all : MeasurableSpace Ω} {P : Measure[all] Ω} [IsProbabilityMeasure P]

/-- **What went wrong.** A rule takes a position in the share `∫ |side|` of all moments, holds it for `n` half seconds and pays the measured cost of a
round trip. If the moves of different half seconds are unrelated, it cannot earn anything on any of the nine contracts while `n` is at most 150 times
that share, not even with a perfect forecast (`known` may be everything). So a rule that is always in the market would have to hold for more than 150
half seconds, and one that holds for a single half second would have to choose fewer than one moment in 150. -/
theorem no_contract_pays (c : Contract) (less : known ≤ all) {x : ℕ → Ω → ℝ} {n : ℕ} (square : ∀ i, MemLp (x i) 2 P)
    (same : ∀ i < n, ∫ ω, x i ω ^ 2 ∂P = usual c ^ 2) (unrelated : ∀ i < n, ∀ j < n, i ≠ j → ∫ ω, x i ω * x j ω ∂P = 0) (some_steps : 0 < n)
    {side : Ω → ℝ} (informed : StronglyMeasurable[known] side) (unit : ∀ ω, |side ω| ≤ 1) (short : (n : ℝ) ≤ 150 * ∫ ω, |side ω| ∂P) :
    profit P (roundTrip c) side (move x n) ≤ 0 := by
  by_contra pays
  have steps : 0 < (n : ℝ) := Nat.cast_pos.2 some_steps
  have trades : 0 < ∫ ω, |side ω| ∂P := by linarith
  have costly : 0 < roundTrip c := by
    cases c <;> norm_num [roundTrip, costInverse, costBtc, costEth, costXrp, costDoge, costLtc, costEtc, costRose, costEnj]
  have some_move : 0 < usual c ^ 2 := by
    cases c <;> norm_num [usual, moveInverse, moveBtc, moveEth, moveXrp, moveDoge, moveLtc, moveEtc, moveRose, moveEnj]
  have needed := can_pay_only_if less square same unrelated some_steps some_move informed unit costly trades (not_le.1 pays)
  have dear : 150 * usual c ^ 2 < roundTrip c ^ 2 := by
    cases c <;> norm_num [usual, roundTrip, moveInverse, moveBtc, moveEth, moveXrp, moveDoge, moveLtc, moveEtc, moveRose, moveEnj,
      costInverse, costBtc, costEth, costXrp, costDoge, costLtc, costEtc, costRose, costEnj]
  have most := mul_le_mul_of_nonneg_right short some_move.le
  have least := mul_lt_mul_of_pos_left dear trades
  linarith [needed.1.trans_le needed.2]

/-- **What would have to change on the inverse contract.** Take a rule that knows as much as our regression explained, and no more, and that holds for
`n` half seconds, with unrelated moves. If it pays, three things follow. At the measured cost, a rule that holds for half a second must trade in fewer
than one of 10,000 moments, and a rule that trades in at least a tenth of the moments must hold for more than 1,000 half seconds with the same R². A
rule that holds for half a second and trades in at least a tenth of the moments needs a cost below 0.39 basis points. -/
theorem what_the_main_contract_needs (less : known ≤ all) {x : ℕ → Ω → ℝ} {cost : ℝ} {n : ℕ} (square : ∀ i, MemLp (x i) 2 P)
    (same : ∀ i < n, ∫ ω, x i ω ^ 2 ∂P = usual .inverse ^ 2) (unrelated : ∀ i < n, ∀ j < n, i ≠ j → ∫ ω, x i ω * x j ω ∂P = 0) (some_steps : 0 < n)
    {side : Ω → ℝ} (informed : StronglyMeasurable[known] side) (unit : ∀ ω, |side ω| ≤ 1) (costly : 0 < cost)
    (trades : 0 < ∫ ω, |side ω| ∂P) (as_good : bestR2 known P (move x n) = explained / 100) (pays : 0 < profit P cost side (move x n)) :
    (cost = roundTrip .inverse → n = 1 → ∫ ω, |side ω| ∂P < 1 / 10000) ∧
      (cost = roundTrip .inverse → 1 / 10 ≤ ∫ ω, |side ω| ∂P → 1000 < n) ∧
      (n = 1 → 1 / 10 ≤ ∫ ω, |side ω| ∂P → cost < 0.39) := by
  have needed := (can_pay_only_if less square same unrelated some_steps (by norm_num [usual, moveInverse]) informed unit costly trades pays).1
  rw [as_good] at needed
  refine ⟨fun price one => ?_, fun price often => ?_, fun one often => ?_⟩
  · subst one
    norm_num [price, usual, roundTrip, moveInverse, costInverse, explained] at needed
    linarith
  · by_contra short
    have : (n : ℝ) ≤ 1000 := by exact_mod_cast not_lt.1 short
    norm_num [price, usual, roundTrip, moveInverse, costInverse, explained] at needed
    linarith
  · subst one
    by_contra dear
    have least := mul_le_mul_of_nonneg_right often (sq_nonneg cost)
    norm_num [usual, moveInverse, explained] at needed
    norm_num at dear
    nlinarith

end Measured

end BitcoinLeadLagOutcome
