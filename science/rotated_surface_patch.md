# Fault-transparent logical Z on a calibratable rotated surface-code patch

Fix the odd-distance rotated planar CSS code with one encoded qubit and data sites
$(x,y)$, $0\leq x,y\lt d$. Qubits have index $x+dy$. Use the check orientation of
[Coherent Syndrome Calibration](https://github.com/GoGoKo699/Coherent-Syndrome-Calibration/blob/d4defcf268ba55f745edc3482ccc5e32630e0039/science/address_theorem.md#checking-the-code-hypotheses).
The physical Pauli basis is fixed. An unweighted count of sites in a native
Pauli term defines its order. The native coupling budget $J$ is the sum of
absolute nonidentity Pauli coefficients. Write $\omega=|\Omega|\gt0$ for a
logical target $\Omega Z_L+cI$. The same code and original syndrome projectors
are used in the three experiments.

## Reduction to site and pair moments

A native transparent Hamiltonian satisfies the logical target after conjugation
by every physical Pauli $E$ of weight at most two and restriction to the
code. Consider just the coefficient of $Z_L$ and probes $E=X(e)$,
$|e|\leq 2$. Detectable Paulis restrict to zero. Of the other Paulis only
the physical $Z_L$ coset can contribute to this logical coefficient. A
representative has binary $X$ part in $C_X$, and $Z$ part
$z\in \ell_Z+C_Z$. Absorb its real restriction sign into its coefficient,
then add the normalized coefficients for each fixed $z$. Conjugation by
$X(e)$ has sign $(-1)^{e\cdot z}$, independent of the $X$ part.

The resulting pure $Z$ Hamiltonian has at most the original order and
coupling budget. It preserves every syndrome sector. On every correctable
error image the $X$ and $Y$ components of faults give the same sign rule,
and the $Z$ components commute. The reduced constraints therefore suffice
for exact transparency, including a code state entangled with a reference.
Adding a global scalar to the lifted construction can realize the target
scalar $c$ without changing either resource. Conversely, any allowed
sector-dependent scalar shifts of the original Hamiltonian disappear under
logical Pauli projection.

With $z_i$ the incidence bit at site $i$, these constraints on the signed
normalized coefficients $c_z$ are
```math
  \sum_z c_z=1,\qquad
  \sum_z c_z z_i=0,\qquad
  \sum_z c_z z_i z_j=0 \quad(i\lt j).
```
The identity $(-1)^{z_i+z_j}=1-2z_i-2z_j+4z_i z_j$ gives the pair equation.
The exact $J/\omega$ optimization is $\min\sum_z|c_z|$ over these equations
and the allowed order. Any multilinear polynomial $f$ of degree at most two
satisfies $\sum_z c_z f(z)=f(0)$. A polynomial vanishing on all allowed
words with $f(0)\ne0$ thus proves infeasibility. If $|f(z)|\le1$, it
gives the coupling lower bound $J/\omega\geq |f(0)|$.

## A uniform lower bound from a logical X cut

**Theorem.** For every odd $d\geq5$, the minimum order of a logical $Z$
Hamiltonian exactly transparent to physical Pauli faults of weight at most
two is at least $d+6$.

Let $A$ select one site per row. It selects column 1 on rows congruent to 0 or 3 modulo 4
and column 2 on rows congruent to 1 or 2 modulo 4. This is a logical $X$
support. At a row junction where the column changes, the two sites lie
in a common $Z$ plaquette, because the lower-left coordinate has
$x+y$ odd. At a junction where the column is constant, its two sites
belong to the same check across that junction. The support therefore
commutes with the $Z$ checks. Its one intersection with each row
logical $Z$ fixes its logical class.

For a logical $Z$ support $z$, each column has an odd number of
selected sites, since the full column is another logical $X$. A
support of weight at most $d+4$ can therefore have at most six sites
in columns 1 and 2 together. Suppose there are at least five hits in
$A$. Those two columns must then have occupancies $(5,1)$,
$(1,5)$ or $(3,3)$. All other columns have one site.

The $X$ checks across columns 1 and 2 partition the row indices into
middle blocks. Row 0 is a singleton, followed by consecutive row pairs
(1, 2), (3, 4), and so on through the final two rows.
The parity vector of these blocks agrees in the two columns. The
outer interfaces 0/1 and 2/3 instead group rows into pairs (0, 1),
(2, 3), and so on, with the last row alone. Therefore columns 1 and 2
must each have exactly one odd outer block. The set $A$ assigns each whole middle
block to one of columns 1 and 2, alternating the owner.

For $(5,1)$ or $(1,5)$, middle parity leaves two complete middle
dimers and one additional site in the heavy column. Both dimers must
belong to that column to yield five hits. Same-owner middle dimers
are nonadjacent and have four distinct outer-block endpoints. The
additional site changes at most one such parity, contradicting the
single odd outer block.

For $(3,3)$ at least one column has three hits. Each odd middle block
in this column forces a miss in the other column. There is at most one
miss overall, so the all-hit column consists of one complete owned
middle dimer and one additional site in a different owned middle block.
They are nonadjacent. The additional site therefore does not cancel either
odd outer block of the dimer, again a contradiction.

Consequently the intersection count $a=\sum_{i\in A}z_i$ is 1 or 3:
it is odd by the logical pairing. The quadratic
```math
 q(z)=\frac{(a-1)(a-3)}{3}
```
vanishes on every word through order $d+4$ and $q(0)=1$. All pure
logical $Z$ words have odd weight, so order $d+5$ adds no candidates.
The native reduction proves the bound for general physical Hamiltonians.

## Finite sharp cases and charged resources

At distance five, an inherited [exact certificate](../verification/certified_5_11.json) gives the minimum order 11
and $J/\omega=425/26$. At distance seven, the minimum order is 13 and the
optimum there is $J/\omega=25$. The analytic lower bound above excludes
all smaller orders in both cases.

At distance seven, the complete list of admissible logical $Z$ supports
has 68,260 members: 296 of weight 7, 2,201 of weight 9, 12,624 of weight 11,
and 53,139 of weight 13. The exact checker enumerates each column's odd subsets
and matches check parity to the next column. This is exhaustive because
all $X$ checks span exactly two adjacent columns. A half-turn and swaps
between sites in the same column with identical $X$-check incidence preserve
admissibility. The [certificate](../verification/certified_7_13.json) records
rational coefficients per orbit. Dividing by orbit size gives a 3,029-term
physical Hamiltonian. The verifier expands all terms and checks every site
and pair moment. The dual is a quadratic in the same incidence bits with
constant 25 and absolute value bounded by one on all 68,260 supports.
These two checks prove the coupling optimum without a numerical solver.

Run the [distance-five](../verification/verify_surface_gate_d5.py) and [distance-seven](../verification/verify_surface_gate.py) verifiers with Python 3.10 or later.

The concatenated five-qubit family in Error-Transparent Locality reaches
$d+4$ for two faults. This contrast is code-family-specific even among
encodings with universal product-unitary syndrome reversibility.

The surface patch has $d^2$ data qubits. Operator weight, term count,
geometric interaction range and native coefficient norm are distinct
costs. In particular a nontrivial pure $Z$ logical representative
has odd overlap with every column, so its horizontal coordinate span is
the full patch. The calibration separately charges $d$ trusted signed
phase addresses, Pauli toggles, extraction and repeated drift uses.

## Consequence for recovery and calibration

On the fixed patch all stabilizers have even Pauli weight. The $X$ and
$Z$ logical cosets have odd weight, and so does the $Y$ coset. One way
to see this is that the parity of the weight of a product is the sum of the factor weight
parities and their symplectic pairing.
It also proves parity within each coset. Thus no nontrivial logical Pauli
shares an exact support with a stabilizer. Syndrome Reversibility Distance's
support criterion yields $r_S=\infty$ for all known product unitaries with
ideal original full syndrome and informed recovery. The even/odd criterion on
this patch is also covered by [Cheng et al., Theorem 2](https://arxiv.org/html/2412.04414v2).
See the [support theorem in Syndrome Reversibility Distance](https://github.com/GoGoKo699/Syndrome-Reversibility-Distance/blob/main/science/support_criterion.md) for the general exact-support classification.

For the static commuting drift of Coherent Syndrome Calibration, its trusted
controls identify $t+C_X$ using $d$ biasable sites on one logical $Z$
row. The measured branch channel depends only on that class and the known
magnitudes: if the sign guess changes by $q\in C_X$, the physical drift is
conjugated by stabilizer $X(q)$. This stabilizer is the identity on the
input code and a scalar sign on each measured syndrome sector, so two
representatives give the same selective channel. The branch inverse may
therefore be computed for any representative. The calibration repository
already proves the scalar-phase identity and branch inversion. The
joint consequence is that the result supplies precisely the sign data required
for informed recovery on the same patch that has the two-fault gate bound.

One useful error accounting follows immediately. With known exact magnitudes,
under the calibrated representative followed by its branch inverse, the
averaged recovered channel has half-diamond error at most the probability
$\eta$ of calibration failure. The data block is separate from calibration
shots and the drift is consistent across them. More generally, if the sign
class is correct and the recovered branch is computed using magnitude
estimates $\hat a_j$, its half-diamond error is bounded by
$\min(1,\sum_j|a_j-\hat a_j|)$. This follows by contractivity of the
measured and recovered channels and a telescoping bound on the product
unitaries. Computing and implementing the branch inverses require their
own resources. Without a trusted sign reference, opposite branch rotations
can have the same probabilities, so an uninformed decoder cannot generally
use the known-unitary guarantee.

These are separate experiments with the same code and checks: discrete Pauli
faults during a static native logical Hamiltonian, and a repeatable product
drift read out afterward in its own experiment. The two-fault gate proof assumes discrete Pauli faults and ideal recovery.
The [calibration account](https://github.com/GoGoKo699/Coherent-Syndrome-Calibration/blob/main/science/protected_rotated_patch.md)
separately analyzes the ideal syndrome record under a simultaneous commuting drive. The analytic bound covers all odd distances
$d\geq5$. Attainability and optimal coupling are finite-distance results.
