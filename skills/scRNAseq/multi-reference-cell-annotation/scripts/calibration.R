# Calibration, marker-panel and alignment helpers for multi-reference annotation.
# Deterministic functions only: no research objects are loaded here.

# Isotonic accuracy-vs-score curve fitted on held-out reference cells.
# isoreg returns its fitted values in sorted-score order while `x` stays in the
# input order, so the scores are sorted before pairing them with the fit.
pda_iso <- function(score, correct) {
  if (length(score) != length(correct)) stop('score and correct differ in length')
  if (anyNA(score) || anyNA(correct)) stop('score and correct must not contain NA')
  iso <- isoreg(score, correct)
  xs <- sort(score)
  ys <- iso$yf
  keep <- !duplicated(xs, fromLast = TRUE)
  approxfun(xs[keep], ys[keep], method = 'constant', rule = 2, f = 0)
}

# Apply a per-reference calibration table to new scores.
# `holdout` needs columns reference, score and correct (one row per held-out cell).
pda_calibrate <- function(scores, reference, holdout) {
  needed <- c('reference', 'score', 'correct')
  if (!all(needed %in% names(holdout))) {
    stop('holdout needs columns: ', paste(needed, collapse = ', '))
  }
  h <- holdout[holdout$reference == reference, ]
  if (!nrow(h)) stop('no calibration rows for reference: ', reference)
  pda_iso(h$score, h$correct)(scores)
}

# Mean cell-referenced z-score per marker panel.
# Each gene is centred and scaled across cells, so 0 is the dataset average and a
# positive cluster score means the panel is enriched. Unexpressed genes are
# dropped rather than padded with zero, which would dilute a panel mean.
pda_panel_scores <- function(data, panels) {
  genes <- intersect(unique(unlist(panels)), rownames(data))
  if (length(genes) < 2) stop('fewer than two panel genes in the data')
  sub <- as.matrix(data[genes, , drop = FALSE])
  mu <- rowMeans(sub)
  sdv <- apply(sub, 1, sd)
  keep <- is.finite(sdv) & sdv > 0
  if (!any(keep)) stop('all panel genes have zero variance across cells')
  genes <- genes[keep]
  sub <- sub[keep, , drop = FALSE]
  zc <- (sub - mu[keep]) / sdv[keep]
  out <- vapply(panels, function(g) {
    g <- intersect(g, genes)
    if (length(g) < 2) return(rep(NA_real_, ncol(zc)))
    colMeans(zc[g, , drop = FALSE])
  }, numeric(ncol(zc)))
  colnames(out) <- names(panels)
  rownames(out) <- colnames(data)
  out
}

# Join a cluster-level annotation table to a cluster table by key, never by
# position. Lexicographic factor levels are the usual cause of a silent shift.
pda_merge_by_cluster <- function(cluster_table, annotation_table, key = 'cluster') {
  for (nm in c('cluster_table', 'annotation_table')) {
    x <- get(nm)
    if (!key %in% names(x)) stop(nm, ' has no ', key, ' column')
    if (anyDuplicated(as.character(x[[key]]))) {
      stop(nm, ' has duplicated ', key, ' values')
    }
  }
  # Coerce to character so integer and factor keys join the same way.
  ct <- cluster_table; at <- annotation_table
  ct[[key]] <- as.character(ct[[key]]); at[[key]] <- as.character(at[[key]])
  missing <- setdiff(at[[key]], ct[[key]])
  if (length(missing)) {
    stop('annotation rows have no cluster row: ', paste(missing, collapse = ', '))
  }
  merge(ct, at, by = key, all.x = TRUE, sort = FALSE)
}
