module

public import Mathlib.Algebra.BigOperators.Fin
public import Mathlib.Algebra.BigOperators.Intervals
public import Mathlib.Algebra.Order.BigOperators.Ring.Finset
public import Mathlib.Algebra.Order.Floor.Ring
public import Mathlib.Analysis.Real.Sqrt
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.NormNum
public import Mathlib.Tactic.Ring

/-!
# Cont, Kukanov and Stoikov (2014), sections 2.2 and 2.3: why price changes follow order flow

In the stylised order book of the paper every price level behind the best one holds `D` shares, and orders arrive only at the best prices. The paper
counts every share. The imbalance that one computes from quotes does not: when one large order takes more than the first queue between two quotes, the
imbalance sees only the first queue. So the price change in ticks is the imbalance plus the shares that such sweeps took unseen (buyers' less
sellers'), over `2 D`, with an error below one tick. The fewer shares go unseen, the closer a regression of price changes on the imbalance must come
to the slope `1 / (2 D)` and to a perfect fit.
-/

@[expose] public section

open Finset

namespace OrderFlowImbalance

/-- What the quotes show: the best prices in ticks and the shares waiting there. -/
structure Quote where
  bid : ℤ
  bidSize : ℝ
  ask : ℤ
  askSize : ℝ

/-- Mid-price in ticks. -/
noncomputable def Quote.mid (x : Quote) : ℝ := (x.bid + x.ask) / 2

/-- The bid part of the contribution `e_n` of one change of the quotes, with the indicators of page 4. -/
noncomputable def demand (old new : Quote) : ℝ :=
  (if old.bid ≤ new.bid then new.bidSize else 0) - (if new.bid ≤ old.bid then old.bidSize else 0)

/-- The ask part of `e_n`; it enters with a minus sign. -/
noncomputable def supply (old new : Quote) : ℝ :=
  (if new.ask ≤ old.ask then new.askSize else 0) - (if old.ask ≤ new.ask then old.askSize else 0)

/-- What can happen between two quotes to the best price `p` with a queue of `q` shares when every level behind it holds `D` shares. A limit order
joins the queue, or bids one tick more once the level is full. A cancellation or a market order takes part of the queue, or the last of it. The book
does not tell these two apart, which is why the imbalance counts them alike. One order may also take `k` more full levels and stop anywhere in the
next one, where it leaves `x` shares: a sweep. In a real book the levels behind differ and may be empty, and a new order may jump over several ticks.
Both are left out here. -/
inductive Change (D : ℝ) : ℤ → ℝ → ℤ → ℝ → Prop
  | join {p q x} : 0 < x → q + x ≤ D → Change D p q p (q + x)
  | improve {p x} : 0 < x → x ≤ D → Change D p D (p + 1) x
  | leave {p q x} : 0 < x → x < q → Change D p q p (q - x)
  | empty {p q x} (k : ℕ) : 0 < x → x ≤ D → Change D p q (p - 1 - k) x

/-- The shares that one order took behind the first queue when the best price fell from `old` to `new` and `size`
shares are left there: all of the levels in between, and what is missing at the new one. The imbalance does not
count them. -/
noncomputable def behind (D : ℝ) (old new : ℤ) (size : ℝ) : ℝ := if new < old then D * (old - new) - size else 0

/-- An event touches one side of the book. On the ask a better price is a lower one, hence the minus signs. -/
inductive Event (D : ℝ) (old new : Quote) : Prop
  | atBid : Change D old.bid old.bidSize new.bid new.bidSize →
      new.ask = old.ask → new.askSize = old.askSize → Event D old new
  | atAsk : Change D (-old.ask) old.askSize (-new.ask) new.askSize →
      new.bid = old.bid → new.bidSize = old.bidSize → Event D old new

/-- The quotes after every event of a stylised book with `D` shares at each level behind the best. That the bid
stays below the ask is not assumed, because no result needs it. -/
structure Book (D : ℝ) where
  quote : ℕ → Quote
  depth_pos : 0 < D
  first_bid : 0 < (quote 0).bidSize ∧ (quote 0).bidSize ≤ D
  first_ask : 0 < (quote 0).askSize ∧ (quote 0).askSize ≤ D
  event : ∀ n, Event D (quote n) (quote (n + 1))

namespace Book

variable {D : ℝ} (B : Book D)

/-- Order flow imbalance between the events `m` and `n`: the sum of the contributions `e_n`. -/
noncomputable def imbalance (m n : ℕ) : ℝ :=
  ∑ i ∈ Ico m n, (demand (B.quote i) (B.quote (i + 1)) - supply (B.quote i) (B.quote (i + 1)))

/-- Shares that sweeps took unseen between the events `m` and `n`: those of buyers less those of sellers. It is
zero when no order takes more than the first queue, and whenever both sides take equally many behind it. -/
noncomputable def unseen (m n : ℕ) : ℝ :=
  ∑ i ∈ Ico m n, (behind D (-(B.quote i).ask) (-(B.quote (i + 1)).ask) (B.quote (i + 1)).askSize
    - behind D (B.quote i).bid (B.quote (i + 1)).bid (B.quote (i + 1)).bidSize)

/-- Change of the mid-price between the events `m` and `n`, in ticks. -/
noncomputable def priceChange (m n : ℕ) : ℝ := (B.quote n).mid - (B.quote m).mid

end Book

/-- The indicators measure the shares that came or went, except those that a sweep took behind the first queue. -/
theorem Change.shares {D q q' : ℝ} {p p' : ℤ} (h : Change D p q p' q') :
    (if p ≤ p' then q' else 0) - (if p' ≤ p then q else 0) = (D * p' + q') - (D * p + q) + behind D p p' q' := by
  cases h with
  | join => simp [behind]
  | improve => simp [behind]; ring
  | leave => simp [behind]
  | empty k =>
    have falls : p - 1 - (k : ℤ) < p := by omega
    rw [behind, ite_eq_right falls.not_ge, ite_eq_left falls.le, ite_eq_left falls]
    push_cast
    ring

/-- The queue at the best price never leaves the range from 0 to `D`. -/
theorem Change.queue {D q q' : ℝ} {p p' : ℤ} (h : Change D p q p' q') (old : 0 < q ∧ q ≤ D) :
    0 < q' ∧ q' ≤ D := by
  cases h <;> constructor <;> linarith [old.1, old.2]

section OneInterval

variable {D : ℝ} (B : Book D)

theorem queues (n : ℕ) : (0 < (B.quote n).bidSize ∧ (B.quote n).bidSize ≤ D)
    ∧ (0 < (B.quote n).askSize ∧ (B.quote n).askSize ≤ D) := by
  induction n with
  | zero => exact ⟨B.first_bid, B.first_ask⟩
  | succ n before =>
    cases B.event n with
    | atBid change _ size => exact ⟨change.queue before.1, size ▸ before.2⟩
    | atAsk change _ size => exact ⟨size ▸ before.1, change.queue before.2⟩

theorem demand_shares (n : ℕ) : demand (B.quote n) (B.quote (n + 1))
    = (D * (B.quote (n + 1)).bid + (B.quote (n + 1)).bidSize) - (D * (B.quote n).bid + (B.quote n).bidSize)
      + behind D (B.quote n).bid (B.quote (n + 1)).bid (B.quote (n + 1)).bidSize := by
  cases B.event n with
  | atBid change _ _ => exact change.shares
  | atAsk _ price size => simp [demand, behind, price, size]

theorem supply_shares (n : ℕ) : supply (B.quote n) (B.quote (n + 1))
    = (-D * (B.quote (n + 1)).ask + (B.quote (n + 1)).askSize) - (-D * (B.quote n).ask + (B.quote n).askSize)
      + behind D (-(B.quote n).ask) (-(B.quote (n + 1)).ask) (B.quote (n + 1)).askSize := by
  cases B.event n with
  | atBid _ price size => simp [supply, behind, price, size]
  | atAsk change _ _ =>
    have shares := change.shares
    simp only [neg_le_neg_iff, Int.cast_neg] at shares
    rw [supply, shares]
    ring

/-- **The formula of page 6.** If the queue at the best bid is full at the start, the best bid moves by the net number of
shares added there, divided by the depth and rounded up. The net number is what the imbalance counts at the bid less
what sweeps took behind the first queue. Nothing else about the orders matters. -/
theorem bid_change {m n : ℕ} (later : m ≤ n) (full : (B.quote m).bidSize = D) :
    (B.quote n).bid - (B.quote m).bid = ⌈(∑ i ∈ Ico m n, (demand (B.quote i) (B.quote (i + 1))
      - behind D (B.quote i).bid (B.quote (i + 1)).bid (B.quote (i + 1)).bidSize)) / D⌉ := by
  have total : ∑ i ∈ Ico m n, (demand (B.quote i) (B.quote (i + 1))
      - behind D (B.quote i).bid (B.quote (i + 1)).bid (B.quote (i + 1)).bidSize)
      = (D * (B.quote n).bid + (B.quote n).bidSize) - (D * (B.quote m).bid + (B.quote m).bidSize) := by
    rw [← sum_Ico_sub (fun i => D * (B.quote i).bid + (B.quote i).bidSize) later]
    exact sum_congr rfl fun i _ => by rw [demand_shares, add_sub_cancel_right]
  have depth := B.depth_pos
  obtain ⟨⟨low, high⟩, _⟩ := queues B n
  symm
  rw [Int.ceil_eq_iff, total, full, lt_div_iff₀ depth, div_le_iff₀ depth]
  push_cast
  constructor <;> nlinarith

/-- **Equation (1), for the imbalance that quotes show.** Whatever the orders of such a book were, the price change is the order flow imbalance plus
the shares that sweeps took unseen, those of buyers less those of sellers, over twice the depth, up to less than one tick. Without sweeps `B.unseen m
n = 0`, and this is the equation of the paper. -/
theorem price_change {m n : ℕ} (later : m ≤ n) :
    |B.priceChange m n - (B.imbalance m n + B.unseen m n) / (2 * D)| < 1 := by
  have total : B.imbalance m n = (D * ((B.quote n).bid + (B.quote n).ask) + (B.quote n).bidSize - (B.quote n).askSize)
      - (D * ((B.quote m).bid + (B.quote m).ask) + (B.quote m).bidSize - (B.quote m).askSize) - B.unseen m n := by
    rw [← sum_Ico_sub (fun i => D * ((B.quote i).bid + (B.quote i).ask : ℝ) + (B.quote i).bidSize
      - (B.quote i).askSize) later, Book.unseen, ← sum_sub_distrib]
    refine sum_congr rfl fun i _ => ?_
    rw [demand_shares, supply_shares]
    ring
  have depth := B.depth_pos
  obtain ⟨⟨a, b⟩, c, d⟩ := queues B n
  obtain ⟨⟨a', b'⟩, c', d'⟩ := queues B m
  have error : B.priceChange m n - (B.imbalance m n + B.unseen m n) / (2 * D)
      = (((B.quote m).bidSize - (B.quote n).bidSize) + ((B.quote n).askSize - (B.quote m).askSize)) / (2 * D) := by
    rw [total, Book.priceChange, Quote.mid, Quote.mid]
    field_simp
    ring
  rw [error, abs_lt, lt_div_iff₀ (by linarith), div_lt_iff₀ (by linarith)]
  constructor <;> linarith

end OneInterval

section Regression

variable {Interval : Type*} [Fintype Interval]

/-- Average over the intervals of a regression. -/
noncomputable def average (x : Interval → ℝ) : ℝ := (∑ k, x k) / Fintype.card Interval

noncomputable def covariance (x y : Interval → ℝ) : ℝ := average fun k => (x k - average x) * (y k - average y)

noncomputable def variance (x : Interval → ℝ) : ℝ := covariance x x

/-- Slope of the least-squares line of `y` on `x`, with a constant. -/
noncomputable def slope (x y : Interval → ℝ) : ℝ := covariance x y / variance x

/-- Share of the variance of `y` that the line explains. -/
noncomputable def rSquared (x y : Interval → ℝ) : ℝ := 1 - variance (fun k => y k - slope x y * x k) / variance y

theorem covariance_eq (x y : Interval → ℝ) :
    covariance x y = (average fun k => x k * y k) - average x * average y := by
  rcases isEmpty_or_nonempty Interval with h | h
  · simp [covariance, average]
  · have n : (Fintype.card Interval : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
    simp only [covariance, average, sub_mul, mul_sub, sum_sub_distrib, ← sum_mul, ← mul_sum, sum_const, card_univ,
      nsmul_eq_mul]
    field_simp
    ring

/-- The variance of what a line with slope `b` leaves over. -/
theorem variance_rest (x y : Interval → ℝ) (b : ℝ) :
    variance (fun k => y k - b * x k) = variance y - 2 * b * covariance x y + b ^ 2 * variance x := by
  simp only [variance, covariance_eq, average]
  have square : ∑ k, (y k - b * x k) * (y k - b * x k)
      = ∑ k, y k * y k - 2 * b * ∑ k, x k * y k + b ^ 2 * ∑ k, x k * x k := by
    simp only [mul_sum, ← sum_sub_distrib, ← sum_add_distrib]
    exact sum_congr rfl fun k _ => by ring
  have line : ∑ k, (y k - b * x k) = ∑ k, y k - b * ∑ k, x k := by rw [sum_sub_distrib, mul_sum]
  rw [square, line]
  ring

theorem variance_nonneg (x : Interval → ℝ) : 0 ≤ variance x :=
  div_nonneg (sum_nonneg fun _ _ => mul_self_nonneg _) (Nat.cast_nonneg _)

/-- Errors of at most `c` have a variance of at most `c ^ 2`. -/
theorem variance_le_sq (e : Interval → ℝ) {c : ℝ} (small : ∀ k, |e k| ≤ c) : variance e ≤ c ^ 2 := by
  have squares : ∑ k, e k * e k ≤ c ^ 2 * Fintype.card Interval := by
    calc ∑ k, e k * e k ≤ ∑ _k : Interval, c ^ 2 := sum_le_sum fun k _ => by
          have := abs_le.mp (small k); nlinarith
      _ = c ^ 2 * Fintype.card Interval := by simp [mul_comm]
  have mean : (average fun k => e k * e k) ≤ c ^ 2 := div_le_of_le_mul₀ (Nat.cast_nonneg _) (sq_nonneg c) squares
  rw [variance, covariance_eq]
  nlinarith [mul_self_nonneg (average e)]

/-- `slope` deserves its name: no other line leaves over a smaller variance. -/
theorem slope_is_best (x y : Interval → ℝ) (b : ℝ) (varies : 0 < variance x) :
    variance (fun k => y k - slope x y * x k) ≤ variance fun k => y k - b * x k := by
  have fitted : slope x y * variance x = covariance x y := div_mul_cancel₀ _ varies.ne'
  rw [variance_rest, variance_rest, ← fitted]
  linarith [mul_nonneg (sq_nonneg (slope x y - b)) varies.le]

/-- If every price change is `b` times the flow up to an error of at most `c`, least squares finds nearly `b`, and
leaves over a variance of at most `c ^ 2`. -/
theorem regression_of_a_line (x y : Interval → ℝ) (b : ℝ) {c : ℝ} (some_error : 0 ≤ c) (varies : 0 < variance x) (moves : 0 < variance y)
    (small : ∀ k, |y k - b * x k| ≤ c) :
    |slope x y - b| ≤ c / √(variance x) ∧ 1 - c ^ 2 / variance y ≤ rSquared x y := by
  have rest := variance_le_sq _ small
  constructor
  · have fitted : slope x y * variance x = covariance x y := div_mul_cancel₀ _ varies.ne'
    have best := variance_nonneg fun k => y k - slope x y * x k
    rw [variance_rest, ← fitted] at rest best
    have squared : (slope x y - b) ^ 2 ≤ (c / √(variance x)) ^ 2 := by
      rw [div_pow, Real.sq_sqrt varies.le, le_div_iff₀ varies]
      linarith
    exact abs_le_of_sq_le_sq squared (by positivity)
  · exact sub_le_sub_left ((div_le_div_iff_of_pos_right moves).mpr ((slope_is_best x y b varies).trans rest)) 1

end Regression

section Sample

variable {D : ℝ} (B : Book D) (time : ℕ → ℕ) (K : ℕ)

/-- The imbalances of `K` intervals; `time k` is the number of events up to the start of interval `k`. -/
noncomputable def Book.flows : Fin K → ℝ := fun k => B.imbalance (time k) (time (k + 1))

/-- The price changes of the same intervals, in ticks. -/
noncomputable def Book.changes : Fin K → ℝ := fun k => B.priceChange (time k) (time (k + 1))

/-- **Why the regression (2) works, why its slope falls with depth as in (3), and what spoils it.** Suppose that in no
interval the sweeps of one side take more than `s` levels, that is `s D` shares, unseen beyond those of the other. Then the least-squares
slope differs from `1 / (2 D)` by at most `1 + s / 2` over the standard deviation of the imbalance, and the R² is at
least one minus `(1 + s / 2) ^ 2` over the variance of the price changes in ticks. Both are bounds: the fit itself
may be better. With `s = 0` prices that move by many ticks must fit well. With large sweeps they need not. -/
theorem regression_finds_the_depth (ordered : Monotone time) (flow_varies : 0 < variance (B.flows time K))
    (price_moves : 0 < variance (B.changes time K)) {s : ℝ} (some_sweeps : 0 ≤ s)
    (sweeps : ∀ k : Fin K, |B.unseen (time k) (time (k + 1))| ≤ s * D) :
    |slope (B.flows time K) (B.changes time K) - 1 / (2 * D)| ≤ (1 + s / 2) / √(variance (B.flows time K))
      ∧ 1 - (1 + s / 2) ^ 2 / variance (B.changes time K) ≤ rSquared (B.flows time K) (B.changes time K) := by
  refine regression_of_a_line _ _ _ (by positivity) flow_varies price_moves fun k => ?_
  have line := abs_lt.mp (price_change B (ordered (Nat.le_succ k)))
  have few : |B.unseen (time k) (time (k + 1)) / (2 * D)| ≤ s / 2 := by
    have depth := B.depth_pos
    rw [abs_div, abs_of_pos (by linarith : 0 < 2 * D), div_le_iff₀ (by linarith)]
    linarith [sweeps k]
  rw [abs_le] at few
  rw [add_div, div_eq_inv_mul (B.imbalance _ _), ← one_div] at line
  simp only [Book.flows, Book.changes, abs_le]
  constructor <;> linarith [line.1, line.2, few.1, few.2]

end Sample

/-- The assumptions can hold: the first picture of page 5, where sales empty the best bid again and again. -/
noncomputable def selling : Book 5 where
  quote n := ⟨-n, 5, 10, 5⟩
  depth_pos := by norm_num
  first_bid := by norm_num
  first_ask := by norm_num
  event n := .atBid (by
    have : -((n + 1 : ℕ) : ℤ) = -(n : ℤ) - 1 - (0 : ℕ) := by push_cast; ring
    rw [this]
    exact .empty 0 (by norm_num) le_rfl) rfl rfl

/-- With `D = 5`, 15 shares sold move the bid by 3 ticks, as in the picture. -/
example : selling.imbalance 0 3 = -15 ∧ (selling.quote 3).bid - (selling.quote 0).bid = -3 := by
  constructor
  · norm_num [Book.imbalance, selling, demand, supply, sum_Ico_eq_sum_range, sum_range_succ]
  · simp [selling]

/-- One order sells 10 shares where 3 wait at the best bid. It takes these 3, the 5 of the next level and 2 of the level
after, where 3 are left. The bid falls by 10 / 5 = 2 ticks, but the imbalance counts only the first 3 shares. -/
example : ∃ sweep : Book 5, sweep.imbalance 0 1 = -3 ∧ (sweep.quote 1).bid - (sweep.quote 0).bid = -2
    ∧ sweep.unseen 0 1 = -7 := by
  refine ⟨⟨fun n => ⟨-2 * n, 3, 10, 5⟩, by norm_num, by norm_num, by norm_num, fun n => .atBid ?_ rfl rfl⟩, ?_, ?_, ?_⟩
  · have : (-2 * ((n + 1 : ℕ) : ℤ)) = -2 * n - 1 - (1 : ℕ) := by push_cast; ring
    rw [this]
    exact .empty 1 (by norm_num) (by norm_num)
  · norm_num [Book.imbalance, demand, supply]
  · norm_num
  · norm_num [Book.unseen, behind]

/-- Looked at after 0, 1 and 4 events, the first book also meets every assumption of the regression theorem, without sweeps. -/
example : Monotone (fun k : ℕ => k ^ 2) ∧ 0 < variance (selling.flows (fun k => k ^ 2) 2)
    ∧ 0 < variance (selling.changes (fun k => k ^ 2) 2) ∧ ∀ m n, selling.unseen m n = 0 := by
  refine ⟨fun a b h => Nat.pow_le_pow_left h 2, ?_, ?_, fun m n => by simp [Book.unseen, selling, behind]⟩
  · norm_num [variance, covariance, average, Book.flows, Book.imbalance, selling, demand, supply, Fin.sum_univ_two,
      sum_Ico_eq_sum_range, sum_range_succ]
  · norm_num [variance, covariance, average, Book.changes, Book.priceChange, Quote.mid, selling, Fin.sum_univ_two]

end OrderFlowImbalance
