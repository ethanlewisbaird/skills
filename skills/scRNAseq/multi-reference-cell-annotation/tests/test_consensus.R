# Synthetic checks for the multi-reference helpers. No research objects.
source('scripts/per_dataset_annotation.R')

calls <- data.frame(
  cell = paste0('c', 1:6),
  A = c('NB', 'NB', 'INP', 'GMC', NA, 'NB'),
  B = c('NB', 'INP', 'INP', 'GMC', 'NB', 'NB'),
  C = c('INP', 'INP', 'INP', 'GMC', NA, 'NB'),
  cluster = c(0, 0, 0, 1, 1, 1),
  stringsAsFactors = FALSE
)
map <- c(NB = 'neuroblast', INP = 'INP', GMC = 'GMC')
cons <- pda_consensus(calls, c('A', 'B', 'C'), coarse_map = map)
stopifnot(
  identical(cons$consensus[1], 'NB'),
  cons$n_agree[1] == 2L,
  identical(cons$consensus[2], 'INP'),
  cons$n_agree[2] == 2L,
  identical(cons$consensus[4], 'GMC'),
  cons$n_agree[4] == 3L,
  identical(cons$consensus[5], 'NB'),
  cons$n_agree[5] == 1L,
  identical(cons$consensus_coarse[2], 'INP'),
  all(c('A', 'B', 'C') %in% names(cons))
)

# All-missing row and tie behaviour.
tie <- data.frame(cell = c('x', 'y'), A = c('X', 'X'), B = c('Y', NA),
                  stringsAsFactors = FALSE)
tie_cons <- pda_consensus(tie, c('A', 'B'))
stopifnot(tie_cons$consensus[1] %in% c('X', 'Y'), tie_cons$n_agree[1] == 1L)
all_na <- data.frame(cell = 'z', A = NA_character_, B = NA_character_,
                     stringsAsFactors = FALSE)
na_cons <- pda_consensus(all_na, c('A', 'B'))
stopifnot(is.na(na_cons$consensus[1]), na_cons$n_agree[1] == 0L)

# Row order does not change the call per cell.
shuffled <- calls[sample(nrow(calls)), ]
shuffled_cons <- pda_consensus(shuffled, c('A', 'B', 'C'), coarse_map = map)
stopifnot(identical(
  cons$consensus[match(shuffled_cons$cell, cons$cell)],
  shuffled_cons$consensus
))

# Cluster majorities and long-form parsing.
calls$consensus <- cons$consensus
maj <- pda_cluster_majorities(calls, 'cluster', c('A', 'B', 'C'))
stopifnot(
  nrow(maj) == 2L,
  maj$n[maj$cluster == '0'] == 3L,
  grepl('^NB \\(0\\.67\\)$', maj$A[maj$cluster == '0']),
  maj$consensus[maj$cluster == '1'] == 'NB'
)
long <- pda_calls_long(maj, c('A', 'B', 'C'), map)
stopifnot(
  identical(sort(unique(long$reference)),
            sort(c('A', 'B', 'C', 'Per-dataset consensus'))),
  identical(pda_parse_call('NB (0.78)'), 'NB'),
  pda_parse_fraction('NB (0.78)') == 0.78,
  all(!is.na(long$coarse[long$reference != 'Per-dataset consensus'])),
  all(is.na(long$frac[long$reference == 'Per-dataset consensus']))
)

# Missing columns are rejected.
err <- tryCatch(pda_consensus(calls, c('A', 'missing')), error = function(e) TRUE)
stopifnot(isTRUE(err))

# Plot helpers return ggplot objects when ggplot2 is available.
if (requireNamespace('ggplot2', quietly = TRUE)) {
  p <- pda_call_heatmap(long)
  stopifnot(inherits(p, 'ggplot'))
  umap <- data.frame(cell = calls$cell, UMAP_1 = seq_len(6), UMAP_2 = rev(seq_len(6)))
  out <- pda_consensus_umap(umap, calls, c('A', 'B', 'C'), map)
  stopifnot(inherits(out$consensus, 'ggplot'), inherits(out$agreement, 'ggplot'),
            nrow(out$data) == 6L)
}

# Palette refuses recycling.
stopifnot(length(pda_palette(3)) == 3L)
err <- tryCatch(pda_palette(13), error = function(e) TRUE)
stopifnot(isTRUE(err))

cat('all multi-reference helper tests passed\n')
