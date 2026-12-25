module

public import Common
public import Mathlib.Algebra.BigOperators.Intervals
public import Mathlib.Data.Fintype.Prod
public import Mathlib.Basic.Real.Basic
public import Mathlib.Data.Finset.Lattice.Fold

/-!
# Cartea, Donnelly and Jaimungal (2018): when should a market maker wait at the best price?

A maker offers one unit at the best bid, at the best ask, at both or at neither. The book is always in some state:
how the waiting size is split between the two sides, and how wide the spread is. The state decides how likely the next buy
and sell orders are and where the price goes after them. In one step only finitely many things can happen.

1. `no_rule_earns_more` is the verification theorem of the paper (Theorem 3), here in steps of time instead of continuous time. The best value is cash
   plus units at the mid-price plus a number that depends only on units, state and time left; a recursion finds this number, and no way of quoting,
   even one that remembers everything, earns more on average.
2. `fills_choose_the_moves` compares the two answers of the paper to the question who is filled (Tables 5 and 7) with a queue. If a coin decides, the
   profit per fill stays what it is when every market order fills the quote. If the fill is likelier when the price then goes further against the
   order, the profit per fill is not higher.
3. `quoting_gains_iff` is the account of a session: the maker gains exactly when the half-spreads earned are more than what the price took from the
   units held, plus the fees, plus the cost of closing what is left.
-/

@[expose] public section

open MeasureTheory Finset

namespace ImbalanceMarketMaking

section BestRule

variable {State Event : Type*} [Fintype Event]

/-- Section 3.1, in steps of time. `Event` lists what can happen in a step, each with a chance that depends on the state. -/
structure Market (State Event : Type*) [Fintype Event] where
  /-- chance of an event in a state -/
  chance : State → Event → ℝ
  chance_nonneg : ∀ J e, 0 ≤ chance J e
  chance_total : ∀ J, ∑ e, chance J e = 1
  /-- a market buy order comes: it fills a quote at the ask -/
  buys : State → Event → Bool
  /-- a market sell order comes: it fills a quote at the bid -/
  sells : State → Event → Bool
  /-- change of the mid-price -/
  move : State → Event → ℝ
  /-- the state afterwards -/
  next : State → Event → State
  /-- bid-ask spread -/
  spread : State → ℝ
  /-- the running penalty `φ` for units held -/
  penalty : ℝ
  /-- the largest number of units, long or short -/
  limit : ℤ

/-- The assumptions can hold together: a buy or a sell order comes with equal chances and moves the price by a quarter of a step. -/
noncomputable example : Market Unit Bool where
  chance _ _ := 1 / 2
  chance_nonneg _ _ := by norm_num
  chance_total _ := by simp
  buys _ e := e
  sells _ e := !e
  move _ e := if e then 1 / 4 else -1 / 4
  next _ _ := ()
  spread _ := 1
  penalty := 1 / 1000
  limit := 50

/-- Cash, units, mid-price and state of the book. -/
structure Position (State : Type*) where
  x : ℝ
  q : ℤ
  S : ℝ
  J : State

/-- Which quotes are in the book: `bid` and `ask` are the controls `γ⁻` and `γ⁺`. -/
structure Quotes where
  bid : Bool
  ask : Bool
  deriving DecidableEq, Fintype

namespace Market

variable (M : Market State Event)

/-- One unit bought in this step: the bid is quoted, the limit allows it and a sell order comes. -/
def bought (q : ℤ) (J : State) (g : Quotes) (e : Event) : ℤ := if g.bid ∧ q < M.limit ∧ M.sells J e then 1 else 0

/-- One unit sold in this step. -/
def sold (q : ℤ) (J : State) (g : Quotes) (e : Event) : ℤ := if g.ask ∧ -M.limit < q ∧ M.buys J e then 1 else 0

