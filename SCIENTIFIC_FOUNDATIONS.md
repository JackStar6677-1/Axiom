# PROJECT AXIOM — Scientific Foundations & Bibliography (`SCIENTIFIC_FOUNDATIONS.md`)

## 1. Agnostic Signal Detection & Radio Astronomy

1. **Doppler De-Drifting & Spectral Kurtosis:**
   A narrowband transmitter in relative orbital/rotational acceleration exhibits linear frequency drift $\dot{f} = df/dt$. Integrated Z-score power along trial drift paths $f(t) = f_0 + \dot{f} t$ maximizes SNR over $M$ time integrations by $\sqrt{M}$. To separate stationary Gaussian noise from impulsive or coherent non-Gaussian anomalies, AXIOM computes per-channel **Spectral Kurtosis**:
   $$\text{SK}(f) = \frac{M+1}{M-1}\left(\frac{M \sum_{t=1}^M P(t,f)^2}{\left(\sum_{t=1}^M P(t,f)\right)^2} - 1\right)$$
   which equals $1$ for exponentially distributed thermal power spectra and deviates strongly for coherent carriers or impulsive RFI.
2. **Observer-Agnostic Information Features:**
   Linear de-drifting loses sensitivity to curved, modulated, or bursty signals. AXIOM Cortex augments de-drifting with **Shannon spectral entropy**, **Rényi-2 collision entropy**, **Bandt-Pompe permutation entropy** (ordinal pattern complexity), **Gini sparsity**, and **singular-value concentration** $\sigma_1^2 + \sigma_2^2 / \sum \sigma_i^2$ of the normalized 2D time-frequency matrix.

## 2. Agnostic Thermodynamic Biosignatures

Carbon- and oxygen-chauvinistic detectors fail when confronted with anoxic biospheres (e.g., Archean Earth) or cryogenic non-aqueous metabolisms, while an anaerobic observer may misclassify Earth's $\text{O}_2$-rich atmosphere as a sterile oxidizing hazard.
Following Krissansen-Totton et al., AXIOM Bios evaluates **thermodynamic chemical disequilibrium** relative to the exact abiotic Gibbs free energy minimum conserving the planet's elemental inventory $(\text{C}, \text{H}, \text{O}, \text{N})$:
$$\min_{\mathbf{n} > 0} G(\mathbf{n}; T, P) = \sum_{i=1}^8 n_i \left[\Delta G_f^\circ(T) + R T \ln\left(\frac{n_i}{\sum_j n_j} P\right)\right] \quad \text{subject to} \quad A \mathbf{n} = A \mathbf{n}_{\text{obs}}$$
By convexity of the Second Law, the specific disequilibrium $\Delta g_{\text{diseq}} = [G(\mathbf{n}_{\text{obs}}) - G(\mathbf{n}_{\text{eq}})] / (RT \sum n_i) \ge 0$ vanishes only at abiotic equilibrium, regardless of whether life uses $\text{O}_2/\text{CH}_4$ or $\text{NH}_3/\text{H}_2/\text{CH}_4$.

## 3. Coupled Hidden-Sector Physics & Transfer Entropy

Two relativistic scalar sectors $(\phi_A, \phi_B)$ coupled by a bilinear portal $\varepsilon \phi_A \phi_B$ obey the joint Hamiltonian:
$$\mathcal{H} = \frac{1}{2}\pi_A^2 + \frac{1}{2}c_A^2(\nabla\phi_A)^2 + \frac{1}{2}m_A^2\phi_A^2 + \frac{1}{2}\pi_B^2 + \frac{1}{2}c_B^2(\nabla\phi_B)^2 + \frac{1}{2}m_B^2\phi_B^2 + \varepsilon \phi_A \phi_B$$
Stability against tachyonic runaway requires $\varepsilon^2 < m_A^2 m_B^2$. Directional information flow from hidden Sector B to observable noisy probe $S_A(t)$ is quantified via **Schreiber Transfer Entropy**:
$$T_{B \to A} = \sum p(a_{t+1}, a_t, b_t) \log_2 \frac{p(a_{t+1} \mid a_t, b_t)}{p(a_{t+1} \mid a_t)}$$

## 4. Open Quantum Systems, Dark Photons, and Traversable Wormhole Channels

1. **Lindblad Complementarity:** Under pure dephasing $L = \sqrt{\gamma/2}\,\sigma_z$, fringe visibility $V = 2|\rho_{01}|$ and which-path distinguishability $D$ satisfy Englert's duality relation $V^2 + D^2 \le 1$.
2. **Dark-Photon Kinetic Mixing:** A portal mixing angle $\theta \approx \varepsilon$ allows $|\gamma\rangle \leftrightarrow |\gamma'\rangle$ oscillations across an opaque barrier of thickness $L_1$, yielding regeneration probability $P_{\gamma \to \gamma' \to \gamma} \approx 16 \varepsilon^4 \sin^2(\Delta k L_1 / 2) \sin^2(\Delta k L_2 / 2)$.
3. **Gao-Jafferis-Wall (GJW) Scrambling Channel:** An 8-qubit chaotic Ising Thermofield Double system transmits quantum mutual information $I(R_{\text{ref}} : R_{\text{out}}) > 0$ only when the double-trace boundary coupling $g \neq 0$, remaining strictly zero ($I = 0$) at $g = 0$.

## 5. Relativistic Geodesics & Null Energy Condition (NEC)

In Schwarzschild geometry ($r_s = 2GM/c^2$), weak-field null deflection is $\Delta\phi_{\text{GR}} = \frac{2r_s}{b} + \frac{15\pi r_s^2}{16 b^2}$. In a Morris-Thorne traversable wormhole with shape function $b(r) = r_0^2 / r$, local tetrad speed never exceeds $c=1$, but radial null vectors require negative stress-energy density $\propto \frac{b'(r)r - b(r)}{8\pi r^3} = -\frac{r_0^2}{4\pi r^4} < 0$, violating the Null Energy Condition.

## 6. Key Peer-Reviewed & Open-Science References

1. Enriquez, J. E. et al. (2017). *The Breakthrough Listen Search for Intelligent Life: 1.1–1.9 GHz Observations of 692 Nearby Stars.* ApJ, 849, 104. (Voyager 1 GBT calibration).
2. Brzycki, B. et al. (2022). *Setigen: Simulating Radio Technosignatures for the Search for Extraterrestrial Intelligence.* AJ, 163, 222. (`https://github.com/bbrzycki/setigen`).
3. Krissansen-Totton, J., Olson, S., & Catling, D. C. (2018). *Disequilibrium biosignatures over Earth history and implications for detecting exoplanet life.* Science Advances, 4(1).
4. Holdom, B. (1986). *Two U(1)'s and Epsilon Charge Shifts.* Phys. Lett. B, 166, 196; & Phys. Rev. D 99, 115024 (2019).
5. Schreiber, T. (2000). *Measuring Information Transfer.* Phys. Rev. Lett., 85, 461.
6. Abbott, B. P. et al. (LIGO/Virgo) (2016). *Observation of Gravitational Waves from a Binary Black Hole Merger.* Phys. Rev. Lett., 116, 061102.
7. Morris, M. S., & Thorne, K. S. (1988). *Wormholes in spacetime and their use for interstellar travel.* Am. J. Phys., 56, 395.
8. Gao, P., Jafferis, D. L., & Wall, A. C. (2017). *Traversable Wormholes via a Double Trace Deformation.* JHEP 12 (2017) 151 (`arXiv:1608.05687`).
9. Jafferis, D. et al. (2022). *Traversable wormhole dynamics on a quantum processor.* Nature, 612, 51–55.
