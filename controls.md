# Finite controls

## Two ways to obtain the wrong pair

Give one user all three memberships. Files a and b have all three, and c has one. If the two paths coincide after projection, redrawing both gives pair {a,b} mass 9/15. Redrawing only the second gives 2(3/7)(3/4). Their densities relative to 1/3 are 9/5 and 27/14, both above 16/9. With a membership oracle one could accept a distinct projected pair with probability reciprocal to the product of the two multiplicities. This would cancel the bias. The test concerns unweighted redraw only.

Now extend the separable marks used in the size estimator of Amossen, Campagna and Pagh (Algorithmica 69, §2.1, https://doi.org/10.1007/s00453-012-9692-9) to a different task. Give all groups the same two users and partition thirteen files among them. Subtract an independent uniform file mark from an independent uniform user mark modulo one for every cell. Take the two smallest scores. Each cell is included with probability 1/13 by symmetry. Conditional on shorter circular distance q between user marks, the scores in each column start at an independent uniform s and end at s+q modulo one. A wrapping column cannot win both slots. Otherwise each of twelve other starts must avoid [0,s+q] and its translate by −q. The probability that a specified column wins both is

$$
2\int_0^{1/2}\int_0^{1-2q}(1-s-2q)^{12}\,ds\,dq=1/(13\cdot14).
$$

Its pair density is $\binom{26}{2}/(13\cdot14)=25/14>16/9$. This calculation only tests that extension to pairs. The four-cell example in the paper is a separate control with zero mass on four of six pairs.

## Inputs

Use the two official SNAP compressed files under their original names. The loader compares SHA-256 of the compressed bytes before reading. The archive does not redistribute messages.

| Dataset and original file | Compressed SHA-256 |
|---|---|
| [CollegeMsg](https://snap.stanford.edu/data/CollegeMsg.html) · [CollegeMsg.txt.gz](https://snap.stanford.edu/data/CollegeMsg.txt.gz) | 50ae2d98ed3bad9ddb18dbd495a89e5e10cfb8f7e86932827db29fc41b41f9fa |
| [email-Eu-core](https://snap.stanford.edu/data/email-Eu-core-temporal.html) · [email-Eu-core-temporal.txt.gz](https://snap.stanford.edu/data/email-Eu-core-temporal.txt.gz) | f6cc93249978e59d1aba111b55ea10ec553917419a3be1210012b5db3580efa6 |

For each trace score each intermediary by the sum of its distinct inbound and outbound degrees, breaking ties by smaller ID. Freeze the top three offline. This deliberately selects busy intermediaries and uses the complete graph. The two cases do not estimate a population rate. Sort messages by time, breaking ties by original row. On a message from a to b add the incoming fact if b is selected, then the outgoing fact if a is selected. On each side keep the first occurrence only. Paths need not respect chronology within the prefix. Self-pairs are allowed.

| Input | Messages | Hubs | Facts | Final cells with 1, 2, 3 witnesses | First violation |
|---|---:|---|---:|---|---:|
| College | 59835 | 103,32,105 | 967 | 61572,3540,230 | 19 |
| Email | 332334 | 90,120,214 | 1292 | 76589,21572,6370 | 42 |

## What the measurements establish

At every prefix the materialized and mask indices agree on the histogram by multiplicity. The full rank image is also checked against all keys for n at most 30. With histogram counts h_i, the number of unordered cell pairs of type (i,j) is h_i h_j for i<j or choose(h_i,2) for i=j. Each receives weight ij. Divide by total pair weight and compare the resulting density to 1/4 and 7/4 with exact rationals. At the final prefix, 239231005 of 2134755811 College pairs and 390363711 of 5463312715 Email pairs violate a bound. These are deterministic calculations over all types. Random draws serve only as implementation checks. Paths stores complete lists for random access. Explicit also stores witness counts. Masks partitions by the current subset of groups, so each nonempty intersection defines one disjoint block of answers.

The quota experiment uses the nested and crossing four-entry lists in replay.py at width 64. After time 8192 each gives the maximum quota. The script checks A32 on every schedule and on both common minima. Each entry in turn is the hidden truth. Columns of replay.expected under alloc are grants, physical refusal times, flippable refusal times, simulated refusals and candidate evaluations. The eight rows sum to the following on either trace.

| Policy | Grants | Physical | Flippable | Simulated | Evaluations |
|---|---:|---:|---:|---:|---:|
| Bare |37|24|8|0|0|
| Filter |37|8|8|16|153|
| Floor |20|0|0|28|192|
| Informed |37|0|0|24|61|

The allocator depends on time and replies. Both traces reach the same proposal times, so they do not give independent quota evidence. Physical requests equal grants plus refusals for these policies. A readable quota removes refusals. An address that encodes rejection, even on a dummy allocation, supplies extra information. The proof requires a silent cap except on a request. At width 8 grants.py checks 108570 grid cases. The full-height synthetic stress in catalogue_standalone.py at width 122880 is a compressed arithmetic test, not a run on real input of that size.

The backup reads a largest rectangle or enumerates tiny answers. Equal-seed archive and backup behavior is compared under bare, filter and informed policies. The backup alone can omit pairs. No experiment runs the full large-constant sampler of U. In the traces a feasible common floor happens to exist, unlike the asymptotic family in L10.

Python 3.11.4, x86-64, Xeon Platinum 8362, shared CPU. Each method receives a warm-up. Nine runs include each update and display. Index order rotates and the quota runs shuffle configuration order. Timing excludes input preparation and oracle checks. The local service has no remote delay. The reported median divides elapsed nanoseconds by 1000 times the fact count, with an additional divisor of eight for pooled quota measurements. The filter was faster on 2/9 and 5/9 matched runs. Peak Python allocations use a separate tracemalloc run and exclude input, interpreter baseline and native memory outside the tracer. These figures do not certify a RAM bound. Raw timing vectors and peaks are in measurements.txt. Use summarize.py to recompute the medians from this record.

## A bounded payload implementation

The post hoc fit test uses fit.cpp for online updates and selections. Each update receives a grant bit from the streaming policy in replay.py, the current fact, and an externally supplied word. The test harness buffers inputs for reproducibility. The index does not inspect any future bit. A page holds 256 or 128 unsigned 16-bit records. Each packs a side, the original 12-bit ID and three membership bits. Scan for the endpoint, update its mask or append it. For each display count endpoints in the two sets of eight buckets, enumerate the 49 positive-mask products with intersecting masks, and unrank within each by scanning the records. All allocated payload is counted including empty pages. The maximum granted payload was 8192 bytes in the 512-byte test. Fixed metadata is extra. The tested 64-bit build uses a directory of sixteen pointers and two unsigned counters, 136 bytes in total. Local counts, ranks and the display take constant scratch. The Python driver, allocator metadata, process I/O and C++ runtime are outside the payload count. The scan takes linear work in the retained endpoint count. This implementation is restricted to these sizes and all endpoints must fit.

For n below two return the entire answer. Otherwise put N=n(n−1). With a fresh uniform 64-bit word, rank modulo N gives each residue either the floor or ceiling of 2^64/N preimages. Divide the rank by n−1 to recover the first position. The remainder gives the second after skipping the first. This is a bijection. Relative error for each ordered pair is at most N/2^64. The unordered density averages the two orientations. The maximum n here is 104531. No rejection or random overflow can change this law. The test uses seeded words plus deliberate extreme values to validate the decoding, not as evidence of ideal randomness.

For each trace, each of eight truths and all four policies, fit.py checks every returned count and both positions against a separate Python decoder and tests membership against materialization. If s_t records are needed and p_t pages are held, the smallest even payload per page that suffices is the maximum of 2 ceil(s_t/p_t) over all prefixes. Overflow ends that run as a failure. Both the smallest sufficient payload and the first failed update are reported by fit.expected. No successful-run conditioning enters the theorem.

| Trace | Peak records | Worst minimum payload | Checked at 512 B | Completed at 256 B | First overflow times at 256 B (runs) |
|---|---:|---:|---:|---:|---|
| College |756|504 B|30944|6/32|447 (20), 619 (3), 795 (3)|
| Email |748|500 B|41344|6/32|548 (10), 780 (13), 1066 (3)|

A failure here applies only to the stated representation and policy. A successful trace neither certifies the asymptotic algorithm nor removes the need for its worst-case bound.