/-- Fills happen at the quotes of the old price, then the price and the state change. -/
noncomputable def after (p : Position State) (g : Quotes) (e : Event) : Position State where
  x := p.x + M.sold p.q p.J g e * (p.S + M.spread p.J / 2) - M.bought p.q p.J g e * (p.S - M.spread p.J / 2)
  q := p.q + M.bought p.q p.J g e - M.sold p.q p.J g e
  S := p.S + M.move p.J e
  J := M.next p.J e

/-- A way of quoting for `n` steps. What it does next may depend on everything that has happened. -/
inductive Plan (Event : Type*) : ℕ → Type _
  | stop : Plan Event 0
  | quote {n : ℕ} (g : Quotes) (rest : Event → Plan Event n) : Plan Event (n + 1)

/-- Expected wealth at the end, after the running penalty; units left are sold at the best price of the other side, equation (8). -/
noncomputable def worth : {n : ℕ} → Plan Event n → Position State → ℝ
  | 0, .stop, p => p.x + p.q * p.S - |(p.q : ℝ)| * (M.spread p.J / 2)
  | _ + 1, .quote g rest, p => -M.penalty * (p.q : ℝ) ^ 2 + ∑ e, M.chance p.J e * worth (rest e) (M.after p g e)

/-- What the quotes `g` add in one step, when `h` is the value of what follows. -/
noncomputable def gain (h : ℤ → State → ℝ) (q : ℤ) (J : State) (g : Quotes) : ℝ :=
  ∑ e, M.chance J e * ((M.bought q J g e + M.sold q J g e) * (M.spread J / 2)
    + (q + M.bought q J g e - M.sold q J g e : ℤ) * M.move J e + h (q + M.bought q J g e - M.sold q J g e) (M.next J e))

instance : Nonempty Quotes := ⟨⟨false, false⟩⟩

/-- **Equation (12)**, step by step: the value of trading on, beyond cash and units at the mid-price. -/
noncomputable def extra : ℕ → ℤ → State → ℝ
  | 0, q, J => -|(q : ℝ)| * (M.spread J / 2)
  | n + 1, q, J => -M.penalty * (q : ℝ) ^ 2 + univ.sup' univ_nonempty (M.gain (extra n) q J)

/-- If trading on is worth `h` whatever the cash and the price, one step with the quotes `g` is worth `gain`. -/
theorem one_step (h : ℤ → State → ℝ) (p : Position State) (g : Quotes) :
    ∑ e, M.chance p.J e * ((M.after p g e).x + (M.after p g e).q * (M.after p g e).S + h (M.after p g e).q (M.after p g e).J)
      = p.x + p.q * p.S + M.gain h p.q p.J g := by
  have all : p.x + p.q * p.S = ∑ e, M.chance p.J e * (p.x + p.q * p.S) := by
    rw [← sum_mul, M.chance_total, one_mul]
  rw [all, gain, ← sum_add_distrib]
  refine sum_congr rfl fun e _ => ?_
  simp only [after]
  push_cast
  ring

/-- **The verification theorem.** From any position, no way of quoting has an expected value above cash plus units at the
mid-price plus `extra`, and one way of quoting reaches it. -/
theorem no_rule_earns_more (n : ℕ) (p : Position State) :
    (∀ plan : Plan Event n, M.worth plan p ≤ p.x + p.q * p.S + M.extra n p.q p.J)
      ∧ ∃ plan : Plan Event n, M.worth plan p = p.x + p.q * p.S + M.extra n p.q p.J := by
  induction n generalizing p with
  | zero =>
    have same : M.worth (Plan.stop : Plan Event 0) p = p.x + p.q * p.S + M.extra 0 p.q p.J := by
      simp only [worth, extra]
      ring
    exact ⟨fun plan => by cases plan; exact same.le, _, same⟩
  | succ n known =>
    constructor
    · rintro (_ | ⟨g, rest⟩)
      have each : ∑ e, M.chance p.J e * M.worth (rest e) (M.after p g e)
          ≤ p.x + p.q * p.S + M.gain (M.extra n) p.q p.J g := by
        rw [← M.one_step]
        exact sum_le_sum fun e _ => mul_le_mul_of_nonneg_left ((known _).1 _) (M.chance_nonneg _ _)
      have most := le_sup' (M.gain (M.extra n) p.q p.J) (mem_univ g)
      simp only [worth, extra]
      linarith
    · obtain ⟨g, _, best⟩ := exists_mem_eq_sup' univ_nonempty (M.gain (M.extra n) p.q p.J)
      choose rest reached using fun e => (known (M.after p g e)).2
      refine ⟨.quote g rest, ?_⟩
      simp only [worth, extra, best, reached, M.one_step]
      ring

