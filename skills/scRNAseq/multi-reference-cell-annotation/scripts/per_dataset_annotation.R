# Reusable helpers for multi-reference cell annotation.
# Deterministic functions only: no research objects are loaded or written here.

pda_palette <- function(n) {
  cols <- c(
    '#0072B2', '#D55E00', '#009E73', '#CC79A7', '#E69F00', '#56B4E9',
    '#F0E442', '#000000', '#7570B3', '#A6761D', '#666666', '#E7298A'
  )
  if (n > length(cols)) stop('pda_palette supports at most ', length(cols), ' categories')
  cols[seq_len(n)]
}

pda_parse_call <- function(x) sub(' \\(.*', '', x)
pda_parse_fraction <- function(x) as.numeric(sub('.*\\(([0-9.]+)\\)', '\\1', x))

# Map a query to one labelled reference. Returns one row per query cell.
# The reference must carry counts/data in its RNA assay and the label column.
pda_map_reference <- function(reference, query, label_col, features = NULL,
                              dims = 1:30, seed = 42, verbose = FALSE) {
  if (!inherits(reference, 'Seurat') || !inherits(query, 'Seurat')) {
    stop('reference and query must be Seurat objects')
  }
  if (!label_col %in% colnames(reference[[]])) {
    stop('label_col not found in reference metadata: ', label_col)
  }
  if (!'RNA' %in% Assays(reference) || !'RNA' %in% Assays(query)) {
    stop('both objects need an RNA assay')
  }
  set.seed(seed)
  reference <- NormalizeData(reference, verbose = verbose)
  reference <- FindVariableFeatures(reference, nfeatures = 3000, verbose = verbose)
  features <- if (is.null(features)) VariableFeatures(reference) else
    intersect(features, rownames(reference))
  if (!length(features)) stop('no shared variable features')
  reference <- ScaleData(reference, features = features, verbose = verbose)
  reference <- RunPCA(reference, features = features, npcs = max(dims),
                      seed.use = seed, verbose = verbose)
  common <- intersect(rownames(reference), rownames(query))
  if (length(common) < 100) stop('fewer than 100 shared genes')
  q <- subset(query, features = common)
  q <- NormalizeData(q, verbose = verbose)
  anchors <- FindTransferAnchors(
    reference = reference, query = q, reference.assay = 'RNA', query.assay = 'RNA',
    normalization.method = 'LogNormalize', reduction = 'pcaproject',
    reference.reduction = 'pca', features = features, dims = dims, verbose = verbose
  )
  pred <- TransferData(anchorset = anchors, refdata = as.character(reference[[label_col]][, 1]),
                       dims = dims, verbose = verbose)
  data.frame(cell = rownames(pred), predicted = as.character(pred$predicted.id),
             score = pred$prediction.score.max, stringsAsFactors = FALSE)
}

# Combine one call column per reference into a cell-level consensus.
# Ties are resolved by the table's ordering; record the tie rule in the analysis.
pda_consensus <- function(calls, dataset_cols, coarse_map = NULL,
                          consensus_col = 'consensus') {
  missing <- setdiff(c(dataset_cols, 'cell'), names(calls))
  if (length(missing)) stop('missing columns: ', paste(missing, collapse = ', '))
  mat <- as.matrix(calls[, dataset_cols, drop = FALSE])
  modal <- apply(mat, 1, function(v) {
    v <- v[!is.na(v)]
    if (!length(v)) return(NA_character_)
    names(sort(table(v), decreasing = TRUE))[1]
  })
  out <- data.frame(
    cell = calls$cell, consensus = modal,
    n_agree = rowSums(mat == modal, na.rm = TRUE),
    n_datasets = rowSums(!is.na(mat)), stringsAsFactors = FALSE
  )
  out <- cbind(calls[, dataset_cols, drop = FALSE], out)
  if (!is.null(coarse_map)) out$consensus_coarse <- unname(coarse_map[out$consensus])
  out[[consensus_col]] <- out$consensus
  out
}

# Per-cluster majority call and within-cluster fraction for each reference.
pda_cluster_majorities <- function(calls, cluster_col, dataset_cols,
                                   consensus_col = 'consensus') {
  if (!cluster_col %in% names(calls)) stop('cluster column not found: ', cluster_col)
  if (!consensus_col %in% names(calls)) stop('consensus column not found: ', consensus_col)
  groups <- split(calls, calls[[cluster_col]])
  rows <- lapply(groups, function(g) {
    r <- data.frame(cluster = as.character(g[[cluster_col]][1]), n = nrow(g),
                    stringsAsFactors = FALSE)
    for (ds in dataset_cols) {
      t <- sort(table(g[[ds]]), decreasing = TRUE)
      r[[ds]] <- sprintf('%s (%.2f)', names(t)[1], as.numeric(t[1]) / nrow(g))
    }
    t2 <- sort(table(g[[consensus_col]]), decreasing = TRUE)
    r$consensus <- names(t2)[1]
    r
  })
  out <- do.call(rbind, rows)
  out[order(suppressWarnings(as.integer(out$cluster)), out$cluster), ]
}

