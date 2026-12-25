module

public import Mathlib.Algebra.BigOperators.Field
public import Mathlib.Algebra.Order.BigOperators.Ring.Finset
public import Mathlib.Data.Nat.Choose.Cast
public import Mathlib.Data.Fintype.Perm
public import Mathlib.GroupTheory.Perm.Finite
public import Mathlib.Logic.Equiv.Fin.Basic
public import Mathlib.Order.Interval.Finset.Fin
public import Mathlib.Basic.Real.Basic
public import Mathlib.Algebra.BigOperators.Fin
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.Positivity

/-!
# Albers, Cucuringu, Howison and Shestopaloff (2025): why a backtest without delay earns too much

A signal that everybody sees sends several traders to the same quote, while its makers try to withdraw it. Whose message is handled first is a lottery
(section 5.1 of the paper). We count the orders of arrival and get the paper's formula. The larger the later gain, the more rivals come. So the
winners are missed more often than the losers, and the average order that is filled earns less than the average order on paper.
-/

@[expose] public section

open Finset

namespace ExploratoryLatency

/-- The messages that reach the exchange at about the same time: one for each maker who withdraws, ours, and one for each rival. -/
abbrev Message (takers makers : ℕ) := Fin makers ⊕ Option (Fin takers)

/-- Our message. -/
abbrev ours {takers makers : ℕ} : Message takers makers := Sum.inr none

/-- An order in which they are handled: every message gets one place. -/
abbrev Arrival (takers makers : ℕ) := Message takers makers ≃ Fin (makers + (takers + 1))

/-- Section 5.1: our order is filled when it is handled before every rival and at least one withdrawal comes after it. -/
def Fills {takers makers : ℕ} (place : Arrival takers makers) : Prop :=
  (∀ rival, place ours < place (.inr (some rival))) ∧ ∃ maker, place ours < place (.inl maker)

