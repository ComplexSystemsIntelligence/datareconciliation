# A Mathematical background

> The few results of linear algebra and statistics that the book uses repeatedly, in one place and in the notation of the book. For a positive definite Σ, the problem

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/a-mathematical-background.html

## Appendix A
Mathematical background

The few results of linear algebra and statistics that the book uses repeatedly, in one place and in the notation of the book.

### A.1 Weighted least squares with linear constraints

For a positive definite Σ, the problem

| min⁡x(y−x)TΣ−1(y−x)subject toAx=c | (A.1) |
|---|---|

with A of full row rank has the unique solution

| x^=y−ΣAT(AΣAT)−1(Ay−c). | (A.2) |
|---|---|

The optimality (Karush–Kuhn–Tucker) conditions are −2Σ−1(y−x)+2ATλ=0 and Ax=c; eliminating x=y−ΣATλ gives λ=(AΣAT)−1(Ay−c). If A is rank deficient, the inverse is replaced by the pseudo-inverse. The map y↦x^ is affine with the matrix I−ΣAT(AΣAT)−1A, which is idempotent and self-adjoint in the inner product ⟨a,b⟩=aTΣ−1b: reconciliation is the orthogonal projection onto the affine set {x:Ax=c} in this inner product.

### A.2 Covariance of linear transformations

If y has covariance Σ, then My+b has covariance MΣMT. Applied to the reconciliation map, with K=ΣATV−1 and V=AΣAT,

cov ⁡(x^)=(I−KA)Σ(I−KA)T=Σ−ΣATV−1AΣ,(A.3)cov ⁡(y−x^)=KAΣATKT=ΣATV−1AΣ,(A.4)cov ⁡(Ay−c)=V.(A.5)

The reconciled values and the adjustments are uncorrelated, and their covariances add up to Σ.

### A.3 Projection onto the left null space

For a matrix Au∈ℝm×q of rank ρ, the QR decomposition with column pivoting AuΠ=QR, Q=[Q1Q2] orthogonal, gives in Q2∈ℝm×(m−ρ) an orthonormal basis of the left null space: Q2TAu=0. Any matrix P with this property and the same row space yields the same reconciled values, because the projected constraints PAxx=Pc define the same affine set of x. The null space of Au itself, spanned by the columns of N with AuN=0, decides observability: the unmeasured variable uj is determined by the constraints if and only if the j-th row of N is zero.

### A.4 The chi-square distribution and the global test

If r∼N(0,V) with V of rank ν, then rTV+r∼χν2. Its mean is ν and its variance 2ν. Under a gross error that shifts r by δ, the statistic has a noncentral χν2 distribution with noncentrality δTV+δ, which determines the power of the global test. For p simultaneous tests at overall level α, the Šidák correction uses 1−(1−α)1∕p for each test.

### A.5 Linearisation

For a nonlinear constraint f(z)=0, the first-order expansion at z0,

| f(z)≈f(z0)+J(z−z0),J=∂f∕∂z\|z0, | (A.6) |
|---|---|

is a linear constraint Jz=Jz0−f(z0). Successive linearisation solves the reconciliation problem with this constraint and repeats at the new point; at convergence the covariance, residuals and classification of the linearised problem are used as approximations for the nonlinear one. Their accuracy depends on the curvature of f over the range of the measurement errors.

### A.6 The Kalman filter as recursive reconciliation

For xk=Fxk−1+wk, yk=Hxk+vk with wk∼N(0,Q), vk∼N(0,R), the prediction x^k|k−1=Fx^k−1, Pk|k−1=FPk−1FT+Q is a measurement of xk with covariance Pk|k−1. Reconciling it with yk under the model yk=Hxk gives the update

x^k=x^k|k−1+Kk(yk−Hx^k|k−1),Kk=Pk|k−1HT(HPk|k−1HT+R)−1,Pk=(I−KkH)Pk|k−1,(A.7)

the Kalman filter.
