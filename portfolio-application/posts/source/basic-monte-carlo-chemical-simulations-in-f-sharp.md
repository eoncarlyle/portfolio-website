---
title: Basic Monte Carlo Chemical Simulations in F#
date: 2026.12.15
---

# Basic Monte Carlo Chemical Simulations in F#

For much of my chemical engineering undergrad studies at the University of
Minnesota, I had it in my head that pursuing a Ph.D. after graduation was the
right path for me. In retrospect I never had that great of a justification for
how a doctoral program would be a good use of my mid-to-late twenties, but
nevertheless in my sophomore year I was looking for undergraduate research
experience to build a resume for grad school. I was enjoying my first
thermodynamics class [^chem-4501], so I started talking with professors in a
similar research area to what I was learning about. Eventually [Professor
Siepmann decided to take a flyer on me so I joined his
[computational
thermodynamics research laboratory](https://siepmann.chem.umn.edu/) in April of
2018.

I knew very little about computing before joining that lab, and it was something
of a 'baby bird pushed out of the nest' experience. My first text editor was
Vim, and submitting simulation jobs to remote servers meant I wasted a lot of
time on armature shell scripting mistakes that crashed my simulations. But the
computing part of the experience had a pretty tight feedback loop; it felt like
magic to make boring, reproducible scripts for launching simulations and
analysing their results once they were ready. This was very different from
learning programming from a class, because much of what I learned was motivated
by "how can I make this faster and more reliable" or "why have the last 5 things
I've done to prevent this error not worked"

In computational chemistry, the computing is a means to get novel research
results. But the longer I was in the lab, the more the means resonated with me
at the expense of the ends, and I guess that is why I ended up in the software
world. But I owe my start in computing to the Siepmann lab so I have some
nostalgia for computational chemistry. Sergey Tihon's
[2026 F# Advent Calendar](https://sergeytihon.com/2026/10/25/f-advent-calendar-in-english-2026/)
was a great excuse to walk down memory lane and implement a basic chemical
simulation in the language, which I've done in
[this](https://github.com/eoncarlyle/fsharp-advent-2026) repository.

## Brief Detour into Chemical Simulation Theory

Before getting into the software engineering that is more relevant to the F#
Advent Calendar audience, a little bit of background on Monte Carlo chemical
simulations may help even if you can't do this topic justice in a few
paragraphs.[^caveats]

Chemical simulations allow us to learn things about molecules that would be
nearly impossible to observe experimentally: these simulations can show precise
molecular movements and positions which can answer important questions like 'why
how does this therapeutically relevant compound bind to this protein' or 'why is
one solvent dramatically better at extracting out biofuel as compared to a
similar one'.

In order to carry out a simulation with multiple molecules we need to have a
model for how molecules interact with one another. A simple model for this is
the Lennard-Jones potential, which is a pretty reliable model for monatomic
gases near room temperature and pressure:

<figure> <img src="/images/lennard-jones-equation.svg" alt="Equation of the
Lennard-Jones Potential, V_LJ(r) = 4ε[(σ/r)^12−(σ/r)^6]" style="max-width: 40%;"
/> <figcaption class="caption"> Lennard-Jones Intermolecular potential
</figcaption> </figure>

_r_ is the distance between molecules, where _ε_ and  _σ_ are constants for a
particular molecule discovered experimentally. For Argon gas _ε_ is roughly
0.103 eV and _σ_ is 0.34 nm. Referencing the plot below, at distances greater
than _σ_ the value of _V_<sub>LJ</sub> is negative so there is attraction
between the molecules, but it tapers off to zero at large distances. But if
molecules are closer to each other than _σ_ they repel each other. While this
Lennard-Jones potential is an empirical observation, it accurately reflects how
molecules attract each other weakly at a distance and repel strongly when close
together with a sweet spot in the middle. For more complicated molecules than
monatomic gasses is isn't a very good model, but I picked Argon for its
simplicity in my simulation.

<figure> <img src="/images/lennard-jones-potential.svg" alt="Diagram of the
Lennard-Jones potential" style="max-width: 75%;" /> <figcaption class="caption">
Diagram of the Lennard-Jones potential </figcaption> </figure>

So once you have an intermolecular potential, how do you use it? In 1953 four
scientists at the Los Alamos National Laboratory were the first to use the Monte
Carlo integration method for molecular simulations in their seminal _Equation of State Calculations by Fast Computing Machines_.[^teller] The method goes like this:[^md]
1) Arrange your molecules as coordinates in space.
2) Use an intermolecular potential model to calculate the energy state that
you're looking at by counting up all of the pairwise interactions between the
molecules that you're simulating.
3) Randomly pick one molecule and move it in a random direction.
4) If the new energy configuration is lower than the old configuration, keep the
new position. If the old energy is _higher_, then generate a random number
between 0 and 1. Then calculate -Δ<i>E</i>/<i>k</i><sub>B</sub><i>T</i> then raise _e_ by that power. If that value is _larger_ than the random number just created, then accept
the new position.
5) Repeat steps 3 and 4

