module

public import Common
public import Mathlib.Algebra.BigOperators.Field
public import Mathlib.Data.Fintype.BigOperators

/-!
# Chen, Chen, Hsin and Lee (2014): do three signals at once show that investors misjudge them together?

Stocks are sorted into fifths by revenue surprise, earnings surprise and past return. The paper finds that returns rise with every signal and that the
stocks which are best in all three beat those which are worst in all three by the widest margin, and reads this as a sign that investors underestimate
the *joint* meaning of the news. Three theorems ask which numbers can show that the signals act jointly. The size of the crossed return never can.
Returns can rise with every signal without any joint effect. What does show it is that the gain of one signal depends on the level of another, and the
paper has such a number too: price momentum is stronger after good company news than after bad (Table 7).

The first and the third theorem are about averages of the 125 portfolios and hold for any returns of any stocks. A joint effect in them need not be
a mistake: it may be a reward for risk, or the stocks with the best earnings and the best price may also be smaller or have more extreme news.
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

/-- How much more the best fifth of a signal earns than the worst when the other signals are the same. -/
def ownPart (g : Fin 5 → ℝ) : ℝ := g 4 - g 0

end Separate

open Separate

/-- Average over a portfolio in which every stock counts the same. -/
noncomputable def average (S : Finset Stock) (x : Stock → ℝ) : ℝ := (∑ i ∈ S, x i) / S.card

/-- How much more the portfolio `long` earns than the portfolio `short`. -/
noncomputable def spread (long short : Finset Stock) (x : Stock → ℝ) : ℝ := average long x - average short x

theorem average_of_equal {S : Finset Stock} (some : S.Nonempty) {x : Stock → ℝ} {c : ℝ} (h : ∀ i ∈ S, x i = c) : average S x = c := by
  have : (S.card : ℝ) ≠ 0 := by exact_mod_cast some.card_pos.ne'
  rw [average, sum_congr rfl h, sum_const, nsmul_eq_mul, mul_div_cancel_left₀ _ this]

theorem average_add (S : Finset Stock) (x y : Stock → ℝ) : average S (fun i => x i + y i) = average S x + average S y := by
  simp only [average, sum_add_distrib, add_div]

/-- One portfolio for each combination of fifths of revenue, earnings and price, in this order. -/
abbrev Cells (Stock : Type*) := Fin 5 → Fin 5 → Fin 5 → Finset Stock

/-- What the revenue strategy earns among stocks with earnings in fifth `e` and price in fifth `p`. -/
noncomputable def byRevenue (cell : Cells Stock) (x : Stock → ℝ) (e p : Fin 5) : ℝ := spread (cell 4 e p) (cell 0 e p) x

/-- What the earnings strategy earns at the levels `r` of revenue and `p` of price. -/
noncomputable def byEarnings (cell : Cells Stock) (x : Stock → ℝ) (r p : Fin 5) : ℝ := spread (cell r 4 p) (cell r 0 p) x

/-- What the price strategy earns at the levels `r` of revenue and `e` of earnings. -/
noncomputable def byPrice (cell : Cells Stock) (x : Stock → ℝ) (r e : Fin 5) : ℝ := spread (cell r e 4) (cell r e 0) x

/-- The gain of one strategy, averaged over the best and the worst fifths of the other two signals. It counts double where these two agree. -/
noncomputable def atCorners (gain : Fin 5 → Fin 5 → ℝ) : ℝ := (2 * gain 0 0 + gain 0 4 + gain 4 0 + 2 * gain 4 4) / 6

/-- **The crossed return is always a sum of three parts**, one for each signal, each measured among the best and the worst of the other two.
Nothing is assumed: `x` is any return of any stocks, and the signals may act jointly or not. So the size of the crossed return, however large,
is no evidence of a joint mistake. -/
theorem the_triple_is_the_sum (cell : Cells Stock) (x : Stock → ℝ) :
    spread (cell 4 4 4) (cell 0 0 0) x = atCorners (byRevenue cell x) + atCorners (byEarnings cell x) + atCorners (byPrice cell x) := by
  simp only [atCorners, byRevenue, byEarnings, byPrice, spread]; ring

