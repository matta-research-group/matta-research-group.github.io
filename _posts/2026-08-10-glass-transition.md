---
title: "Finding the glass transition automatically"
doi: 10.26434/chemrxiv.10001947/v3
---
Every polymer has a glass transition temperature, Tg, where it changes from a hard, glassy solid to a softer, rubbery material. Tg decides how a plastic, a drug formulation or a polymer electrolyte behaves in use, so predicting it reliably from simulation would save a lot of trial and error in the lab.

Atomistic molecular dynamics can watch the transition happen through changes in density, chain mobility and viscoelasticity. In practice, simulations tend to overestimate Tg and respond weakly to molecular weight and dispersity. Much of the problem is noise: the transition is buried in fluctuating data, alongside simplified polymer models and force fields that don't always transfer.

In her new preprint, Hannah built a robust, automated workflow that uses unsupervised machine learning to locate Tg in simulation data, and applied it across a range of polymer models and dispersities. It gives better Tg estimates than established bulk measures such as tracking changes in RMSD or density.

She also benchmarked neural-network charge models, which make polymer force field parameterisation much quicker, and tested how the choice of charges affects the predicted Tg.
