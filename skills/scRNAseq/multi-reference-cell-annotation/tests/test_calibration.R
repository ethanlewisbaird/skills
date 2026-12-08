# Synthetic checks for calibration, panel-score and cluster-merge helpers.
# No research objects, no network.
source('scripts/calibration.R')

# --- Isotonic curve: ordering, monotonicity and extremes -------------------
set.seed(42)
score <- runif(4000)
correct <- rbinom(4000, 1, plogis((score - 0.5) * 6))
f <- pda_iso(score, correct)
grid <- seq(0, 1, 0.01)
pred <- f(grid)
stopifnot(
  all(is.finite(pred)),
  all(diff(pred) >= -1e-12),          # non-decreasing
  pred[1] < 0.35,                     # low scores are unreliable
  pred[length(pred)] > 0.75,          # high scores are reliable
  abs(pred[51] - 0.5) < 0.15          # ~midpoint near 0.5
)

# The same curve from shuffled input: isoreg's fit is score-ordered, so input
# order must not change the result.
o <- sample(length(score))
f2 <- pda_iso(score[o], correct[o])
stopifnot(max(abs(f2(grid) - pred)) < 1e-12)

# Ties and duplicates are handled.
dup_score <- c(0.1, 0.1, 0.1, 0.5, 0.5, 0.9, 0.9)
dup_correct <- c(0, 1, 0, 1, 0, 1, 1)
fd <- pda_iso(dup_score, dup_correct)
stopifnot(all(diff(fd(seq(0, 1, 0.05))) >= -1e-12), fd(0.05) < fd(0.95))

# All-correct and all-wrong vectors stay clamped.
stopifnot(abs(pda_iso(score, rep(1, 4000))(0.2) - 1) < 1e-12)
stopifnot(abs(pda_iso(score, rep(0, 4000))(0.8) - 0) < 1e-12)

# Bad input is rejected.
stopifnot(isTRUE(tryCatch(pda_iso(c(1, 2), 1), error = function(e) TRUE)))
stopifnot(isTRUE(tryCatch(pda_iso(c(1, NA), c(0, 1)), error = function(e) TRUE)))

# --- Applying a calibration table -----------------------------------------
hold <- data.frame(reference = rep(c('A', 'B'), each = 4000),
                   score = c(score, score),
                   correct = c(correct, 1 - correct))
cal <- pda_calibrate(c(0.1, 0.5, 0.9), 'A', hold)
stopifnot(length(cal) == 3, all(cal >= 0), all(cal <= 1), cal[1] < cal[3])
stopifnot(all(abs(pda_calibrate(0.5, 'A', hold) - f(0.5)) < 1e-12))
stopifnot(isTRUE(tryCatch(pda_calibrate(0.5, 'C', hold), error = function(e) TRUE)))

# A reference whose held-out calls are always wrong must calibrate near zero.
hold_bad <- data.frame(reference = 'bad', score = score, correct = 0)
stopifnot(abs(pda_calibrate(0.9, 'bad', hold_bad)) < 1e-12)

# --- Marker-panel scores ---------------------------------------------------
genes <- c('g1', 'g2', 'g3', 'g4', 'g5', 'g6', 'g7', 'g8')
cells <- paste0('c', 1:20)
mat <- matrix(0, length(genes), length(cells), dimnames = list(genes, cells))
mat[c('g1', 'g2', 'g3'), 1:10] <- 3     # enriched in the first group only
mat[c('g1', 'g2', 'g3'), 11:20] <- 1
mat['g4', ] <- rep(c(1, 3), 10)         # varies, but balanced between groups
mat['g6', ] <- rev(rep(c(1, 3), 10))
mat[c('g5', 'g7', 'g8'), ] <- 0         # never expressed
ps <- pda_panel_scores(mat, list(stage = c('g1', 'g2', 'g3'),
                                 uniform = c('g4', 'g6'),
                                 absent = c('g5', 'g7')))
stopifnot(
  all(ps[1:10, 'stage'] > 0),
  all(ps[11:20, 'stage'] < 0),
  abs(mean(ps[1:10, 'uniform'])) < 1e-12,
  abs(mean(ps[11:20, 'uniform'])) < 1e-12,
  is.na(ps[1, 'absent']),               # no informative gene left
  identical(rownames(ps), cells)
)

# Zero-variance genes do not dilute a panel mean: dropping g5 changes nothing.
ps2 <- pda_panel_scores(mat, list(stage = c('g1', 'g2', 'g3', 'g5')))
stopifnot(max(abs(ps2[, 'stage'] - ps[, 'stage'])) < 1e-12)

# A panel with fewer than two usable genes is rejected or returns NA.
stopifnot(isTRUE(tryCatch(
  pda_panel_scores(mat, list(one = 'g1')), error = function(e) TRUE)))

# --- Merge by cluster, never by position -----------------------------------
cluster_table <- data.frame(cluster = 0:12, n = 100L, stringsAsFactors = FALSE)
# Annotation rows in lexicographic order, as a factor sort would produce.
lev <- as.character(0:12)
lex <- lev[order(lev)]
annotation <- data.frame(cluster = lex, marker = as.numeric(lex) * 10,
                         stringsAsFactors = FALSE)
merged <- pda_merge_by_cluster(cluster_table, annotation)
stopifnot(
  nrow(merged) == 13L,
  all(merged$marker == as.numeric(merged$cluster) * 10),
  identical(merged$n, cluster_table$n[match(merged$cluster, as.character(cluster_table$cluster))])
)

# Duplicated and unmatched keys are rejected rather than silently recycled.
dup <- rbind(annotation, annotation[1, ])
stopifnot(isTRUE(tryCatch(pda_merge_by_cluster(cluster_table, dup),
                          error = function(e) TRUE)))
extra <- rbind(annotation, data.frame(cluster = 99, marker = 1))
stopifnot(isTRUE(tryCatch(pda_merge_by_cluster(cluster_table, extra),
                          error = function(e) TRUE)))

cat('all calibration, panel and merge tests passed\n')
