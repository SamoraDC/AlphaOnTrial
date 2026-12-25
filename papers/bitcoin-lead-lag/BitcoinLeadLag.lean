module

public import Mathlib.MeasureTheory.Function.ConditionalExpectation.PullOut
public import Mathlib.MeasureTheory.Function.ConditionalExpectation.Real
public import Mathlib.MeasureTheory.Function.L2Space
public import Mathlib.MeasureTheory.Group.Integral
public import Mathlib.Algebra.BigOperators.Field
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.Positivity

/-!
# Albers, Cucuringu, Howison and Shestopaloff (2021): why a slow market can be forecast and still pay nothing

Section 4.2 of the paper: nobody trades on a market with a high fee before the price is wrong by more than the fee. So its price
follows the leading market inside a band as wide as the cost of a trade. Then the slow price can be forecast although the leading one
cannot, and no strategy on the slow market earns more after costs than the same positions on the leading market without costs. The
last part asks how large an R² must be before trades can pay.
-/

@[expose] public section

open MeasureTheory Finset

namespace BitcoinLeadLag

section Band

/-- The slow price after a move of the leader: arbitrageurs trade only while the difference is more than `band`, the cost of a trade (taker fee and
half of the spread), and they stop at the edge of the band. -/
def follow (band leader slow : ℝ) : ℝ := max (leader - band) (min (leader + band) slow)

/-- The path of the slow price that starts at `start` and follows the path `leader`. -/
def slowPrice (band : ℝ) (leader : ℕ → ℝ) (start : ℝ) : ℕ → ℝ
  | 0 => start
  | n + 1 => follow band (leader (n + 1)) (slowPrice band leader start n)

theorem follow_in_band {band : ℝ} (cost : 0 ≤ band) (leader slow : ℝ) : |leader - follow band leader slow| ≤ band := by
  unfold follow
  rw [abs_le]
  constructor
  · have : max (leader - band) (min (leader + band) slow) ≤ leader + band := max_le (by linarith) (min_le_left _ _)
    linarith
  · have := le_max_left (leader - band) (min (leader + band) slow)
    linarith

theorem slowPrice_in_band {band : ℝ} (cost : 0 ≤ band) (leader : ℕ → ℝ) {start : ℝ} (near : |leader 0 - start| ≤ band) (n : ℕ) :
    |leader n - slowPrice band leader start n| ≤ band := by
  cases n with
  | zero => exact near
  | succ n => exact follow_in_band cost _ _

/-- How far the slow price moves when it is `gap` below the leader and the leader moves by `e`. -/
def move (band gap e : ℝ) : ℝ := follow band (gap + e) 0

theorem follow_sub (band leader slow e : ℝ) : follow band (leader + e) slow - slow = move band (leader - slow) e := by
  simp only [move, follow, sub_eq_add_neg, ← max_add_add_right, ← min_add_add_right]
  ring_nf

theorem move_eq {band : ℝ} (cost : 0 ≤ band) (gap e : ℝ) : move band gap e = max (gap + e - band) 0 - max (-(gap + e) - band) 0 := by
  unfold move follow
  rcases le_total (gap + e - band) 0 with a | a <;> rcases le_total (-(gap + e) - band) 0 with b | b
  · rw [max_eq_right a, max_eq_right b, min_eq_right (by linarith), max_eq_right a]; ring
  · rw [max_eq_right a, max_eq_left b, min_eq_left (by linarith), max_eq_right (by linarith)]; ring
  · rw [max_eq_left a, max_eq_right b, min_eq_right (by linarith), max_eq_left a]; ring
  · rw [max_eq_left a, max_eq_left b, min_eq_left (by linarith), max_eq_left (by linarith)]; linarith

