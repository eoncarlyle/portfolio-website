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

What I have been working on for the last few weeks is a simulation of Argon gas
where the temperature, pressure, and number of molecules are fixed in a given
simulation.[^volume-moves] Because the size of the simulation box is allowed to
change, I can compare the volume of the simulation box against the very reliable
thermodynamic data we have on Argon. There are still some quirks to work out but
so far my simulation volumes are pretty close to the real-world values.

## Software commentary

With the science out of the way, let's turn our attention to the software
engineering. F# isn't a natural choice for Monte Carlo chemical simulations
because they are CPU bound operations. While simulations need to carry out file
I/O to display intermediate or final results, this is a small fraction of the
simulation's wall clock time. The amount of memory required to run these
simulations is also known once they begin: at the start of the simulation you
can load the relevant molecular positions and parameters into an array and just
make in-place changes from there. Perhaps you'll want a data structure to
populate simulation results and statistics, but because the number of simulation
cycles is fixed, this too is knowable from the start. While garbage collection
is helpful for interactive programs that cannot predict how much memory they
will need, GC pauses just slow the program down here. Owing to their age,
Fortran is a pretty common choice of language for Monte Carlo chemical
simulations, and heap allocation wasn't possible in the langauge until 1991
which was a full 38 years after the Rosenbluth paper.

Changes to a single molecule's position changes a single element of the
positions array, and simulated changes to box volume rescale every single
molecular position. There can be well over 100,000 position changes and 1000
volume changes in one of my simulations, so reallocating a new position buffer
each time would be a bad idea.

This isn't the 'proper' functional programming way to do it, but for performance
reasons I went with the approach below to prevent heap allocations in the
simulation loop: 

```fsharp
    member this.monteCarloLoop(positions: Positions) =
        let mutable boxLength = sc.InitialBoxLength
        let stats = SimulationStatistics(sc.Cycles)

        //...

        let energyPositions =
            { Positions = positions
              Energy = energy boxLength positions
              VolumeMovePositionBuffer =
                Array.map
                    (fun _ ->
                        { X = 0.0<nm>
                          Y = 0.0<nm>
                          Z = 0.0<nm> })
                    positions }

        for cycle in 1 .. sc.Cycles do
            // Main simulation loop
```

`SimulationStatistics` allocates a `[| for _ in 1..cycles ->
0.0<nm> |]` during instantiation for `boxLengthTimeseries`, meaning updates to
the time series represent mutable state stored in `stats`. The
`VolumeMovePositionBuffer` is populated when an attempt is made to change the
simulation box volume. If the attempt is successful and the volume does change,
the mutable `energyPositions.Positions` is overwritten with the new positions
after the volume change. Calculating `energyPositions.Energy` ahead of time is
also helpful. If the first attempt to move a molecule or change the volume
fails we shouldn't recalculate the energy because we already know what it is.
But every time a move is successful we save the energy we calculated when making
the successful attempt into `energyPositions.Energy`. This means the energy of a
configuration is never recalculated if we already know it.

While I'm emphasising performance in this simulation, the program runs multiple
simulations where each has its own thread rather than trying to run a single
simulation across multiple threads, and this has to do with random number
generator seed. When new molecule positions or simulation box volumes are
attempted, we accept move if _r_ < _e_<sup>b</sup> for random _r_ and _b_ that
depends on if a translation or volume move is being attempted. As a result, any
Monte Carlo simulation results to be averaged across multiple simulations with
different random seeds, so `NptSimulation` requires a `randomSeed` parameter.
Given that a single simulation isn't very useful on its own and that confidence
intervals decrease with more simulation replicas across different random seed
values there isn't that much to gain.[^sequential]

Because I hadn't done scientific computing in F# before I didn't really have a
reason to use F# units of measure. When I was learning the language I was a
little sceptical about units of measure in the language because they're a lot
more concrete than nearly anything else you think of when you think about
languages. When first writing the translational move logic I orignally wrote
`wrongUnits` and tried to use it as a `float<nm>`. But because
`existingDimension` and `sc.CutoffRadius` are both `float<nm>`, the compiler
caught my mistake.

```
let wrongUnits = existingDimension * (rand - 0.5) * sc.CutoffRadius
let correct = existingDimension + (rand - 0.5) * sc.CutoffRadius 
```

