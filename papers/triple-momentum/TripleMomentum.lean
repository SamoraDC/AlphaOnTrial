module

public import Common
public import Mathlib.Algebra.BigOperators.Field
public import Mathlib.Data.Fintype.BigOperators

/-!
# Chen, Chen, Hsin and Lee (2014): do three signals at once show that investors misjudge them together?

Stocks are sorted into fifths by revenue surprise, earnings surprise and past return. The paper finds that returns rise with every
signal and that the stocks which are best in all three beat those which are worst in all three by most, and reads this as a sign that
investors underestimate the *joint* meaning of the news. Here every signal first adds its own part to the expected return and nothing
depends on two signals at once: both patterns are there all the same. Then a joint part is added, to see which numbers would show it. The
paper has such a number too: price momentum is stronger after good earnings than after bad ones (Table 7).
-/

@[expose] public section

open Finset

namespace TripleMomentum

variable {Stock : Type*}

/-- Three signals in fifths, `0` the worst and `4` the best, and what each of them adds to the expected return, whatever the others say. -/
structure Separate (Stock : Type*) where
  revenue : Stock → Fin 5
  earnings : Stock → Fin 5
  price : Stock → Fin 5
  base : ℝ
  fromRevenue : Fin 5 → ℝ
  fromEarnings : Fin 5 → ℝ
  fromPrice : Fin 5 → ℝ

namespace Separate

/-- Expected return of a stock. -/
def expected (M : Separate Stock) (i : Stock) : ℝ :=
  M.base + M.fromRevenue (M.revenue i) + M.fromEarnings (M.earnings i) + M.fromPrice (M.price i)

/-- What the best fifth of a signal earns more than the worst when the other signals are the same. -/
def ownPart (g : Fin 5 → ℝ) : ℝ := g 4 - g 0

end Separate

open Separate

/-- Average over a portfolio in which every stock counts the same. -/
noncomputable def average (S : Finset Stock) (x : Stock → ℝ) : ℝ := (∑ i ∈ S, x i) / S.card

/-- What the portfolio `long` earns more than the portfolio `short`. -/
noncomputable def spread (long short : Finset Stock) (x : Stock → ℝ) : ℝ := average long x - average short x

theorem average_of_equal {S : Finset Stock} (some : S.Nonempty) {x : Stock → ℝ} {c : ℝ} (h : ∀ i ∈ S, x i = c) : average S x = c := by
  have : (S.card : ℝ) ≠ 0 := by exact_mod_cast some.card_pos.ne'
  rw [average, sum_congr rfl h, sum_const, nsmul_eq_mul, mul_div_cancel_left₀ _ this]

theorem average_add (S : Finset Stock) (x y : Stock → ℝ) : average S (fun i => x i + y i) = average S x + average S y := by
  simp only [average, sum_add_distrib, add_div]

/-- **The crossed strategy earns the sum of the three parts.** No joint mistake is needed for its large return. -/
theorem the_triple_is_the_sum (M : Separate Stock) {best worst : Finset Stock} (someBest : best.Nonempty) (someWorst : worst.Nonempty)
    (inBest : ∀ i ∈ best, M.revenue i = 4 ∧ M.earnings i = 4 ∧ M.price i = 4)
    (inWorst : ∀ i ∈ worst, M.revenue i = 0 ∧ M.earnings i = 0 ∧ M.price i = 0) :
    spread best worst M.expected = ownPart M.fromRevenue + ownPart M.fromEarnings + ownPart M.fromPrice := by
  have high : average best M.expected = M.base + M.fromRevenue 4 + M.fromEarnings 4 + M.fromPrice 4 :=
    average_of_equal someBest fun i hi => by obtain ⟨r, e, p⟩ := inBest i hi; simp only [expected, r, e, p]
  have low : average worst M.expected = M.base + M.fromRevenue 0 + M.fromEarnings 0 + M.fromPrice 0 :=
    average_of_equal someWorst fun i hi => by obtain ⟨r, e, p⟩ := inWorst i hi; simp only [expected, r, e, p]
  rw [spread, high, low]; simp only [ownPart]; ring

/-- **Returns rise with every signal anyway.** If each part rises with its signal, a stock that is better in one signal and not worse in
the others has the higher expected return. The pattern says nothing about how investors judge the signals together. -/
theorem returns_rise_with_every_signal (M : Separate Stock) (r : StrictMono M.fromRevenue) (e : StrictMono M.fromEarnings)
    (p : StrictMono M.fromPrice) {i j : Stock} (hr : M.revenue i ≤ M.revenue j) (he : M.earnings i ≤ M.earnings j)
    (hp : M.price i ≤ M.price j) (better : M.revenue i < M.revenue j ∨ M.earnings i < M.earnings j ∨ M.price i < M.price j) :
    M.expected i < M.expected j := by
  have r₀ := r.monotone hr
  have e₀ := e.monotone he
  have p₀ := p.monotone hp
  unfold expected
  rcases better with h | h | h
  · linarith [r h]
  · linarith [e h]
  · linarith [p h]