In _e_<sup>Δ<i>E</i>/<i>k</i><sub>B</sub><i>T</i></sup>, Δ<i>E</i> is the energy
change, <i>k</i><sub>B</sub> is the Boltzmann constant, and _T_ is the absolute
temperature in Kelvin. This is a reflection of the Boltzmann distribution, which
states that the probability that a system is in state _i_ is proportional to _e_<sup>-<i>E<sub>i</sub></i>/<i>k</i><sub>B</sub><i>T</i></sup> where <i>E<sub>i</sub></i> is the energy configuration of state _i_.

The last piece of simulation theory we need to talk about is how to simulate a
bulk fluid. A basketball contains roughly 10<sup>23</sup> gas molecules which
would take a ridiculous amount of computing power to simulate. The trick that
computational chemists use is to only simulate a few hundred molecules in a box,
but allow molecules at the edge of the box to 'feel' molecules on the other side
of the box. So if the box was 7nm long with a molecule at (0,0) and a molecule
at (9,9), the intermolecular potential would be calculated not as if they were
√(2×9<sup>2</sup>) nm away from each other, but rather 1 nm away: we act
as if there is a repeated image of the simulation box corner-to-corner such that
a (0, 0) is adjacent to the (9, 9). And while I've used two dimensions here,
this generalises to three dimensions.

<figure> <img src="/images/periodic-boundary-conditions.svg" alt="Diagram
showing a grid of the same two-dimensional box repeated in space. There are
three molecules in the box, and two molecules at opposite edges of the box are
shown as interacting with one another." style="max-width: 50%;" /> <figcaption
class="caption"> Diagram of the periodic boundary condition</figcaption>
</figure>

The periodic boundary condition does put a ceiling on how far away you can
calculate pairwise interactions with, because otherwise a molecule would 'feel'
itself and then you wouldn't know which direction it was supposed to go. This
can be compensated for with tail corrections, but I've written too much about
simulation theory at this point to get into that.

## References

1) Daan Frenkel and Berend Smit. 2002. Understanding Molecular Simulation: From
  Algorithms to Applications (2nd ed.). Academic Press, San Diego, CA.

2) M\. Scott Shell. 2019. ChE 210D: Principles of Moduern Molecular Simulation
  Methods. Course website, Department of Chemical Engineering, University of
  California, Santa Barbara

3) Nicholas Metropolis, Arianna W\. Rosenbluth, Marshall N\. Rosenbluth, Augusta
H\. Teller, and Edward Teller. 1953. Equation of State Calculations by Fast
Computing Machines. The Journal of Chemical Physics 21, 6 (June 1953),
1087–1092.

# Scratch

- Periodic boundary conditions

## Softwareish things to discuss

Random is a function!

Measurements saved me:

```fsharp
let mistake = existingDimension * (rand - 0.5) * sc.CutoffRadius
let correct = existingDimension + (rand - 0.5) * sc.CutoffRadius
```

But annoyances at handling powers

Performance difference:

```
git diff 82c048d..d47e311
```

Tricks to avoid allocations

- Buffers, mutation, not recalculating energy

Need to cite the lennard jones and periodic boundary condition wikipedians

[^chem-4501]: This course, CHEM 4501, was offered on Coursera and the excellent
    lectures from Professor Chris Cramer are available
    [here](https://www.youtube.com/playlist?list=PLkNVwyLvX_THU2_546uTLwxnCOhQmnkbf)
    and
    [here](https://www.youtube.com/playlist?list=PLkNVwyLvX_TGX40SR8dppBa3U66lano-s)

[^caveats]: It has been five years since I've last used this knowledge, so I'm
    might make some mistakes or gross oversimplifications in this explainer. 

[^md]: If this seems more complicated than solving for Newton's equations of
    motion at a molecular timescale with a small but finite time step then
    you're thinking of a different molecular simulation technique called
    [Molecular Dynamics](https://en.wikipedia.org/wiki/Molecular_dynamics),
    which is better than Monte Carlo for simulating some systems and worse than
    it at others.

[^teller]: The 'Edward Teller' cited in the author's list is [_that_](https://en.wikipedia.org/wiki/Edward_Teller) Edward Teller.
