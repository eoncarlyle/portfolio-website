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
the Lennard-Jones potential, where 

<figure> <img src="/images/lennard-jones-equation.svg" alt="Equation of the
Lennard-Jones Potential, V_LJ(r) = 4ε((σ/r)^12−(σ/r)^6)" style="max-width: 40%;"
/> </figure>

<figure> <img src="/images/lennard-jones-potential.svg" alt="Diagram of the
Lennard-Jones potential" style="max-width: 75%;" /> <figcaption class="caption">
Diagram of the Lennard-Jones potential </figcaption> </figure>

## References

1) Daan Frenkel and Berend Smit. 2002. Understanding Molecular Simulation: From
  Algorithms to Applications (2nd ed.). Academic Press, San Diego, CA.

2) M. Scott Shell. 2019. ChE 210D: Principles of Moduern Molecular Simulation
  Methods. Course website, Department of Chemical Engineering, University of
  California, Santa Barbara

# Scratch

## Need to explain

- Minimising energy and Lennard-Jones potential
- Boltzman Monte-Carlo weighting
- Periodic boundary conditions

## Softwareish things to discuss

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

[^chem-4501]: This course, CHEM 4501, was offered on Coursera and the excellent
    lectures from Professor Chris Cramer are available
    [here](https://www.youtube.com/playlist?list=PLkNVwyLvX_THU2_546uTLwxnCOhQmnkbf)
    and
    [here](https://www.youtube.com/playlist?list=PLkNVwyLvX_TGX40SR8dppBa3U66lano-s)

[^caveats]: It has been five years since I've last used this knowledge, my
    apologies if I get some details wrong

[^md]: If this seems more complicated than solving for Newton's equations of
    motion at a molecular timescale with a small but finite time step then
    you're thinking of a different molecular simulation technique called
    [Molecular Dynamics](https://en.wikipedia.org/wiki/Molecular_dynamics)
