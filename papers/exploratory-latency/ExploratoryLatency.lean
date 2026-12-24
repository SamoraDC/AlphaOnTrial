module

public import Mathlib.Algebra.BigOperators.Field
public import Mathlib.Algebra.Order.BigOperators.Ring.Finset
public import Mathlib.Data.Nat.Choose.Cast
public import Mathlib.Basic.Real.Basic
public import Mathlib.Algebra.BigOperators.Fin
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.Positivity

/-!
# Albers, Cucuringu, Howison and Shestopaloff (2025): why a backtest without delay earns too much

A signal that everybody sees sends several traders to the same quote, while its makers try to withdraw it. Whose message is
handled first is a lottery, section 5.1 of the paper. The larger the later gain, the more rivals come. So the winners
are missed more often than the losers, and the average order that is filled earns less than the average order on paper.
-/

@[expose] public section

open Finset

namespace ExploratoryLatency

/-- Equation (16): the chance that our order gets the quote when `takers` others want it and `makers` messages withdraw
it, all in random order. Ours must be the first of the takers, and not all withdrawals may come before the first taker. -/
noncomputable def fillChance (takers makers : ℕ) : ℝ :=
  1 / (takers + 1) * (1 - 1 / ((takers + makers + 1).choose makers : ℝ))

/-- The two checks that the paper makes: one half against one maker, one third with one more taker. -/
example : fillChance 0 1 = 1 / 2 ∧ fillChance 1 1 = 1 / 3 := by
  constructor <;> norm_num [fillChance, Nat.choose]

/-- One more rival lowers the chance, whatever the number of makers who withdraw. -/
theorem fillChance_succ_lt {makers : ℕ} (some_maker : 1 ≤ makers) (takers : ℕ) :
    fillChance (takers + 1) makers < fillChance takers makers := by
  set n := takers
  set m := makers
  have grow : ((n + m + 2).choose m : ℝ) * (n + 2) = ((n + m + 1).choose m : ℝ) * (n + m + 2) := by
    have := Nat.choose_mul_succ_eq (n + m + 1) m
    have shift : n + m + 1 + 1 - m = n + 2 := by omega
    rw [shift] at this
    exact_mod_cast this.symm
  have many : (m : ℝ) + 1 < (n + m + 2).choose m := by
    have base : (m + 2).choose m ≤ (n + m + 2).choose m := Nat.choose_le_choose m (by omega)
    have value : (m + 2).choose m = (m + 1).choose (m - 1) + (m + 1).choose m := by
      have := Nat.choose_succ_succ (m + 1) (m - 1)
      rwa [Nat.succ_eq_add_one, Nat.succ_eq_add_one, Nat.sub_add_cancel some_maker] at this
    have first : (m + 1).choose m = m + 1 := Nat.choose_succ_self_right m
    have second : 0 < (m + 1).choose (m - 1) := Nat.choose_pos (by omega)
    have : m + 1 < (n + m + 2).choose m := by omega
    exact_mod_cast this
  have here : (0 : ℝ) < (n + m + 1).choose m := by exact_mod_cast Nat.choose_pos (by omega)
  have there : (0 : ℝ) < (n + m + 2).choose m := by exact_mod_cast Nat.choose_pos (by omega)
  have hn : (0 : ℝ) ≤ n := Nat.cast_nonneg n
  have hm : (0 : ℝ) ≤ m := Nat.cast_nonneg m
  have old : ((n + m + 1).choose m : ℝ) = (n + m + 2).choose m * (n + 2) / (n + m + 2) := by
    rw [eq_div_iff (by positivity)]; exact grow.symm
  have key : fillChance n m - fillChance (n + 1) m
      = (((n + m + 2).choose m : ℝ) - (m + 1)) / ((n + 1) * (n + 2) * (n + m + 2).choose m) := by
    have index : n + 1 + m + 1 = n + m + 2 := by ring
    simp only [fillChance, index, old]
    push_cast
    field_simp
    ring
  have : 0 < fillChance n m - fillChance (n + 1) m := by
    rw [key]
    exact div_pos (by linarith) (by positivity)
  linarith