end Market

end BestRule

section Fills

/-- Average profit of the filled orders of one state of the book. `μ` is the distribution of the price move against the order
after a market order of the other side, `fill` the chance of being filled given that move, `half` half of the spread. -/
noncomputable def perFill (μ : Measure ℝ) (half : ℝ) (fill : ℝ → ℝ) : ℝ := (∫ y, (half - y) * fill y ∂μ) / ∫ y, fill y ∂μ

/-- **Who is filled decides the profit.** (1) The profit per fill is the one of an order that every market order fills, minus the covariance of fill
and move divided by the chance of a fill. (2) If a coin fills the order, as in Table 7 of the paper, nothing changes per fill, however rare fills are.
(3) If a fill is likelier the further the price then goes against the order, as at the end of a queue that must be emptied first, the profit per fill
is not higher than with certain fills. -/
theorem fills_choose_the_moves (μ : Measure ℝ) [IsProbabilityMeasure μ] (half : ℝ) (move_int : Integrable (fun y => y) μ) :
    (∀ fill : ℝ → ℝ, Integrable fill μ → Integrable (fun y => y * fill y) μ → 0 < ∫ y, fill y ∂μ →
      perFill μ half fill = perFill μ half (fun _ => 1)
        - ((∫ y, y * fill y ∂μ) - (∫ y, y ∂μ) * ∫ y, fill y ∂μ) / ∫ y, fill y ∂μ)
    ∧ (∀ coin : ℝ, 0 < coin → perFill μ half (fun _ => coin) = perFill μ half (fun _ => 1))
    ∧ ∀ fill : ℝ → ℝ, Monotone fill → Integrable fill μ → Integrable (fun y => y * fill y) μ → 0 < ∫ y, fill y ∂μ →
      perFill μ half fill ≤ perFill μ half (fun _ => 1) := by
  have certain : perFill μ half (fun _ => 1) = half - ∫ y, y ∂μ := by
    simp only [perFill, mul_one, integral_const, probReal_univ, one_smul, div_one]
    rw [integral_sub (integrable_const _) move_int, integral_const, probReal_univ, one_smul]
  have general : ∀ fill : ℝ → ℝ, Integrable fill μ → Integrable (fun y => y * fill y) μ → 0 < ∫ y, fill y ∂μ →
      perFill μ half fill = perFill μ half (fun _ => 1)
        - ((∫ y, y * fill y ∂μ) - (∫ y, y ∂μ) * ∫ y, fill y ∂μ) / ∫ y, fill y ∂μ := by
    intro fill fill_int both_int some_fills
    have split : ∫ y, (half - y) * fill y ∂μ = half * (∫ y, fill y ∂μ) - ∫ y, y * fill y ∂μ := by
      simp only [sub_mul]
      rw [integral_sub (fill_int.const_mul half) both_int, integral_const_mul]
    rw [certain, perFill, split]
    field_simp
    ring
  refine ⟨general, fun coin positive => ?_, fun fill rising fill_int both_int some_fills => ?_⟩
  · simp only [perFill, integral_mul_const, integral_const, probReal_univ, one_smul, mul_one, div_one]
    field_simp
  · have related := Common.falling_against_rising μ (gain := fill) (fill := fun y => -y) rising (fun a b h => neg_le_neg h)
      fill_int move_int.neg (both_int.neg.congr (Filter.Eventually.of_forall fun y => by simp only [Pi.neg_apply]; ring))
    have flip : ∫ y, fill y * -y ∂μ = -∫ y, y * fill y ∂μ := by
      rw [← integral_neg]
      exact integral_congr_ae (Filter.Eventually.of_forall fun y => by ring)
    rw [flip, integral_neg] at related
    rw [general fill fill_int both_int some_fills]
    refine sub_le_self _ (div_nonneg ?_ some_fills.le)
    linarith