/-- Good news of the signal `s` is more common in `long` than in `short`: whatever rises with the signal is larger on average. -/
def GoesWith (s : Stock → Fin 5) (long short : Finset Stock) : Prop :=
  ∀ g : Fin 5 → ℝ, Monotone g → average short (fun i => g (s i)) ≤ average long (fun i => g (s i))

/-- A single sort earns its own part and what its stocks have of the other two signals. -/
theorem a_single_sort (base : ℝ) (own : Fin 5 → ℝ) (s : Stock → Fin 5) (x y : Stock → ℝ) {long short : Finset Stock}
    (someLong : long.Nonempty) (someShort : short.Nonempty) (inLong : ∀ i ∈ long, s i = 4) (inShort : ∀ i ∈ short, s i = 0) :
    spread long short (fun i => base + own (s i) + x i + y i) = ownPart own + spread long short x + spread long short y := by
  have split (S : Finset Stock) (c : ℝ) (some : S.Nonempty) (h : ∀ i ∈ S, base + own (s i) = c) :
      average S (fun i => base + own (s i) + x i + y i) = c + average S x + average S y := by
    rw [average_add S (fun i => base + own (s i) + x i) y, average_add S (fun i => base + own (s i)) x, average_of_equal some h]
  rw [spread, split long (base + own 4) someLong fun i hi => by rw [inLong i hi],
    split short (base + own 0) someShort fun i hi => by rw [inShort i hi]]
  simp only [spread, ownPart]; ring

/-- **Single sorts count the others too.** When good news in one signal tends to come with good news in the others, the three single
strategies together earn at least as much as the crossed one: 1.77% against 1.44% in the paper. -/
theorem single_sorts_count_the_others (M : Separate Stock) {best worst highR lowR highE lowE highP lowP : Finset Stock}
    (someBest : best.Nonempty) (someWorst : worst.Nonempty)
    (inBest : ∀ i ∈ best, M.revenue i = 4 ∧ M.earnings i = 4 ∧ M.price i = 4)
    (inWorst : ∀ i ∈ worst, M.revenue i = 0 ∧ M.earnings i = 0 ∧ M.price i = 0)
    (r : Monotone M.fromRevenue) (e : Monotone M.fromEarnings) (p : Monotone M.fromPrice)
    (hR : highR.Nonempty) (lR : lowR.Nonempty) (inHighR : ∀ i ∈ highR, M.revenue i = 4) (inLowR : ∀ i ∈ lowR, M.revenue i = 0)
    (hE : highE.Nonempty) (lE : lowE.Nonempty) (inHighE : ∀ i ∈ highE, M.earnings i = 4) (inLowE : ∀ i ∈ lowE, M.earnings i = 0)
    (hP : highP.Nonempty) (lP : lowP.Nonempty) (inHighP : ∀ i ∈ highP, M.price i = 4) (inLowP : ∀ i ∈ lowP, M.price i = 0)
    (earningsWithR : GoesWith M.earnings highR lowR) (priceWithR : GoesWith M.price highR lowR)
    (revenueWithE : GoesWith M.revenue highE lowE) (priceWithE : GoesWith M.price highE lowE)
    (revenueWithP : GoesWith M.revenue highP lowP) (earningsWithP : GoesWith M.earnings highP lowP) :
    spread best worst M.expected ≤ spread highR lowR M.expected + spread highE lowE M.expected + spread highP lowP M.expected := by
  have single_r := a_single_sort M.base M.fromRevenue M.revenue (fun i => M.fromEarnings (M.earnings i))
    (fun i => M.fromPrice (M.price i)) hR lR inHighR inLowR
  have single_e := a_single_sort M.base M.fromEarnings M.earnings (fun i => M.fromRevenue (M.revenue i))
    (fun i => M.fromPrice (M.price i)) hE lE inHighE inLowE
  have single_p := a_single_sort M.base M.fromPrice M.price (fun i => M.fromRevenue (M.revenue i))
    (fun i => M.fromEarnings (M.earnings i)) hP lP inHighP inLowP
  have as_r : M.expected = fun i => M.base + M.fromRevenue (M.revenue i) + M.fromEarnings (M.earnings i) + M.fromPrice (M.price i) := rfl
  have as_e : M.expected = fun i => M.base + M.fromEarnings (M.earnings i) + M.fromRevenue (M.revenue i) + M.fromPrice (M.price i) := by
    funext i; simp only [expected]; ring
  have as_p : M.expected = fun i => M.base + M.fromPrice (M.price i) + M.fromRevenue (M.revenue i) + M.fromEarnings (M.earnings i) := by
    funext i; simp only [expected]; ring
  rw [the_triple_is_the_sum M someBest someWorst inBest inWorst]
  have from_r : ownPart M.fromRevenue ≤ spread highR lowR M.expected := by
    rw [as_r, single_r]; have := earningsWithR _ e; have := priceWithR _ p; simp only [spread]; linarith
  have from_e : ownPart M.fromEarnings ≤ spread highE lowE M.expected := by
    rw [as_e, single_e]; have := revenueWithE _ r; have := priceWithE _ p; simp only [spread]; linarith
  have from_p : ownPart M.fromPrice ≤ spread highP lowP M.expected := by
    rw [as_p, single_p]; have := revenueWithP _ r; have := earningsWithP _ e; simp only [spread]; linarith
  linarith