theorem fillChance_strictAnti {makers : ℕ} (some_maker : 1 ≤ makers) : StrictAnti fun takers => fillChance takers makers :=
  strictAnti_nat_of_succ_lt (fillChance_succ_lt some_maker)

theorem fillChance_pos {makers : ℕ} (some_maker : 1 ≤ makers) (takers : ℕ) : 0 < fillChance takers makers := by
  have two : 1 < (takers + makers + 1).choose makers := by
    have : (makers + 1).choose makers ≤ (takers + makers + 1).choose makers := Nat.choose_le_choose _ (by omega)
    rw [Nat.choose_succ_self_right] at this
    omega
  have two' : (1 : ℝ) < (takers + makers + 1).choose makers := by exact_mod_cast two
  have : 1 / ((takers + makers + 1).choose makers : ℝ) < 1 := (div_lt_one (by linarith)).2 two'
  exact mul_pos (by positivity) (by linarith)

variable {Moment : Type*} [Fintype Moment]

/-- The moments at which a strategy sends an order. -/
structure Strategy (Moment : Type*) [Fintype Moment] where
  /-- how often each kind of moment comes -/
  weight : Moment → ℝ
  /-- gain of an order that gets the price it saw, in basis points -/
  gain : Moment → ℝ
  /-- how many others send an order for the same quote -/
  rivals : Moment → ℕ
  /-- how many messages withdraw the quote -/
  makers : ℕ
  weight_pos : ∀ s, 0 < weight s
  weight_sum : ∑ s, weight s = 1
  some_maker : 1 ≤ makers
  /-- the assumption of the paper's toy model: a larger gain never brings fewer rivals -/
  crowded : ∀ s t, gain s < gain t → rivals s ≤ rivals t

/-- A strategy with two kinds of moments; the assumptions can hold together. -/
noncomputable example : Strategy (Fin 2) where
  weight := fun _ => 1 / 2
  gain := fun s => 3 * (s.val : ℝ)
  rivals := fun s => 2 * s.val
  makers := 1
  weight_pos := fun _ => by norm_num
  weight_sum := by norm_num
  some_maker := le_refl 1
  crowded := by
    intro s t less
    have : (s.val : ℝ) < t.val := by linarith
    have : s.val < t.val := by exact_mod_cast this
    omega

namespace Strategy

variable (S : Strategy Moment)

/-- Chance that the order of a moment is filled. -/
noncomputable def fill (s : Moment) : ℝ := fillChance (S.rivals s) S.makers

/-- Naive PnL of Table 8: every order gets the price it saw. -/
noncomputable def onPaper : ℝ := ∑ s, S.weight s * S.gain s

/-- Share of the orders that are filled. -/
noncomputable def filled : ℝ := ∑ s, S.weight s * S.fill s

/-- Actual PnL of Table 8: the average over the orders that are filled. -/
noncomputable def actual : ℝ := (∑ s, S.weight s * S.fill s * S.gain s) / S.filled

/-- Profit per order sent, when a filled order also pays `cost`: spread and fees. -/
noncomputable def profit (cost : ℝ) : ℝ := ∑ s, S.weight s * S.fill s * (S.gain s - cost)

theorem filled_pos [Nonempty Moment] : 0 < S.filled :=
  sum_pos (fun s _ => mul_pos (S.weight_pos s) (fillChance_pos S.some_maker _)) univ_nonempty