# Long form for the cluster x reference heatmap.
pda_calls_long <- function(majorities, dataset_cols, coarse_map,
                           consensus_col = 'consensus') {
  long <- do.call(rbind, lapply(dataset_cols, function(ds) {
    data.frame(cluster = majorities$cluster, reference = ds,
               value = majorities[[ds]], stringsAsFactors = FALSE)
  }))
  long$fine <- pda_parse_call(long$value)
  long$frac <- pda_parse_fraction(long$value)
  long$coarse <- unname(coarse_map[long$fine])
  cons <- data.frame(
    cluster = majorities$cluster, reference = 'Per-dataset consensus',
    value = majorities[[consensus_col]], fine = majorities[[consensus_col]],
    frac = NA_real_, coarse = unname(coarse_map[majorities[[consensus_col]]]),
    stringsAsFactors = FALSE
  )
  long <- rbind(
    long[, c('cluster', 'reference', 'fine', 'frac', 'coarse')],
    cons[, c('cluster', 'reference', 'fine', 'frac', 'coarse')]
  )
  long$label <- ifelse(is.na(long$frac), long$fine,
                       sprintf('%s\n%.2f', long$fine, long$frac))
  long
}

# Categorical cluster x reference call heatmap.
pda_call_heatmap <- function(long, title = 'Per-dataset calls by cluster',
                             subtitle = 'Majority per-cell call per reference; text shows fine call and within-cluster fraction.',
                             x = NULL, y = 'Cluster') {
  if (!requireNamespace('ggplot2', quietly = TRUE)) stop('ggplot2 is required')
  long <- as.data.frame(long)
  long$cluster <- factor(long$cluster,
                         levels = sort(unique(as.integer(as.character(long$cluster)))))
  long$reference <- factor(long$reference,
                           levels = c(setdiff(unique(as.character(long$reference)),
                                               'Per-dataset consensus'),
                                      'Per-dataset consensus'))
  n <- length(unique(long$coarse))
  ggplot2::ggplot(long, ggplot2::aes(reference, cluster, fill = coarse)) +
    ggplot2::geom_tile(colour = 'white', linewidth = 0.4) +
    ggplot2::geom_text(ggplot2::aes(label = label), size = 2.3, lineheight = 0.85) +
    ggplot2::scale_fill_manual(values = pda_palette(n), name = 'Coarse call') +
    ggplot2::scale_y_discrete(limits = rev) +
    ggplot2::labs(title = title, subtitle = subtitle, x = x, y = y) +
    ggplot2::theme_bw(base_size = 10) +
    ggplot2::theme(axis.text.x = ggplot2::element_text(angle = 30, hjust = 1),
                   panel.grid = ggplot2::element_blank())
}

# Query UMAP of consensus and of the number of references agreeing.
pda_consensus_umap <- function(umap, calls, dataset_cols, coarse_map,
                               x = 'UMAP_1', y = 'UMAP_2') {
  if (!requireNamespace('ggplot2', quietly = TRUE)) stop('ggplot2 is required')
  d <- merge(umap, calls, by = 'cell')
  for (ds in dataset_cols) d[[paste0(ds, '_coarse')]] <- unname(coarse_map[d[[ds]]])
  cc <- paste0(dataset_cols, '_coarse')
  d$modal <- apply(d[, cc, drop = FALSE], 1, function(v) {
    v <- v[!is.na(v)]
    if (!length(v)) NA_character_ else names(sort(table(v), decreasing = TRUE))[1]
  })
  d$agreement <- rowSums(d[, cc, drop = FALSE] == d$modal, na.rm = TRUE)
  d$consensus_coarse <- unname(coarse_map[d$consensus])
  d <- d[!is.na(d$consensus_coarse) & !is.na(d$agreement), ]
  p1 <- ggplot2::ggplot(d, ggplot2::aes(.data[[x]], .data[[y]], colour = consensus_coarse)) +
    ggplot2::geom_point(size = 0.5, alpha = 0.9) +
    ggplot2::scale_colour_manual(values = pda_palette(length(unique(d$consensus_coarse))),
                                 name = 'Consensus') +
    ggplot2::coord_fixed() + ggplot2::theme_void(base_size = 10) +
    ggplot2::ggtitle('Per-dataset consensus')
  p2 <- ggplot2::ggplot(d, ggplot2::aes(.data[[x]], .data[[y]],
                                        colour = factor(agreement, levels = sort(unique(agreement))))) +
    ggplot2::geom_point(size = 0.5, alpha = 0.9) +
    ggplot2::scale_colour_manual(values = pda_palette(length(unique(d$agreement))),
                                 name = 'References agreeing') +
    ggplot2::coord_fixed() + ggplot2::theme_void(base_size = 10) +
    ggplot2::ggtitle('Agreement across references')
  list(consensus = p1, agreement = p2, data = d)
}