I'm now much more sold on this being a language level feature, because baking
this into a `type LengthNm = { Length: float }` would require dedicated
`LengthNm` functions instead of using anything that already accepts `float`. For
example, the assignment `let d = abs d % boxLength` uses both standard library
`abs` and the `float<nm>` unit of measure in `boxLength` and this is a lot less
annoying than having to write some generic `abs'<'a>`, lose typing gauntness,
or both. 

Something that is way harder to replace with a hand-rolled unit of measure
system are statements like `let beta = 1.0 / (kB * sc.Temperature)` because the
units of the denominator are _eV_, and the compiler is unfazed by `val beta:
float</eV>`. There are a couple of places where I need to write `a * a * a`
rather than `a ** 3` because `**` does not preserve units. But working around
parts of the language that don't handle units of measure well is a small price
to pay.

I didn't want performance to be an afterthought or something that I only
addressed after the fact, so I used `BenchmarkDotNet` and the free trial of
JetBrains dotTrace to keep an eye on performance. `LJPotentials.Pairwise` is
called at least a hundred times when evaluating a single Monte Carlo move, small
changes to its performance can have a large impact. This method evaluates the
_V_<sub>LJ</sub> from the equation in the theory section, so it needs to
calculate both (_σ_/_r_)<sup>12</sup> and (_σ_/_r_)<sup>6</sup>. Originally I
was doing this in the straightforward way, but then I made a slight change in
`82c048d` and re-ran my benchmarks:

```diff
// git diff d47e311...82c048d
 type LJPotentials(ε: float<eV>, σ: float<nm>, rCutoff: float<nm>) =
     interface Potentials with
         member this.Pairwise(r: float<nm>) : float<eV> =
-            let a = pown (σ / r) 6
-            4.0 * ε * (a * a - a)
+            4.0 * ε * ((pown (σ / r) 12) - (pown (σ / r) 6))
```

Between those two commits the average operation time went from (9.71 ± 0.016)s to (8.94 ± 0.034)s for a speedup of almost 8%. [^unceartainty] 

I thought I was being pretty careful about avoiding heap allocations in the
simulation look, but profiling with dotMemory showed that my `translate`
function was responsible for several megabytes of heap allocations in short
simulations that took less than two minutes to run. I saw the familiar
generation garbage collection sawtooth pattern in heap sizes with generation
zero topping out around 8 MB. At `334a06b`, `translate` called nested function `naiveTranslation`:

```fsharp
let translate (existingDimension: float<nm>) (rand: float) =
    let naiveTranslation =
        (existingDimension + 2.0 * (rand - 0.5) * sc.MaximumTranslationMovement) % boxLength
    //...
```

The Rider IL decompiler showed the following for that function; the
`naiveTranslation` call was allocating on the heap as an `FSharpFunc<'T, 'U>`:

```csharp
    internal BasicNpt.TranslationMoveOutcome translationalMcMove(
      int selectedMolIdx,
      double boxLength,
      BasicNpt.EnergyPositions energyPositions)
    {
      //...
      FSharpFunc<double, FSharpFunc<double, double>> translate = (FSharpFunc<double, FSharpFunc<double, double>>) new BasicNpt.translate@225(this, boxLength);
      //...
```

After unnesting `naiveTranslation` in `aabd171` the sawtooth heap pattern was replaced with a more stable 1.5MB generation 0, the remaining heap allocations were .NET internal things.



> !Note: need to introduce the term 'move' as well as 'translation move' or
'volume move', editor sould flag this and stop me from publishing before I
address this note. Also need to cite the lennard jones and periodic boundary condition wikipedians


## Remaining outline
- Power performance
- Inlined  heap stuff

## Limitations and future work
- Adjust max vol/tra to fix tweaks
- Handling different
- Diferent molecule types, more complicated molecules

But annoyances at handling powers

Tricks to avoid allocations


### `334a06b`

Familiar sawtooth with 3 spikes, heap topping out around 8.03 MB each time

```
| Method         | molecules | cycles | Mean    | Error    | StdDev   | Median  | Allocated |
|--------------- |---------- |------- |--------:|---------:|---------:|--------:|----------:|
| MonteCarloLoop | 125       | 1000   | 6.561 s | 0.3183 s | 0.9284 s | 6.079 s | 149.66 KB |
```