/-- If each signal adds its own part whatever the others say, the parts are the same everywhere and the crossed strategy earns their sum. -/
theorem crossed_of_separate (M : Separate Stock) {best worst : Finset Stock} (someBest : best.Nonempty) (someWorst : worst.Nonempty)
    (inBest : ∀ i ∈ best, M.revenue i = 4 ∧ M.earnings i = 4 ∧ M.price i = 4)
    (inWorst : ∀ i ∈ worst, M.revenue i = 0 ∧ M.earnings i = 0 ∧ M.price i = 0) :
    spread best worst M.expected = ownPart M.fromRevenue + ownPart M.fromEarnings + ownPart M.fromPrice := by
  have high : average best M.expected = M.base + M.fromRevenue 4 + M.fromEarnings 4 + M.fromPrice 4 :=
    average_of_equal someBest fun i hi => by obtain ⟨r, e, p⟩ := inBest i hi; simp only [expected, r, e, p]
  have low : average worst M.expected = M.base + M.fromRevenue 0 + M.fromEarnings 0 + M.fromPrice 0 :=
    average_of_equal someWorst fun i hi => by obtain ⟨r, e, p⟩ := inWorst i hi; simp only [expected, r, e, p]
  rw [spread, high, low]; simp only [ownPart]; ring

/-- **Returns rise with every signal without any joint effect.** Here each signal adds its own part to the expected return, and each part rises with
its signal (`r`, `e`, `p`). Then a stock that is better in one signal and not worse in the others has the higher expected return. So the pattern
does not show that the signals act jointly. It does not show the opposite either. -/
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

/-- A single sort earns the part of its own signal and what its stocks earn through the other two signals. -/
theorem a_single_sort (base : ℝ) (own : Fin 5 → ℝ) (s : Stock → Fin 5) (x y : Stock → ℝ) {long short : Finset Stock}
    (someLong : long.Nonempty) (someShort : short.Nonempty) (inLong : ∀ i ∈ long, s i = 4) (inShort : ∀ i ∈ short, s i = 0) :
    spread long short (fun i => base + own (s i) + x i + y i) = ownPart own + spread long short x + spread long short y := by
  have split (S : Finset Stock) (c : ℝ) (some : S.Nonempty) (h : ∀ i ∈ S, base + own (s i) = c) :
      average S (fun i => base + own (s i) + x i + y i) = c + average S x + average S y := by
    rw [average_add S (fun i => base + own (s i) + x i) y, average_add S (fun i => base + own (s i)) x, average_of_equal some h]
  rw [spread, split long (base + own 4) someLong fun i hi => by rw [inLong i hi],
    split short (base + own 0) someShort fun i hi => by rw [inShort i hi]]
  simp only [spread, ownPart]; ring

/-- **Single sorts count the others too.** Here each signal adds its own part, which does not fall with its signal. When good news in one signal
tends to come with good news in the others, the three single strategies together earn at least as much as the crossed one: 1.77% against 1.44% in the paper. -/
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
  rw [crossed_of_separate M someBest someWorst inBest inWorst]
  have from_r : ownPart M.fromRevenue ≤ spread highR lowR M.expected := by
    rw [as_r, single_r]; have := earningsWithR _ e; have := priceWithR _ p; simp only [spread]; linarith
  have from_e : ownPart M.fromEarnings ≤ spread highE lowE M.expected := by
    rw [as_e, single_e]; have := revenueWithE _ r; have := priceWithE _ p; simp only [spread]; linarith
  have from_p : ownPart M.fromPrice ≤ spread highP lowP M.expected := by
    rw [as_p, single_p]; have := revenueWithP _ r; have := earningsWithP _ e; simp only [spread]; linarith
  linarith

/-- The signals act one by one: the average return of each portfolio is a sum of what its three fifths add. -/
def OneByOne (cell : Cells Stock) (x : Stock → ℝ) : Prop :=
  ∃ a b c : Fin 5 → ℝ, ∀ r e p, average (cell r e p) x = a r + b e + c p

/-- An average over the 25 levels of the other two signals, with any weights that add up to one. -/
def averaged (weight gain : Fin 5 → Fin 5 → ℝ) : ℝ := ∑ i, ∑ j, weight i j * gain i j

theorem averaged_of_equal {weight gain : Fin 5 → Fin 5 → ℝ} {c : ℝ} (one : ∑ i, ∑ j, weight i j = 1) (h : ∀ i j, gain i j = c) :
    averaged weight gain = c := by
  simp only [averaged, h, ← sum_mul, one, one_mul]

/-- **What shows that signals act jointly.** Again `x` is any return of any stocks.
* The signals act one by one exactly when no gain depends on the level of another signal: moving from one price fifth to another earns the same
  at every level of earnings (with revenue in the same fifth), and moving from one revenue fifth to another earns the same at every level of the
  other two. One difference between such gains is enough to show a joint effect, and if there is none, there is no joint effect.
* If they act one by one, the crossed strategy earns the sum of the three gains however these are averaged over the levels of the others. So a gap
  between the two shows a joint effect as well; but the example below has a joint effect and no gap.