/-- Expected return when earnings and price together add something that neither adds alone. -/
def Separate.withJoint (M : Separate Stock) (joint : Fin 5 → Fin 5 → ℝ) (i : Stock) : ℝ := M.expected i + joint (M.earnings i) (M.price i)

/-- **What shows a joint mistake.** It leaves two different traces, and either can be there without the other.
* The crossed return differs from the sum of the parts by what the best corner gets more than the worst one.
* The price strategy among stocks with the best earnings (`goodUp` minus `goodDown`) and among those with the worst (`badUp` minus `badDown`)
  differ by what agreeing signals get more than contradicting ones. Revenue is in the same fifth `k` in all four, to look at one pair.

The paper has 1.44% against a sum of 1.37%, and 0.92% against 0.45%. -/
theorem what_shows_a_joint_mistake (M : Separate Stock) (joint : Fin 5 → Fin 5 → ℝ) (k : Fin 5)
    {best worst goodUp goodDown badUp badDown : Finset Stock} (someBest : best.Nonempty) (someWorst : worst.Nonempty)
    (gu : goodUp.Nonempty) (gd : goodDown.Nonempty) (bu : badUp.Nonempty) (bd : badDown.Nonempty)
    (inBest : ∀ i ∈ best, M.revenue i = 4 ∧ M.earnings i = 4 ∧ M.price i = 4)
    (inWorst : ∀ i ∈ worst, M.revenue i = 0 ∧ M.earnings i = 0 ∧ M.price i = 0)
    (inGoodUp : ∀ i ∈ goodUp, M.revenue i = k ∧ M.earnings i = 4 ∧ M.price i = 4)
    (inGoodDown : ∀ i ∈ goodDown, M.revenue i = k ∧ M.earnings i = 4 ∧ M.price i = 0)
    (inBadUp : ∀ i ∈ badUp, M.revenue i = k ∧ M.earnings i = 0 ∧ M.price i = 4)
    (inBadDown : ∀ i ∈ badDown, M.revenue i = k ∧ M.earnings i = 0 ∧ M.price i = 0) :
    spread best worst (M.withJoint joint) =
        ownPart M.fromRevenue + ownPart M.fromEarnings + ownPart M.fromPrice + (joint 4 4 - joint 0 0) ∧
      spread goodUp goodDown (M.withJoint joint) - spread badUp badDown (M.withJoint joint) =
        (joint 4 4 + joint 0 0) - (joint 4 0 + joint 0 4) := by
  have cell {S : Finset Stock} (some : S.Nonempty) {a b c : Fin 5} (h : ∀ i ∈ S, M.revenue i = a ∧ M.earnings i = b ∧ M.price i = c) :
      average S (M.withJoint joint) = M.base + M.fromRevenue a + M.fromEarnings b + M.fromPrice c + joint b c :=
    average_of_equal some fun i hi => by obtain ⟨r, e, p⟩ := h i hi; simp only [withJoint, expected, r, e, p]
  simp only [spread, cell someBest inBest, cell someWorst inWorst, cell gu inGoodUp, cell gd inGoodDown, cell bu inBadUp, cell bd inBadDown, ownPart]
  constructor <;> ring

/-- Either trace without the other: signals that amplify each other alike on both sides change nothing in the crossed return, and an extra gain
for the best corner with an equal extra loss for the worst leaves the price strategy the same after good and after bad earnings. -/
example : (∃ joint : Fin 5 → Fin 5 → ℝ, joint 4 4 - joint 0 0 = 0 ∧ 0 < (joint 4 4 + joint 0 0) - (joint 4 0 + joint 0 4)) ∧
    ∃ joint : Fin 5 → Fin 5 → ℝ, 0 < joint 4 4 - joint 0 0 ∧ (joint 4 4 + joint 0 0) - (joint 4 0 + joint 0 4) = 0 :=
  ⟨⟨fun e p => if e = p then 1 else 0, by simp⟩, ⟨fun e p => if e = 4 ∧ p = 4 then 1 else if e = 0 ∧ p = 0 then -1 else 0, by simp⟩⟩

/-- The hypotheses can hold together: two stocks, one best and one worst in everything. -/
example : ∃ M : Separate (Fin 2), StrictMono M.fromRevenue ∧ GoesWith M.earnings {1} {0} ∧ spread {1} {0} M.expected = 12 := by
  let all : Fin 2 → Fin 5 := ![0, 4]
  let part : Fin 5 → ℝ := fun k => (k : ℕ)
  have up : StrictMono part := fun a b h => by simpa [part] using h
  refine ⟨⟨all, all, all, 0, part, part, part⟩, up, fun g rises => ?_, ?_⟩
  · simpa [average, all] using rises (show (0 : Fin 5) ≤ 4 by decide)
  · simp [spread, average, expected, all, part]; norm_num

end TripleMomentum