end Fills

section Session

/-- One session of a maker who starts with nothing. In step `k` the bid is filled `buy k` times and the ask `sell k` times, `half k`
away from the mid-price `S k`; then the price moves to `S (k + 1)`. Every fill pays `fee`. -/
structure Session where
  S : ℕ → ℝ
  half : ℕ → ℝ
  buy : ℕ → ℝ
  sell : ℕ → ℝ
  fee : ℝ

namespace Session

variable (A : Session)

/-- Units held after `n` steps. -/
noncomputable def units (n : ℕ) : ℝ := ∑ k ∈ range n, (A.buy k - A.sell k)

/-- Cash after `n` steps: the bid buys below the mid-price, the ask sells above it. -/
noncomputable def cash (n : ℕ) : ℝ :=
  ∑ k ∈ range n, (A.sell k * (A.S k + A.half k) - A.buy k * (A.S k - A.half k) - A.fee * (A.buy k + A.sell k))

/-- Number of fills. -/
noncomputable def fills (n : ℕ) : ℝ := ∑ k ∈ range n, (A.buy k + A.sell k)

/-- Half-spreads earned. -/
noncomputable def earned (n : ℕ) : ℝ := ∑ k ∈ range n, A.half k * (A.buy k + A.sell k)

/-- What the moves of the price took from the units held: positive when it fell while the maker held units or rose while the maker had sold more than
they held. -/
noncomputable def taken (n : ℕ) : ℝ := -∑ k ∈ range n, A.units (k + 1) * (A.S (k + 1) - A.S k)

/-- Wealth at the end, when closing the units that are left costs `closing` against the mid-price. -/
noncomputable def result (n : ℕ) (closing : ℝ) : ℝ := A.cash n + A.units n * A.S n - closing

/-- The account of a session. -/
theorem account (n : ℕ) (closing : ℝ) :
    A.result n closing = A.earned n - A.taken n - A.fee * A.fills n - closing := by
  have sofar : ∀ n, A.cash n + A.units n * A.S n = A.earned n - A.taken n - A.fee * A.fills n := by
    intro n
    induction n with
    | zero => simp [cash, units, earned, taken, fills]
    | succ n known =>
      have more : A.units (n + 1) = A.units n + (A.buy n - A.sell n) := by simp only [units, sum_range_succ]
      simp only [taken, sum_range_succ, cash, earned, fills, neg_add] at known ⊢
      rw [more]
      linarith
  rw [result, sofar]

/-- **The condition.** Per fill, the maker gains exactly when half of the spread exceeds what the price took back, the fee and the share of the
closing cost. No forecast and no rule of quoting can avoid this sum. -/
theorem quoting_gains_iff (n : ℕ) (closing : ℝ) (some_fills : 0 < A.fills n) :
    0 < A.result n closing
      ↔ A.taken n / A.fills n + A.fee + closing / A.fills n < A.earned n / A.fills n := by
  rw [account, ← sub_pos (b := _ + _)]
  have scale : A.earned n / A.fills n - (A.taken n / A.fills n + A.fee + closing / A.fills n)
      = (A.earned n - A.taken n - A.fee * A.fills n - closing) / A.fills n := by
    field_simp
    ring
  rw [scale, div_pos_iff_of_pos_right some_fills]

end Session

end Session

end ImbalanceMarketMaking