/-- **The slow price can be forecast although the leader cannot.** The next move `e` of the leader is as likely up as down. If the slow
price is `gap` below the leader and a rise of the leader can carry it out of the band, the slow price rises on average. -/
theorem slow_price_can_be_forecast {law : Measure ℝ} [IsProbabilityMeasure law] [law.IsNegInvariant] {band gap : ℝ} (cost : 0 ≤ band)
    (behind : 0 < gap) (finite_mean : Integrable (fun e => e) law) (can_leave : 0 < law (Set.Ioi (band - gap))) :
    ∫ e, e ∂law = 0 ∧ 0 < ∫ e, move band gap e ∂law := by
  constructor
  · have flip := integral_neg_eq_self (fun e : ℝ => e) law
    rw [integral_neg] at flip
    linarith
  · have continuous : Continuous (move band gap) := by unfold move follow; fun_prop
    have int : Integrable (move band gap) law := by
      refine (finite_mean.abs.add (integrable_const gap)).mono' continuous.aestronglyMeasurable (.of_forall fun e => ?_)
      rw [Real.norm_eq_abs, move_eq cost, Pi.add_apply]
      have p := abs_nonneg e
      have a := le_abs_self e
      have b := neg_abs_le e
      rw [abs_le]
      constructor
      · have : max (-(gap + e) - band) 0 ≤ |e| + gap := max_le (by linarith) (by linarith)
        have := le_max_right (gap + e - band) 0
        linarith
      · have : max (gap + e - band) 0 ≤ |e| + gap := max_le (by linarith) (by linarith)
        have := le_max_right (-(gap + e) - band) 0
        linarith
    have both : 2 * ∫ e, move band gap e ∂law = ∫ e, (move band gap e + move band gap (-e)) ∂law := by
      rw [integral_add int int.comp_neg, integral_neg_eq_self (move band gap) law]; ring
    have pair (e : ℝ) : 0 ≤ move band gap e + move band gap (-e) := by
      rw [move_eq cost, move_eq cost]
      have a : max (-(gap + -e) - band) 0 ≤ max (gap + e - band) 0 := max_le_max (by linarith) le_rfl
      have b : max (-(gap + e) - band) 0 ≤ max (gap + -e - band) 0 := max_le_max (by linarith) le_rfl
      linarith
    have up (e : ℝ) (out : band - gap < e) : 0 < move band gap e + move band gap (-e) := by
      rw [move_eq cost, move_eq cost]
      have a : max (-(gap + -e) - band) 0 < max (gap + e - band) 0 := by
        rw [max_eq_left (by linarith : 0 ≤ gap + e - band)]
        exact max_lt (by linarith) (by linarith)
      have b : max (-(gap + e) - band) 0 ≤ max (gap + -e - band) 0 := max_le_max (by linarith) le_rfl
      linarith
    have : 0 < ∫ e, (move band gap e + move band gap (-e)) ∂law := by
      rw [integral_pos_iff_support_of_nonneg pair (int.add int.comp_neg)]
      exact can_leave.trans_le (measure_mono fun e he => (up e he).ne')
    linarith

/-- Gain of the positions `hold` on a price: `hold k` is held from step `k` to step `k + 1`. -/
def gain (hold price : ℕ → ℝ) (n : ℕ) : ℝ := ∑ k ∈ range n, hold k * (price (k + 1) - price k)

/-- What the positions cost when every unit bought or sold costs `cost`. -/
def paid (cost : ℝ) (hold : ℕ → ℝ) (n : ℕ) : ℝ := cost * (|hold 0| + ∑ k ∈ range n, |hold (k + 1) - hold k|)

/-- Whatever the strategy, on every path: what it earns on the slow market after costs is at most what the same positions earn on
the leading market without any cost. The lag never pays for more than the cost that causes it. -/
theorem no_strategy_beats_the_leader {band : ℝ} (cost : 0 ≤ band) (leader : ℕ → ℝ) {start : ℝ} (near : |leader 0 - start| ≤ band)
    (hold : ℕ → ℝ) (n : ℕ) (closed : hold n = 0) :
    gain hold (slowPrice band leader start) n - paid band hold n ≤ gain hold leader n := by
  set gap : ℕ → ℝ := fun k => leader k - slowPrice band leader start k with gap_def
  have parts (j : ℕ) : gain hold (slowPrice band leader start) j - gain hold leader j
      = hold 0 * gap 0 + ∑ k ∈ range j, (hold (k + 1) - hold k) * gap (k + 1) - hold j * gap j := by
    induction j with
    | zero => simp [gain]
    | succ j ih =>
      have step (price : ℕ → ℝ) : gain hold price (j + 1) = gain hold price j + hold j * (price (j + 1) - price j) := sum_range_succ _ _
      rw [step, step, sum_range_succ]
      simp only [gap_def] at ih ⊢
      linear_combination ih
  have small (x : ℝ) (k : ℕ) : x * gap k ≤ band * |x| := by
    have := slowPrice_in_band cost leader near k
    calc x * gap k ≤ |x * gap k| := le_abs_self _
      _ = |gap k| * |x| := by rw [abs_mul, mul_comm]
      _ ≤ band * |x| := mul_le_mul_of_nonneg_right this (abs_nonneg x)
  have total : ∑ k ∈ range n, (hold (k + 1) - hold k) * gap (k + 1) ≤ band * ∑ k ∈ range n, |hold (k + 1) - hold k| := by
    rw [mul_sum]; exact sum_le_sum fun k _ => small _ _
  have := parts n
  rw [closed, zero_mul, sub_zero] at this
  have := small (hold 0) 0
  unfold paid
  rw [mul_add]
  linarith

/-- **So the lag pays nobody.** If nothing that the trader knows tells the next move of the leading market (`unknown`), then no strategy on the slow
market that holds nothing at the end (`closed`) has a positive expected profit after costs, however well the slow price can be forecast. -/
theorem lag_pays_nobody {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} {band : ℝ} (cost : 0 ≤ band) (leader hold : ℕ → Ω → ℝ)
    (start : Ω → ℝ) (near : ∀ ω, |leader 0 ω - start ω| ≤ band) (n : ℕ) (closed : ∀ ω, hold n ω = 0)
    (finite : ∀ k, Integrable (fun ω => hold k ω * (leader (k + 1) ω - leader k ω)) P)
    (unknown : ∀ k, ∫ ω, hold k ω * (leader (k + 1) ω - leader k ω) ∂P = 0) :
    ∫ ω, (gain (hold · ω) (slowPrice band (leader · ω) (start ω)) n - paid band (hold · ω) n) ∂P ≤ 0 := by
  have none : ∫ ω, gain (hold · ω) (leader · ω) n ∂P = 0 := by
    simp only [gain]
    rw [integral_finsetSum _ fun k _ => finite k]
    exact sum_eq_zero fun k _ => unknown k
  by_cases int : Integrable (fun ω => gain (hold · ω) (slowPrice band (leader · ω) (start ω)) n - paid band (hold · ω) n) P
  · rw [← none]
    exact integral_mono int (integrable_finsetSum _ fun k _ => finite k) fun ω =>
      no_strategy_beats_the_leader cost (leader · ω) (near ω) (hold · ω) n (closed ω)
  · rw [integral_undef int]

end Band

section Condition

variable {Ω : Type*} {known all : MeasurableSpace Ω} {P : Measure[all] Ω} [IsProbabilityMeasure P]

/-- The largest R² that a forecast of `r` can have with what is `known`: the part of the mean square that the best forecast explains. -/
noncomputable def bestR2 (known : MeasurableSpace Ω) (P : Measure[all] Ω) (r : Ω → ℝ) : ℝ := (∫ ω, (P[r|known]) ω ^ 2 ∂P) / ∫ ω, r ω ^ 2 ∂P

/-- Expected gain of a trader who takes the position `side`, chosen from what is `known`, and earns the return `r` until they close it. If they buy or
sell one unit in a share `q` of all moments, the square of the gain is at most `q` times the R² times the mean square of the return. -/
theorem gain_is_bounded (less : known ≤ all) {r side : Ω → ℝ} (r_square : MemLp r 2 P) (moves : 0 < ∫ ω, r ω ^ 2 ∂P)
    (informed : StronglyMeasurable[known] side) (unit : ∀ ω, |side ω| ≤ 1) :
    (∫ ω, side ω * r ω ∂P) ^ 2 ≤ (∫ ω, side ω ^ 2 ∂P) * (bestR2 known P r * ∫ ω, r ω ^ 2 ∂P) := by
  set f := P[r|known] with f_def
  have side_all : AEStronglyMeasurable side P := (informed.mono less).aestronglyMeasurable
  have side_square : MemLp side 2 P := MemLp.of_bound side_all 1 (.of_forall unit)
  have f_square : MemLp f 2 P := MemLp.condExp one_le_two r_square
  have r_int := r_square.integrable one_le_two
  have same : ∫ ω, side ω * r ω ∂P = ∫ ω, side ω * f ω ∂P := by
    have product : Integrable (side * r) P := side_square.integrable_mul r_square
    have pull : P[side * r|known] =ᵐ[P] side * f := condExp_mul_of_stronglyMeasurable_left informed product r_int
    calc ∫ ω, side ω * r ω ∂P = ∫ ω, (P[side * r|known]) ω ∂P := (integral_condExp less).symm
      _ = ∫ ω, side ω * f ω ∂P := integral_congr_ae pull
  have share : bestR2 known P r * ∫ ω, r ω ^ 2 ∂P = ∫ ω, f ω ^ 2 ∂P := by
    unfold bestR2; rw [div_mul_cancel₀ _ moves.ne']
  rw [same, share]
  have ss := side_square.integrable_sq
  have ff := f_square.integrable_sq
  have sf : Integrable (fun ω => side ω * f ω) P := side_square.integrable_mul f_square
  set q := ∫ ω, side ω ^ 2 ∂P
  set g := ∫ ω, side ω * f ω ∂P
  set e := ∫ ω, f ω ^ 2 ∂P
  have quadratic (t : ℝ) : 0 ≤ q * (t * t) + (-2 * g) * t + e := by
    have square : ∫ ω, (t * side ω - f ω) ^ 2 ∂P = q * (t * t) + (-2 * g) * t + e := by
      have expand : (fun ω => (t * side ω - f ω) ^ 2) = fun ω => (t * t) * side ω ^ 2 + (-2 * t) * (side ω * f ω) + f ω ^ 2 := by
        funext ω; ring
      have a : Integrable (fun ω => (t * t) * side ω ^ 2) P := ss.const_mul _
      have b : Integrable (fun ω => (-2 * t) * (side ω * f ω)) P := sf.const_mul _
      have ab : Integrable (fun ω => (t * t) * side ω ^ 2 + (-2 * t) * (side ω * f ω)) P := a.add b
      rw [expand, integral_add ab ff, integral_add a b, integral_const_mul, integral_const_mul]
      ring
    rw [← square]
    exact integral_nonneg fun ω => sq_nonneg _
  have := discrim_le_zero quadratic
  unfold discrim at this
  linarith

/-- **When trades on a forecast can pay.** A round trip costs `book + 2 * fee`. If trades in a share `q` of all moments earn more than they cost, the
best R² that can be reached with what is `known` must be larger than `q` times the square of the ratio of the cost to the usual size of the return. If
it is smaller, no rule that turns a forecast into trades can pay. -/
theorem pays_only_if (less : known ≤ all) {r side : Ω → ℝ} (r_square : MemLp r 2 P) (moves : 0 < ∫ ω, r ω ^ 2 ∂P)
    (informed : StronglyMeasurable[known] side) (unit : ∀ ω, |side ω| ≤ 1) (trades : 0 < ∫ ω, side ω ^ 2 ∂P) {book fee : ℝ}
    (cost : 0 < book + 2 * fee) (pays : (book + 2 * fee) * ∫ ω, side ω ^ 2 ∂P < ∫ ω, side ω * r ω ∂P) :
    (∫ ω, side ω ^ 2 ∂P) * (book + 2 * fee) ^ 2 / (∫ ω, r ω ^ 2 ∂P) < bestR2 known P r := by
  have bound := gain_is_bounded less r_square moves informed unit
  set q := ∫ ω, side ω ^ 2 ∂P
  set c := book + 2 * fee
  set g := ∫ ω, side ω * r ω ∂P
  have squares : (c * q) ^ 2 < g ^ 2 := pow_lt_pow_left₀ pays (by positivity) two_ne_zero
  rw [div_lt_iff₀ moves]
  have : q * (q * c ^ 2) < q * (bestR2 known P r * ∫ ω, r ω ^ 2 ∂P) := by
    calc q * (q * c ^ 2) = (c * q) ^ 2 := by ring
      _ < g ^ 2 := squares
      _ ≤ _ := bound
  exact lt_of_mul_lt_mul_left this trades.le

/-- The same condition for measured averages. `caught` is the average move that a round trip caught. The round trip earns money exactly when this is
more than the book and two fees take. -/
theorem round_trip_pays_iff (caught book fee : ℝ) : 0 < caught - book - 2 * fee ↔ fee < (caught - book) / 2 := by
  constructor <;> intro h <;> linarith

end Condition

end BitcoinLeadLag