The paper has 1.08% against 0.34% for price by revenue and 0.92% against 0.45% for price by earnings (Table 7, where the third signal is not held the
same; its single cells give 0.22% instead of 0.45%), and 1.44% against a sum of 1.37% (a regression, Table 6). These are averages of the past: whether a difference is more than chance is a question for a test, not for this theorem. -/
theorem what_shows_a_joint_mistake (cell : Cells Stock) (x : Stock → ℝ) :
    (OneByOne cell x ↔
      (∀ r e e' p p', spread (cell r e p) (cell r e p') x = spread (cell r e' p) (cell r e' p') x) ∧
        ∀ r r' e e' p p', spread (cell r e p) (cell r' e p) x = spread (cell r e' p') (cell r' e' p') x) ∧
      (OneByOne cell x → ∀ u v w : Fin 5 → Fin 5 → ℝ, ∑ i, ∑ j, u i j = 1 → ∑ i, ∑ j, v i j = 1 → ∑ i, ∑ j, w i j = 1 →
        spread (cell 4 4 4) (cell 0 0 0) x =
          averaged u (byRevenue cell x) + averaged v (byEarnings cell x) + averaged w (byPrice cell x)) := by
  refine ⟨⟨?_, ?_⟩, ?_⟩
  · rintro ⟨a, b, c, h⟩
    constructor <;> intros <;> simp only [spread, h] <;> ring
  · rintro ⟨price, revenue⟩
    refine ⟨fun r => average (cell r 0 0) x, fun e => average (cell 0 e 0) x - average (cell 0 0 0) x,
      fun p => average (cell 0 0 p) x - average (cell 0 0 0) x, fun r e p => ?_⟩
    have h₁ := revenue r 0 e 0 p 0
    have h₂ := price 0 e 0 p 0
    simp only [spread] at h₁ h₂
    linarith
  · rintro ⟨a, b, c, h⟩ u v w hu hv hw
    rw [averaged_of_equal (c := a 4 - a 0) hu fun e p => by simp only [byRevenue, spread, h]; ring,
      averaged_of_equal (c := b 4 - b 0) hv fun r p => by simp only [byEarnings, spread, h]; ring,
      averaged_of_equal (c := c 4 - c 0) hw fun r e => by simp only [byPrice, spread, h]; ring]
    simp only [spread, h]; ring

/-- A joint effect without a gap: one stock in each portfolio, which earns 1 if its earnings and its price are in the same fifth. The price strategy
gains after the best earnings and loses after the worst, and yet the crossed return is the sum of the three plain averages. -/
example : ∃ (cell : Cells (Fin 5 × Fin 5 × Fin 5)) (x : Fin 5 × Fin 5 × Fin 5 → ℝ),
    byPrice cell x 0 0 < byPrice cell x 0 4 ∧
      spread (cell 4 4 4) (cell 0 0 0) x = averaged (fun _ _ => 1 / 25) (byRevenue cell x) +
        averaged (fun _ _ => 1 / 25) (byEarnings cell x) + averaged (fun _ _ => 1 / 25) (byPrice cell x) := by
  have one (r e p : Fin 5) : average {(r, e, p)} (fun i : Fin 5 × Fin 5 × Fin 5 => if i.2.1 = i.2.2 then 1 else 0) = if e = p then 1 else 0 :=
    average_of_equal (singleton_nonempty _) fun i hi => by rw [mem_singleton.1 hi]
  refine ⟨fun r e p => {(r, e, p)}, fun i => if i.2.1 = i.2.2 then 1 else 0, ?_, ?_⟩
  · simp only [byPrice, spread, one]; norm_num
  · simp only [averaged, byRevenue, byEarnings, byPrice, spread, one, ← mul_sum, sum_sub_distrib]
    simp

/-- The hypotheses can hold together: two stocks, one best and one worst in everything. -/
example : ∃ M : Separate (Fin 2), StrictMono M.fromRevenue ∧ GoesWith M.earnings {1} {0} ∧ spread {1} {0} M.expected = 12 := by
  let all : Fin 2 → Fin 5 := ![0, 4]
  let part : Fin 5 → ℝ := fun k => (k : ℕ)
  have up : StrictMono part := fun a b h => by simpa [part] using h
  refine ⟨⟨all, all, all, 0, part, part, part⟩, up, fun g rises => ?_, ?_⟩
  · simpa [average, all] using rises (show (0 : Fin 5) ≤ 4 by decide)
  · simp [spread, average, expected, all, part]; norm_num

end TripleMomentum
