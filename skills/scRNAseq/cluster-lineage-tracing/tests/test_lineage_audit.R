## Synthetic fixtures for the lineage audit helpers.
## Run from the skill root: Rscript --vanilla tests/test_lineage_audit.R

args <- commandArgs(trailingOnly = FALSE)
file_arg <- grep("^--file=", args, value = TRUE)
here <- if (length(file_arg)) {
  dirname(normalizePath(sub("^--file=", "", file_arg)))
} else {
  getwd()
}
source(file.path(here, "..", "scripts", "lineage_audit.R"))

set.seed(42)
cat("fixture: separated and overlapping pairs\n")

blob <- function(n, centre, sd = 1) {
  m <- matrix(rnorm(n * length(centre), sd = sd), ncol = length(centre))
  sweep(m, 2, centre, "+")
}

knn_from <- function(x, k = 20L) {
  d <- as.matrix(stats::dist(x))
  t(vapply(seq_len(nrow(d)), function(i) order(d[i, ])[2:(k + 1L)], integer(k)))
}

sep <- rbind(blob(150, rep(-6, 5)), blob(150, rep(6, 5)))
sep_labels <- rep(c("A", "B"), each = 150)
sep_knn <- knn_from(sep)
sep_geo <- lt_pair_geometry(sep, sep_labels, data.frame(a = "A", b = "B"))
sep_mix <- lt_knn_mixing(sep_knn, sep_labels, data.frame(a = "A", b = "B"))
stopifnot(sep_geo$silhouette > 0.7,
          sep_geo$centroid_distance > 10,
          sep_mix$mixing_a_to_b < 0.05,
          sep_mix$mixing_b_to_a < 0.05)

over <- rbind(blob(150, rep(0, 5), sd = 2), blob(150, rep(0, 5), sd = 2))
over_labels <- rep(c("A", "B"), each = 150)
over_knn <- knn_from(over)
over_geo <- lt_pair_geometry(over, over_labels, data.frame(a = "A", b = "B"))
over_mix <- lt_knn_mixing(over_knn, over_labels, data.frame(a = "A", b = "B"))
stopifnot(over_geo$silhouette < 0.2, over_mix$mixing_a_to_b > 0.3)

cat("fixture: directed, reversed and symmetric chains\n")

chain <- function(nA = 100, nB = 100, nC = 100,
                  ab = 0.30, ba = 0.02, bc = 0.30, cb = 0.02) {
  labels <- rep(c("A", "B", "C"), c(nA, nB, nC))
  n <- length(labels)
  t <- matrix(0, n, n)
  idx <- split(seq_len(n), factor(labels, c("A", "B", "C")))
  fill <- function(rows, cols, w) t[rows, cols] <<- w / length(cols)
  fill(idx$A, idx$A, 1 - ab)
  fill(idx$A, idx$B, ab)
  fill(idx$B, idx$A, ba)
  fill(idx$B, idx$B, 1 - ba - bc)
  fill(idx$B, idx$C, bc)
  fill(idx$C, idx$B, cb)
  fill(idx$C, idx$C, 1 - cb)
  list(transition = t, labels = labels)
}

pairs <- data.frame(a = "A", b = "B")
fwd <- chain()
fwd_flow <- lt_cluster_flow(fwd$transition, fwd$labels)
fwd_dir <- lt_flow_direction(fwd_flow, pairs)
stopifnot(abs(sum(fwd_flow$flow[fwd_flow$from == "A"]) - 100) < 1e-8,
          fwd_dir$D > 0.2,
          fwd_dir$forward_per_cell > fwd_dir$reverse_per_cell)

rev <- chain(ab = 0.02, ba = 0.30)
rev_dir <- lt_flow_direction(lt_cluster_flow(rev$transition, rev$labels), pairs)
stopifnot(rev_dir$D < -0.2, sign(rev_dir$D) == -sign(fwd_dir$D))

sym <- chain(ab = 0.10, ba = 0.10)
sym_dir <- lt_flow_direction(lt_cluster_flow(sym$transition, sym$labels), pairs)
stopifnot(abs(sym_dir$D) < 1e-8, abs(sym_dir$ratio - 1) < 1e-6)

cat("fixture: per-sample sign agreement\n")

agree <- lt_sign_agreement(list(s1 = fwd_flow, s2 = fwd_flow), pairs)
split <- lt_sign_agreement(list(s1 = fwd_flow, s2 = lt_cluster_flow(rev$transition, rev$labels)), pairs)
stopifnot(agree$consistent, agree$agreement == 1,
          !split$consistent, split$agreement == 0.5,
          agree$n_sample == 2)

cat("fixture: bridge doublets\n")

bridge <- rbind(
  blob(120, rep(-6, 5)),
  blob(120, rep(6, 5)),
  blob(40, rep(0, 5))
)
bridge_labels <- c(rep("A", 120), rep("B", 120), rep(c("A", "B"), each = 20))
bridge_score <- c(rep(0, 240), rep(1, 40))
bd <- lt_bridge_doublets(bridge, bridge_labels, data.frame(a = "A", b = "B"),
                         bridge_score)
stopifnot(bd$n_bridge > 0, bd$ratio > 3, bd$p < 0.01)

cat("fixture: stability and identity\n")

jac <- lt_cluster_jaccard(sep_labels, sep_labels)
stopifnot(all(jac$jaccard == 1), all(jac$best_match == jac$cluster))
stopifnot(abs(lt_cluster_jaccard(c("A", "A", "B", "B"),
                                 c("A", "B", "A", "B"))$jaccard[1] - 1 / 3) < 1e-12)

cat("fixture: shuffled cell order is invariant\n")

set.seed(7)
perm <- sample(seq_len(nrow(fwd$transition)))
permuted <- lt_cluster_flow(fwd$transition[perm, perm], fwd$labels[perm])
perm_dir <- lt_flow_direction(permuted, pairs)
stopifnot(abs(perm_dir$D - fwd_dir$D) < 1e-10,
          abs(perm_dir$forward - fwd_dir$forward) < 1e-10)

cat("fixture: invalid input is rejected\n")

reject <- function(expr) inherits(try(expr, silent = TRUE), "try-error")
stopifnot(reject(lt_cluster_flow(fwd$transition, c(fwd$labels[-1], NA))),
          reject(lt_cluster_flow(fwd$transition, c(fwd$labels[-1], ""))),
          reject(lt_knn_mixing(sep_knn, sep_labels, data.frame(a = "A", b = "Z"))),
          reject(lt_cluster_flow(fwd$transition, fwd$labels[-1])),
          reject(lt_cluster_flow(matrix(1, 2, 3), c("A", "B"))))

cat("all lineage audit fixtures passed\n")