open Classical in
/-- The chance of a fill when every order of arrival is equally likely: the share of the orders of arrival in which we are filled. -/
noncomputable def lotteryChance (takers makers : ℕ) : ℝ :=
  (#{place : Arrival takers makers | Fills place} : ℝ) / Fintype.card (Arrival takers makers)

/-- Equation (16) of the paper for this chance: ours must be the first of the takers, and not all withdrawals may come before it. The paper
asks for at least one maker. Without any the formula says 0, although a quote that nobody withdraws goes to the first taker. -/
noncomputable def fillChance (takers makers : ℕ) : ℝ :=
  1 / (takers + 1) * (1 - 1 / ((takers + makers + 1).choose makers : ℝ))

/-- The two checks that the paper makes: one half against one maker, one third with one more taker. -/
example : fillChance 0 1 = 1 / 2 ∧ fillChance 1 1 = 1 / 3 := by
  constructor <;> norm_num [fillChance, Nat.choose]

section Counting

variable {n m : ℕ}

theorem card_arrival (n m : ℕ) : Fintype.card (Arrival n m) = (m + (n + 1)).factorial := by
  rw [Fintype.card_equiv (finSumFinEquiv.symm.trans (Equiv.sumCongr (Equiv.refl _) (finSuccEquiv n))).symm]
  simp

/-- One of the takers, ours (`none`) or a rival, is handled before all other takers. -/
def First (place : Arrival n m) (taker : Option (Fin n)) : Prop := ∀ other, other ≠ taker → place (.inr taker) < place (.inr other)

/-- We are the first taker, but every withdrawal came before. -/
def Late (place : Arrival n m) : Prop :=
  (∀ rival, place ours < place (.inr (some rival))) ∧ ∀ maker, place (.inl maker) < place ours

open Classical in
/-- Each of the `n + 1` takers is the first one in the same number of arrivals. -/
theorem card_first (n m : ℕ) : (n + 1) * #{p : Arrival n m | First p none} = (m + (n + 1)).factorial := by
  have same : ∀ t, #{p : Arrival n m | First p t} = #{p : Arrival n m | First p none} := fun t => by
    refine Finset.card_equiv ((Equiv.sumCongr (Equiv.refl _) (Equiv.swap none t)).equivCongr (Equiv.refl _)) fun p => ?_
    simp only [mem_filter, mem_univ, true_and]
    have renamed : ∀ x, ((Equiv.sumCongr (Equiv.refl _) (Equiv.swap none t)).equivCongr (Equiv.refl _)) p (.inr x)
        = p (.inr (Equiv.swap none t x)) := fun _ => rfl
    have moved : ∀ u v : Option (Fin n), u ≠ Equiv.swap none t v → Equiv.swap none t u ≠ v := fun u v h e => h (by
      rw [← e, Equiv.swap_apply_self])
    constructor
    · intro h u hu
      rw [renamed, renamed, Equiv.swap_apply_left]
      exact h _ (moved u t (by rwa [Equiv.swap_apply_right]))
    · intro h u hu
      have := h _ (moved u none (by rwa [Equiv.swap_apply_left]))
      rwa [renamed, renamed, Equiv.swap_apply_left, Equiv.swap_apply_self] at this
  have total : ∑ t : Option (Fin n), #{p : Arrival n m | First p t} = Fintype.card (Arrival n m) := by
    rw [← Finset.card_univ (α := Arrival n m), ← card_biUnion]
    · congr 1
      ext p
      simp only [mem_biUnion, mem_univ, mem_filter, true_and, iff_true]
      obtain ⟨t, -, ht⟩ := exists_min_image univ (fun t => p (.inr t)) (univ_nonempty (α := Option (Fin n)))
      refine ⟨t, fun u hu => lt_of_le_of_ne (ht u (mem_univ u)) fun e => hu ?_⟩
      exact (Sum.inr_injective (p.injective e)).symm
    · intro s _ t _ hst
      rw [Function.onFun, disjoint_left]
      intro p hs ht
      simp only [mem_filter, mem_univ, true_and] at hs ht
      exact absurd (hs t hst.symm) (not_lt.2 (ht s hst).le)
  simp only [same, sum_const, card_univ, Fintype.card_option, Fintype.card_fin, smul_eq_mul] at total
  rw [total, card_arrival]

/-- If we are late, exactly the `m` withdrawals came before us. -/
theorem place_of_late {p : Arrival n m} (h : Late p) : (p ours : ℕ) = m := by
  have before : Finset.Iio (p ours) = univ.image (p ∘ Sum.inl) := by
    ext x
    obtain ⟨y, rfl⟩ := p.surjective x
    simp only [mem_Iio, mem_image, mem_univ, true_and, Function.comp_apply, EmbeddingLike.apply_eq_iff_eq]
    constructor
    · intro hy
      rcases y with j | (_ | i)
      · exact ⟨j, rfl⟩
      · exact absurd hy (lt_irrefl _)
      · exact absurd hy (not_lt.2 (h.1 i).le)
    · rintro ⟨j, rfl⟩
      exact h.2 j
  have := congrArg Finset.card before
  rw [Fin.card_Iio, card_image_of_injective _ (p.injective.comp Sum.inl_injective)] at this
  simpa using this

open Classical in
/-- If we are late, the withdrawals before us can come in any order, and so can the rivals after us. -/
theorem card_late (n m : ℕ) : #{p : Arrival n m | Late p} = m.factorial * n.factorial := by
  let base : Arrival n m := (Equiv.sumCongr (Equiv.refl _) (finSuccEquiv n).symm).trans finSumFinEquiv
  have withdrawals : ∀ j : Fin m, (base (.inl j) : ℕ) = j := fun j => by simp [base]
  have own : (base ours : ℕ) = m := by simp [base]
  have rivals : ∀ i : Fin n, (base (.inr (some i)) : ℕ) = m + (i + 1) := fun i => by simp [base]
  let f : Equiv.Perm (Fin m) × Equiv.Perm (Fin n) → Arrival n m := fun x => (Equiv.sumCongr x.1 (Equiv.optionCongr x.2)).trans base
  have inj : Function.Injective f := by
    rintro ⟨a, b⟩ ⟨c, d⟩ h
    have key : ∀ y, Equiv.sumCongr a (Equiv.optionCongr b) y = Equiv.sumCongr c (Equiv.optionCongr d) y := fun y =>
      base.injective (congrArg (fun e : Arrival n m => e y) h)
    ext i
    · have := key (.inl i); simp at this; simp [this]
    · have := key (.inr (some i)); simp at this; simp [this]
  have all : ({p : Arrival n m | Late p} : Finset _) = univ.image f := by
    ext p
    simp only [mem_filter, mem_univ, true_and, mem_image]
    constructor
    · intro h
      have hp := place_of_late h
      let σ : Equiv.Perm (Message n m) := p.trans base.symm
      have hσ : ∀ y, base (σ y) = p y := fun y => by simp [σ]
      have maps : Set.MapsTo σ (Set.range Sum.inl) (Set.range Sum.inl) := by
        rintro _ ⟨j, rfl⟩
        have l : (p (.inl j) : ℕ) < m := by
          have := Fin.lt_def.1 (h.2 j)
          rwa [hp] at this
        rw [← hσ] at l
        rcases e : σ (.inl j) with k | (_ | i)
        · exact ⟨k, rfl⟩
        · rw [e, own] at l; omega
        · rw [e, rivals] at l; omega
      obtain ⟨⟨a, b⟩, hab⟩ := Equiv.Perm.mem_sumCongrHom_range_of_perm_mapsTo_inl maps
      have fixed : b none = none := by
        have : base (σ ours) = base ours := Fin.ext (by rw [hσ, hp, own])
        have := base.injective this
        rw [← hab] at this
        simpa using this
      have hb : Equiv.optionCongr (Equiv.removeNone b) = b := by
        ext1 x
        rcases x with _ | i
        · simp [fixed]
        · rw [Equiv.optionCongr_apply, Option.map_some]
          refine Equiv.removeNone_some b ?_
          rcases e : b (some i) with _ | j
          · exact absurd (b.injective (e.trans fixed.symm)) (by simp)
          · exact ⟨j, rfl⟩
      refine ⟨(a, Equiv.removeNone b), Equiv.ext fun y => ?_⟩
      rw [← hσ, ← hab]
      simp only [f, hb]
      rfl
    · rintro ⟨x, rfl⟩
      constructor
      · intro i
        rw [Fin.lt_def]
        simp only [f, Equiv.trans_apply, Equiv.sumCongr_apply, Sum.map_inr, Equiv.optionCongr_apply, Option.map_none, Option.map_some, own, rivals]
        omega
      · intro j
        rw [Fin.lt_def]
        simp only [f, Equiv.trans_apply, Equiv.sumCongr_apply, Sum.map_inr, Sum.map_inl, Equiv.optionCongr_apply, Option.map_none, own, withdrawals]
        omega
  rw [all, card_image_of_injective _ inj]
  simp [Fintype.card_perm]

/-- The share of the orders of arrival in which we are filled is equation (16). -/
theorem lotteryChance_eq (n m : ℕ) : lotteryChance n m = fillChance n m := by
  classical
  have split : #{p : Arrival n m | Fills p} + #{p : Arrival n m | Late p} = #{p : Arrival n m | First p none} := by
    rw [← card_union_of_disjoint]
    · congr 1
      ext p
      simp only [mem_union, mem_filter, mem_univ, true_and]
      constructor
      · rintro (h | h) (_ | i) hu
        exacts [absurd rfl hu, h.1 i, absurd rfl hu, h.1 i]
      · intro h
        have ahead : ∀ i : Fin n, p ours < p (.inr (some i)) := fun i => h _ (by simp)
        by_cases k : ∃ j : Fin m, p ours < p (.inl j)
        · exact .inl ⟨ahead, k⟩
        · exact .inr ⟨ahead, fun j => lt_of_le_of_ne (not_lt.1 fun l => k ⟨j, l⟩) fun e => by simpa using p.injective e⟩
    · rw [disjoint_left]
      intro p a b
      simp only [mem_filter, mem_univ, true_and] at a b
      obtain ⟨j, hj⟩ := a.2
      exact absurd hj (not_lt.2 (b.2 j).le)
  have a : ((n : ℝ) + 1) * #{p : Arrival n m | First p none} = (m + (n + 1)).factorial := by exact_mod_cast card_first n m
  have b : (#{p : Arrival n m | Late p} : ℝ) = m.factorial * n.factorial := by exact_mod_cast card_late n m
  have s : (#{p : Arrival n m | Fills p} : ℝ) + #{p : Arrival n m | Late p} = #{p : Arrival n m | First p none} := by exact_mod_cast split
  have c : ((n + m + 1).choose m : ℝ) * (m.factorial * ((n + 1) * n.factorial)) = (m + (n + 1)).factorial := by
    have := Nat.choose_mul_factorial_mul_factorial (show m ≤ m + (n + 1) by omega)
    rw [Nat.add_sub_cancel_left, Nat.factorial_succ n, mul_assoc] at this
    rw [show n + m + 1 = m + (n + 1) by ring]
    exact_mod_cast this
  have pos : (0 : ℝ) < (n + m + 1).choose m := by exact_mod_cast Nat.choose_pos (by omega)
  have f1 : (m.factorial : ℝ) ≠ 0 := by positivity
  have f2 : (n.factorial : ℝ) ≠ 0 := by positivity
  have filled : (#{p : Arrival n m | Fills p} : ℝ) = (m + (n + 1)).factorial / (n + 1) - m.factorial * n.factorial := by
    rw [← a, ← b]; field_simp; linarith
  rw [lotteryChance, card_arrival, filled, ← c, fillChance]
  field_simp

end Counting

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

/-- **The lottery for a quote.** If all orders of arrival are equally likely, our chance is equation (16), and with at least one maker who withdraws
every further rival lowers it. In a real market the order is not completely random: whoever is faster wins more often. -/
theorem lottery {makers : ℕ} (some_maker : 1 ≤ makers) :
    (∀ takers, lotteryChance takers makers = fillChance takers makers) ∧ StrictAnti fun takers => lotteryChance takers makers := by
  refine ⟨fun takers => lotteryChance_eq takers makers, ?_⟩
  simpa only [lotteryChance_eq] using fillChance_strictAnti some_maker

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
  /-- how many messages withdraw the quote: the same number at every moment, as in the paper. In a market more makers may withdraw before
  a large gain. That alone would not bring fewer fills in equation (16), for the quote is gone only after the last of them. -/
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

/-- Chance that the order of a moment is filled, by the lottery. -/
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

/-- **What the backtest invents, exactly.** The gain on paper minus the actual gain is a sum over all pairs of moments. It is large when the moment
with the larger gain is the one with the smaller chance of a fill. -/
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

/-- **The naive backtest is too good.** If the lottery alone decides about the fills, the number of withdrawals is always the same and a larger gain
never brings fewer rivals, the backtest is never below the truth, and it is above it as soon as one moment has both a larger gain and more rivals than
another. -/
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
