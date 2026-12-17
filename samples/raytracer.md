# Ray Tracer

The final scene of Peter Shirley's *Ray Tracing in One Weekend*, written
in Hen: about 500 spheres, three kinds of material, a camera with depth of
field, written out as a PPM image. It follows the book's algorithm step by
step; the code is Hen's own.

It shows Hen at ordinary numeric work: plain structs passed by value, pure
procedures, a tagged union for the materials, a procedure automation in
place of operator overloading, and an object for the camera. Nothing in it
is a [resource](../resources.md), so ownership never comes up.

## The build

```text
# -- raytracer.hencompile
--owner=_
--project=raytracer
--redefine real=r064        # -- the book uses double
```

```console
henc raytracer.hencompile raytracer.hen
./raytracer > image.ppm
```

At 1200 pixels wide with 500 samples a pixel, it runs for a long time, as
the book's does. Set `.width = 400` and `.samples = 10` in `main` for a
quick look.

## The standard library it assumes

Hen's standard library is not written yet. The program needs only these,
from three imaginary modules:

```hen
# -- math
var PI as 3.1415926535897932385;
var INF as ...;                                       # -- the platform's infinity, as a real
proc sqrt as @(.pure) (real x) real { ... }
proc tan  as @(.pure) (real x) real { ... }
proc abs  as @(.pure) (real x) real { ... }
proc min  as @(.pure) (real a, real b) real { ... }
# export label { PI; INF; sqrt; tan; abs; min; };

# -- random
proc unit    as () real { ... }                       # -- in [0, 1)
proc between as (real lo, real hi) real { ... }       # -- in [lo, hi)
# export label { unit; between; };

# -- io
proc print  as (@(.ro) ^[? data] text) { ... }       # -- to the standard output
proc eprint as (@(.ro) ^[? data] text) { ... }       # -- to the standard error
proc print_sint  as (sint n) { ... }                 # -- n in decimal
proc eprint_sint as (sint n) { ... }
# export label { print; eprint; print_sint; eprint_sint; };
```

The `random` procedures are not pure: each call moves the generator on.

## The program

```{literalinclude} src/raytracer.hen
:language: hen
```

## What it uses

| Area | Used |
|------|------|
| structs by value | `Vec3`, `Ray`, `Interval`, `HitRecord`; returned as `{a, b, c}` |
| type names | `Point3` and `Color` are other names for `Vec3` |
| pure procedures | the vector maths, `reflect`, `refract`, `reflectance`, `clamp` |
| procedure automation | `mul`: `mul_vv` for two vectors, `mul_sv` for a number and a vector |
| pipes | `center \| sub to_view \| sub half_u \| sub half_v`; `\| mul 0.5, $` puts the value second |
| tagged union | `Material`; `which typeof(rec.mat)` with every member and `Material.void` |
| automatic dereference | `^HitRecord rec^`, `@(.ro) ^Sphere s^`: written as `rec.t`, read as `s.center` |
| object | `Camera`: private fields and `get_ray`, a public `render`, an `.init` from a `View` |
| named initializers | `{.lam = {...}}` for a union member, `View{.width = 1200, ...}` |
| casts | `cast(n)` from `sint` to `real`; `@(.reduce) cast` back, dropping the fraction |
| arrays | `[MAX_SPHERES Sphere]` inside `World`, on the stack |
| loops | ranges with negative ends, `for 0..<samples` with no variable, `loop` with a `return` |
| asserts | `add_sphere` checks the world is not full |
| compile-time constants | `var MAX_SPHERES as 500;` as an array length |
| printing | `io.print` for text, `io.print_sint` for numbers known only while running |
| build file | `--redefine real=r064` for the whole program |

## Findings

| # | Finding | Verdict |
|---|---------|---------|
| F104 | vector maths without operators: nested calls, or pipes | **Holds** |

### F104: vector maths without operators

Hen has no operator overloading, and will not: every operation is a call,
and which procedure runs is always plain to see. Written as calls, the
densest line of the camera nests:

```hen
Point3 upper_left = sub(sub(sub(center, mul(view.focus_dist, w)),
                            div(vp_u, 2.0)),
                        div(vp_v, 2.0));
```

The vector procedures are all [pure](../procedure.md#pure-procedures), so
they can be [piped](../procedure.md#piping) instead, read left to right:

```hen
Vec3 to_view = mul(view.focus_dist, w);
Vec3 half_u = div(vp_u, 2.0);
Vec3 half_v = div(vp_v, 2.0);
Point3 upper_left = center | sub to_view | sub half_u | sub half_v;
```

C++ writes it `center - focus_dist * w - vp_u / 2 - vp_v / 2`.

**Holds.** It stays more verbose than C++ on purpose. Pipes keep a chain
of pure steps flat, and a procedure automation gives `mul` one name for
both kinds.