/-- **What the backtest invents, exactly.** Paper gain minus actual gain compares all pairs of moments: it is large when the
moment with the larger gain is the one with the smaller chance. -/
theorem invented [Nonempty Moment] :
    S.onPaper - S.actual
      = (∑ s, ∑ t, S.weight s * S.weight t * ((S.gain t - S.gain s) * (S.fill s - S.fill t))) / (2 * S.filled) := by
  have positive := S.filled_pos
  have expand : ∑ s, ∑ t, S.weight s * S.weight t * ((S.gain t - S.gain s) * (S.fill s - S.fill t))
      = 2 * (S.onPaper * S.filled - ∑ s, S.weight s * S.fill s * S.gain s) := by
    have split : ∀ s t, S.weight s * S.weight t * ((S.gain t - S.gain s) * (S.fill s - S.fill t))
        = (S.weight s * S.fill s) * (S.weight t * S.gain t) - S.weight s * (S.weight t * S.fill t * S.gain t)
          - (S.weight s * S.fill s * S.gain s) * S.weight t + (S.weight s * S.gain s) * (S.weight t * S.fill t) :=
      fun s t => by ring
    simp only [split, sum_add_distrib, sum_sub_distrib, ← mul_sum, ← sum_mul, S.weight_sum, onPaper, filled]
    ring
  rw [expand, actual]
  field_simp

/-- **The naive backtest is too good.** It is never below the truth, and it is above it as soon as one moment has both a
larger gain and more rivals than another. -/
theorem backtest_too_good :
    (Nonempty Moment → S.actual ≤ S.onPaper) ∧
      ((∃ s t, S.gain s < S.gain t ∧ S.rivals s < S.rivals t) → S.actual < S.onPaper) := by
  have chance := fillChance_strictAnti S.some_maker
  have each : ∀ s t, 0 ≤ S.weight s * S.weight t * ((S.gain t - S.gain s) * (S.fill s - S.fill t)) := fun s t => by
    refine mul_nonneg (mul_pos (S.weight_pos s) (S.weight_pos t)).le ?_
    rcases lt_trichotomy (S.gain s) (S.gain t) with h | h | h
    · exact mul_nonneg (by linarith) (sub_nonneg.2 (chance.antitone (S.crowded s t h)))
    · simp [h]
    · exact mul_nonneg_of_nonpos_of_nonpos (by linarith) (sub_nonpos.2 (chance.antitone (S.crowded t s h)))
  constructor
  · intro _
    have := S.invented
    have : 0 ≤ S.onPaper - S.actual := by
      rw [this]
      exact div_nonneg (sum_nonneg fun s _ => sum_nonneg fun t _ => each s t) (by linarith [S.filled_pos])
    linarith
  · rintro ⟨s, t, gain, rivals⟩
    have : Nonempty Moment := ⟨s⟩
    have pair : 0 < S.weight s * S.weight t * ((S.gain t - S.gain s) * (S.fill s - S.fill t)) :=
      mul_pos (mul_pos (S.weight_pos s) (S.weight_pos t)) (mul_pos (by linarith) (sub_pos.2 (chance rivals)))
    have : 0 < S.onPaper - S.actual := by
      rw [S.invented]
      refine div_pos ?_ (by linarith [S.filled_pos])
      refine sum_pos' (fun s _ => sum_nonneg fun t _ => each s t) ⟨s, mem_univ s, ?_⟩
      exact sum_pos' (fun t _ => each s t) ⟨t, mem_univ t, pair⟩
    linarith

/-- **When it pays.** The strategy earns money exactly when the gain on paper covers the cost of a trade and what the backtest
invents. So a strategy whose paper gain does not cover its cost earns nothing in this model, however few its rivals. -/
theorem pays_iff [Nonempty Moment] (cost : ℝ) :
    (0 < S.profit cost ↔ cost + (S.onPaper - S.actual) < S.onPaper) ∧ (S.onPaper ≤ cost → S.profit cost ≤ 0) := by
  have positive := S.filled_pos
  have total : S.profit cost = S.filled * (S.actual - cost) := by
    have : S.filled * S.actual = ∑ s, S.weight s * S.fill s * S.gain s := by
      rw [actual]; field_simp
    rw [mul_sub, this, profit, filled, sum_mul, ← sum_sub_distrib]
    exact sum_congr rfl fun s _ => by ring
  constructor
  · rw [total, mul_pos_iff_of_pos_left positive]
    constructor <;> intro h <;> linarith
  · intro dear
    have := S.backtest_too_good.1 ‹_›
    rw [total]
    exact mul_nonpos_of_nonneg_of_nonpos positive.le (by linarith)

end Strategy

end ExploratoryLatency