```csharp
    internal BasicNpt.TranslationMoveOutcome translationalMcMove(
      int selectedMolIdx,
      double boxLength,
      BasicNpt.EnergyPositions energyPositions)
    {
      double randX = this.random.NextDouble();
      double randY = this.random.NextDouble();
      double randZ = this.random.NextDouble();
      FSharpFunc<double, FSharpFunc<double, double>> translate = (FSharpFunc<double, FSharpFunc<double, double>>) new BasicNpt.translate@225(this, boxLength);
      BasicNpt.Position originalMolecule = energyPositions.Positions@[selectedMolIdx];
      double u0 = energyPositions.Energy@;
      BasicNpt.Position translatedMolecule = new BasicNpt.Position(FSharpFunc<double, double>.InvokeFast<double>(translate, originalMolecule.X@, randX), FSharpFunc<double, double>.InvokeFast<double>(translate, originalMolecule.Y@, randY), FSharpFunc<double, double>.InvokeFast<double>(translate, originalMolecule.Z@, randZ));
      energyPositions.Positions@[selectedMolIdx] = translatedMolecule;
      double num = this.energy(boxLength, energyPositions.Positions@);
      if (this.random.NextDouble() < Math.Exp(-1.0 * (num - u0) / (BasicNpt.kB * this.sc.Temperature@)))
      {
        energyPositions.Energy = num;
        return BasicNpt.TranslationMoveOutcome.get_Accepted();
      }
      energyPositions.Positions@[selectedMolIdx] = originalMolecule;
      return BasicNpt.TranslationMoveOutcome.get_Rejected();
    }
```

### `aabd171`

1.73 MB heap, never any generation 0 -> 1

- Recomputing these in the morning, I am not sure that the recompile is actually
  taking so doing that explicitly may help

```
| Method         | molecules | cycles | Mean    | Error    | StdDev   | Median  | Allocated |
|--------------- |---------- |------- |--------:|---------:|---------:|--------:|----------:|
| MonteCarloLoop | 125       | 1000   | 6.515 s | 0.3170 s | 0.9246 s | 6.086 s | 149.66 KB |

```



## References

1) Daan Frenkel and Berend Smit. 2002. Understanding Molecular Simulation: From
  Algorithms to Applications (2nd ed.). Academic Press, San Diego, CA.

2) M\. Scott Shell. 2019. ChE 210D: Principles of Moduern Molecular Simulation
  Methods. Course website, Department of Chemical Engineering, University of
  California, Santa Barbara

3) Nicholas Metropolis, Arianna W\. Rosenbluth, Marshall N\. Rosenbluth, Augusta
H\. Teller, and Edward Teller. 1953. Equation of State Calculations by Fast
Computing Machines. The Journal of Chemical Physics 21, 6 (June 1953),
1087–1092\.

4) John Reid. 1992. The advantages of Fortran 90. Computing 48, 3–4 (Sept. 1992), 219–238.

# Scratch



[^chem-4501]: This course, CHEM 4501, was offered on Coursera and the excellent
    lectures from Professor Chris Cramer are available
    [here](https://www.youtube.com/playlist?list=PLkNVwyLvX_THU2_546uTLwxnCOhQmnkbf)
    and
    [here](https://www.youtube.com/playlist?list=PLkNVwyLvX_TGX40SR8dppBa3U66lano-s)

[^caveats]: It has been five years since I've last used this knowledge, so I'm
    might make some mistakes or gross oversimplifications in this explainer. 

[^md]: If this seems more complicated than solving for Newton's equations of
    motion at a molecular timescale with a small but finite time step then what
    you're thinking of is a different molecular simulation technique called
    [Molecular Dynamics](https://en.wikipedia.org/wiki/Molecular_dynamics),
    which is better than Monte Carlo for simulating some systems and worse than
    it at others.

[^teller]: The 'Edward Teller' cited in the author's list is [_that_](https://en.wikipedia.org/wiki/Edward_Teller) Edward Teller\.

[^volume-moves]: In the last section I only described how movement of molecules
    is evaluated and didn't explain how volume moves work, they follow an
    analogous path. Shell's course website or _Understanding Molecular
    Simulation_ both explain this topic quite well.

[^sequential]: It is also worth noting that the energy needs to be evaluated at
    each step of the simulation, so parallelisation can't be used to run the
     1/_N_ cycles across _N_ threads. It could be helpful for parallelising the
     distance calculation, but there are other optimisations you'd make well
     before that point if I recall correctly.

[^unceartainty]: Uncertainties provided are standard error as calculated by
    BenchmarkDotNet

