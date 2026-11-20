# Reference-cluster representation helpers.
# These functions describe representation and evidence; the analysis declares the
# design, the matched comparator and the verdict rules before mapping.

rr_align <- function(values, cells, label) {
  if (is.null(names(values))) {
    if (length(values) != length(cells)) stop(label, " must be named or match the cell count.")
    names(values) <- cells
  }
  if (anyDuplicated(names(values))) stop(label, " has duplicated cell names.")
  missing <- setdiff(cells, names(values))
  if (length(missing)) stop(label, " is missing ", length(missing), " cells.")
  values[cells]
}

rr_require_columns <- function(x, columns, label) {
  absent <- setdiff(columns, names(x))
  if (length(absent)) stop(label, " is missing column(s): ", paste(absent, collapse = ", "))
}

rr_sort_labels <- function(x) {
  x <- unique(as.character(x))
  if (length(x) && all(grepl("^[0-9]+$", x))) x[order(as.integer(x))] else sort(x)
}

rr_counts <- function(labels, groups, levels_labels, levels_groups) {
  tab <- table(factor(labels, levels = levels_labels), factor(groups, levels = levels_groups))
  tab <- as.data.frame.matrix(tab)
  tab <- data.frame(label = rownames(tab), tab, check.names = FALSE, stringsAsFactors = FALSE)
  tab
}

rr_fractions <- function(counts) {
  m <- as.matrix(counts[, -1, drop = FALSE])
  sweep(m, 2, pmax(colSums(m), 1), "/")
}

rr_jsd <- function(a, b) {
  if (length(a) != length(b)) stop("Jensen-Shannon distance needs equal-length vectors.")
  m <- (a + b) / 2
  term <- function(x) ifelse(x > 0, x * log2(x / m), 0)
  0.5 * sum(term(a)) + 0.5 * sum(term(b))
}

# Check the design and return the reference/query cell accounting.
rr_check_design <- function(reference, predictions, label = "label", ref_sample = "sample",
                            ref_group = "group", query_sample = "sample",
                            prediction_label = "predicted_label") {
  rr_require_columns(reference, c("cell", label, ref_sample, ref_group), "reference")
  rr_require_columns(predictions, c("cell", query_sample, prediction_label), "predictions")
  if (anyDuplicated(reference$cell)) stop("reference has duplicated cells.")
  if (anyDuplicated(predictions$cell)) stop("predictions has duplicated cells.")
  if (anyNA(reference[[label]])) stop("reference labels contain NA.")
  if (anyNA(predictions[[prediction_label]])) stop("predictions contain NA labels.")
  labels <- rr_sort_labels(reference[[label]])
  groups <- sort(unique(as.character(reference[[ref_group]])))
  unknown <- setdiff(unique(as.character(predictions[[prediction_label]])), labels)
  if (length(unknown)) stop("predicted labels absent from the reference: ", paste(unknown, collapse = ", "))
  list(
    labels = labels,
    groups = groups,
    samples = sort(unique(as.character(predictions[[query_sample]]))),
    reference_counts = rr_counts(reference[[label]], reference[[ref_group]], labels, groups),
    reference_sample_counts = rr_counts(reference[[label]], reference[[ref_sample]],
      labels, sort(unique(as.character(reference[[ref_sample]])))),
    query_counts = rr_counts(predictions[[prediction_label]], predictions[[query_sample]],
      labels, sort(unique(as.character(predictions[[query_sample]]))))
  )
}

# Compare query label composition with a matched and an optional contrast subset.
rr_composition <- function(predictions, reference, matched_group, contrast_group = NULL,
                           label = "label", ref_group = "group",
                           query_sample = "sample", prediction_label = "predicted_label",
                           pseudocount = 0.5) {
  rr_require_columns(reference, c("cell", label, ref_group), "reference")
  rr_require_columns(predictions, c("cell", query_sample, prediction_label), "predictions")
  labels <- rr_sort_labels(reference[[label]])
  unknown <- setdiff(unique(as.character(predictions[[prediction_label]])), labels)
  if (length(unknown)) stop("predicted labels absent from the reference: ", paste(unknown, collapse = ", "))
  groups <- unique(as.character(reference[[ref_group]]))
  if (!matched_group %in% groups) stop("matched_group is absent from the reference.")
  if (!is.null(contrast_group) && !contrast_group %in% groups) stop("contrast_group is absent from the reference.")
  ref_counts <- rr_counts(reference[[label]], reference[[ref_group]], labels, groups)
  query_counts <- rr_counts(predictions[[prediction_label]], predictions[[query_sample]],
    labels, sort(unique(as.character(predictions[[query_sample]]))))
  ref_fraction <- rr_fractions(ref_counts)
  query_fraction <- rr_fractions(query_counts)
  distances <- do.call(rbind, lapply(colnames(query_fraction), function(s) {
    row <- data.frame(query_sample = s, matched_group = matched_group,
      matched_jsd = rr_jsd(query_fraction[, s], ref_fraction[, matched_group]),
      matched_spearman = suppressWarnings(stats::cor(query_fraction[, s],
        ref_fraction[, matched_group], method = "spearman")))
    if (!is.null(contrast_group)) {
      row$contrast_group <- contrast_group
      row$contrast_jsd <- rr_jsd(query_fraction[, s], ref_fraction[, contrast_group])
      row$contrast_spearman <- suppressWarnings(stats::cor(query_fraction[, s],
        ref_fraction[, contrast_group], method = "spearman"))
      row$closer_to_matched <- row$matched_jsd < row$contrast_jsd
    }
    row
  }))
  enrichment <- do.call(rbind, lapply(colnames(query_fraction), function(s) {
    data.frame(label = labels, query_sample = s,
      query_percent = 100 * query_fraction[, s],
      matched_percent = 100 * ref_fraction[, matched_group],
      contrast_percent = if (is.null(contrast_group)) NA_real_ else 100 * ref_fraction[, contrast_group],
      difference_pp = 100 * (query_fraction[, s] - ref_fraction[, matched_group]),
      log2_ratio = log2((query_fraction[, s] + pseudocount) /
        (ref_fraction[, matched_group] + pseudocount)))
  }))
  rownames(enrichment) <- NULL
  list(reference_counts = ref_counts, query_counts = query_counts,
    reference_fractions = ref_fraction, query_fractions = query_fraction,
    distances = distances, enrichment = enrichment)
}

# Confidence and ambiguity summary by any grouping columns.
rr_score_summary <- function(predictions, by = "sample", score = "top_score",
                             margin = "margin", score_floor = 0.5, margin_floor = 0.1) {
  rr_require_columns(predictions, c(by, score), "predictions")
  groups <- do.call(interaction, c(predictions[by], list(drop = TRUE, lex.order = TRUE)))
  out <- do.call(rbind, lapply(split(predictions, groups), function(d) {
    row <- data.frame(n = nrow(d), median_top_score = stats::median(d[[score]]),
      q25_top_score = unname(stats::quantile(d[[score]], 0.25)),
      q75_top_score = unname(stats::quantile(d[[score]], 0.75)),
      fraction_below_score_floor = mean(d[[score]] < score_floor))
    if (margin %in% names(d)) {
      row$median_margin <- stats::median(d[[margin]])
      row$fraction_below_margin_floor <- mean(d[[margin]] < margin_floor)
    }
    cbind(d[1, by, drop = FALSE], row)
  }))
  rownames(out) <- NULL
  out
}

# Query cluster by reference label table, purity, dominant label and entropy.
rr_cluster_crosstab <- function(predictions, cluster, prediction_label = "predicted_label") {
  rr_require_columns(predictions, c("cell", prediction_label), "predictions")
  cluster <- rr_align(cluster, predictions$cell, "cluster")
  labels <- rr_sort_labels(predictions[[prediction_label]])
  clusters <- rr_sort_labels(cluster)
  counts <- table(factor(cluster, levels = clusters),
    factor(predictions[[prediction_label]], levels = labels))
  mat <- as.matrix(counts)
  fractions <- sweep(mat, 1, pmax(rowSums(mat), 1), "/")
  summary <- do.call(rbind, lapply(seq_along(clusters), function(i) {
    p <- fractions[i, ]
    p <- p[p > 0]
    entropy <- if (length(p) > 1) -sum(p * log2(p)) / log2(length(p)) else 0
    data.frame(cluster = clusters[i], cells = sum(mat[i, ]),
      dominant_label = labels[which.max(fractions[i, ])],
      purity = max(fractions[i, ]), n_labels = length(p), entropy = entropy)
  }))
  list(counts = data.frame(cluster = clusters, as.data.frame.matrix(counts),
      check.names = FALSE, stringsAsFactors = FALSE),
    fractions = data.frame(cluster = clusters,
      as.data.frame.matrix(round(fractions, 6)), check.names = FALSE, stringsAsFactors = FALSE),
    summary = summary)
}

# Marker detection in assigned query cells versus the remaining query cells.
rr_marker_concordance <- function(counts, predictions, markers, label = "label",
                                  prediction_label = "predicted_label",
                                  sample = NULL, min_cells = 5L, delta = 0.1) {
  rr_require_columns(markers, c("label", "gene"), "markers")
  rr_require_columns(predictions, c("cell", prediction_label), "predictions")
  if (!inherits(counts, "matrix") && !inherits(counts, "Matrix")) stop("counts must be a matrix.")
  if (is.null(rownames(counts)) || is.null(colnames(counts))) stop("counts needs gene and cell names.")
  if (!is.null(sample) && !sample %in% names(predictions)) stop("sample column is absent from predictions.")
  missing_cells <- setdiff(predictions$cell, colnames(counts))
  if (length(missing_cells)) stop("counts is missing ", length(missing_cells), " prediction cells.")
  labels <- rr_sort_labels(markers$label)
  scopes <- if (is.null(sample)) list(all = rep(TRUE, nrow(predictions))) else
    split(seq_len(nrow(predictions)), as.character(predictions[[sample]]))
  out <- list()
  for (scope in names(scopes)) {
    ix_scope <- scopes[[scope]]
    for (lb in labels) {
      genes <- unique(as.character(markers$gene[as.character(markers$label) == lb]))
      genes <- intersect(genes, rownames(counts))
      own <- ix_scope[as.character(predictions[[prediction_label]][ix_scope]) == lb]
      other <- setdiff(ix_scope, own)
      if (!length(genes) || !length(own) || !length(other)) {
        out[[length(out) + 1L]] <- data.frame(label = lb, scope = scope,
          assigned_cells = length(own), n_markers = length(genes), n_enriched = NA_integer_,
          fraction_enriched = NA_real_, mean_delta = NA_real_)
        next
      }
      own_cells <- predictions$cell[own]
      other_cells <- predictions$cell[other]
      det_own <- Matrix::rowMeans(counts[genes, own_cells, drop = FALSE] > 0)
      det_other <- Matrix::rowMeans(counts[genes, other_cells, drop = FALSE] > 0)
      d <- as.numeric(det_own - det_other)
      out[[length(out) + 1L]] <- data.frame(label = lb, scope = scope,
        assigned_cells = length(own), n_markers = length(genes),
        n_enriched = sum(d >= delta), fraction_enriched = mean(d >= delta),
        mean_delta = mean(d))
    }
  }
  result <- do.call(rbind, out)
  rownames(result) <- NULL
  result
}

# Combine composition, confidence, markers and query clusters into one table.
rr_representation_table <- function(predictions, reference, matched_group,
                                    contrast_group = NULL, markers = NULL,
                                    counts = NULL, cluster = NULL,
                                    label = "label", ref_group = "group",
                                    query_sample = "sample",
                                    prediction_label = "predicted_label",
                                    validation = NULL, expected = NULL,
                                    scope = NULL, attrition = NULL,
                                    definition = NULL, discordance = NULL,
                                    split = NULL, rules = list()) {
  defaults <- list(min_cells = 10L, min_reference_cells = 20L,
    min_median_score = 0.5, score_floor = 0.5,
    min_marker_fraction = 0.5, min_marker_delta = 0.1,
    shift_pp = 5)
  rules <- utils::modifyList(defaults, rules)
  comp <- rr_composition(predictions, reference, matched_group, contrast_group,
    label = label, ref_group = ref_group, query_sample = query_sample,
    prediction_label = prediction_label)
  scores <- rr_score_summary(predictions,
    by = c(query_sample, prediction_label), score = "top_score",
    margin = "margin", score_floor = rules$score_floor)
  names(scores)[names(scores) == prediction_label] <- "label"
  marker_stats <- NULL
  if (!is.null(markers) && !is.null(counts)) {
    marker_stats <- rr_marker_concordance(counts, predictions, markers,
      label = label, prediction_label = prediction_label,
      sample = query_sample, delta = rules$min_marker_delta)
    names(marker_stats)[names(marker_stats) == "scope"] <- query_sample
  }
  crosstab <- if (is.null(cluster)) NULL else rr_cluster_crosstab(predictions, cluster,
    prediction_label = prediction_label)
  labels <- comp$reference_counts$label
  ref_n <- setNames(comp$reference_counts[[matched_group]], labels)
  ref_contrast <- if (is.null(contrast_group)) setNames(rep(NA_integer_, length(labels)), labels) else
    setNames(comp$reference_counts[[contrast_group]], labels)
  out <- comp$enrichment
  out$reference_n_matched <- unname(ref_n[out$label])
  out$reference_n_contrast <- unname(ref_contrast[out$label])
  out$query_n <- mapply(function(lb, s) {
    sum(predictions[[prediction_label]] == lb & predictions[[query_sample]] == s)
  }, out$label, out$query_sample)
  out$median_top_score <- mapply(function(lb, s) {
    v <- scores$median_top_score[scores$label == lb & scores[[query_sample]] == s]
    if (length(v)) v else NA_real_
  }, out$label, out$query_sample)
  out$median_margin <- mapply(function(lb, s) {
    if (!"median_margin" %in% names(scores)) return(NA_real_)
    v <- scores$median_margin[scores$label == lb & scores[[query_sample]] == s]
    if (length(v)) v else NA_real_
  }, out$label, out$query_sample)
  out$fraction_below_score_floor <- mapply(function(lb, s) {
    v <- scores$fraction_below_score_floor[scores$label == lb & scores[[query_sample]] == s]
    if (length(v)) v else NA_real_
  }, out$label, out$query_sample)
  if (!is.null(marker_stats)) {
    out$n_markers <- mapply(function(lb, s) {
      v <- marker_stats$n_markers[marker_stats$label == lb & marker_stats[[query_sample]] == s]
      if (length(v)) v else NA_integer_
    }, out$label, out$query_sample)
    out$fraction_markers_enriched <- mapply(function(lb, s) {
      v <- marker_stats$fraction_enriched[marker_stats$label == lb & marker_stats[[query_sample]] == s]
      if (length(v)) v else NA_real_
    }, out$label, out$query_sample)
    out$mean_marker_delta <- mapply(function(lb, s) {
      v <- marker_stats$mean_delta[marker_stats$label == lb & marker_stats[[query_sample]] == s]
      if (length(v)) v else NA_real_
    }, out$label, out$query_sample)
  } else {
    out$n_markers <- NA_integer_
    out$fraction_markers_enriched <- NA_real_
    out$mean_marker_delta <- NA_real_
  }
  if (!is.null(crosstab)) {
    dominant <- vapply(out$label, function(lb) {
      hit <- which(crosstab$summary$dominant_label == lb)
      if (length(hit)) crosstab$summary$cluster[hit[1]] else NA_character_
    }, character(1))
    out$dominant_query_cluster <- dominant
  }
  out$validation <- if (is.null(validation)) NA_character_ else
    unname(validation[out$label])
  out$expected_n <- NA_real_
  out$obs_exp <- NA_real_
  out$scope_status <- NA_character_
  out$scope_partner <- NA_character_
  out$scope_recall <- NA_real_
  out$scope_purity <- NA_real_
  out$attrition_status <- NA_character_
  out$attrition_delta <- NA_real_
  out$definition_status <- NA_character_
  out$n_discordant_markers <- NA_integer_
  out$discordant_genes <- NA_character_
  out$split_status <- NA_character_
  out$n_material_clusters <- NA_integer_
  out$max_cluster_fraction <- NA_real_
  if (!is.null(expected)) {
    i <- match(paste(out$label, out$query_sample, sep = "\r"),
      paste(expected$label, expected$query_sample, sep = "\r"))
    out$expected_n <- expected$expected_n[i]
    out$obs_exp <- expected$obs_exp[i]
  }
  if (!is.null(scope)) {
    i <- match(out$label, as.character(scope$label))
    out$scope_status <- scope$status[i]
    out$scope_partner <- scope$partner_label[i]
    out$scope_recall <- scope$recall[i]
    out$scope_purity <- scope$purity[i]
  }
  if (!is.null(attrition)) {
    i <- match(out$label, as.character(attrition$label))
    out$attrition_status <- attrition$status[i]
    out$attrition_delta <- attrition$delta[i]
  }
  if (!is.null(definition)) {
    out$definition_status <- unname(definition[as.character(out$label)])
  }
  if (!is.null(discordance)) {
    i <- match(out$label, as.character(discordance$label))
    out$n_discordant_markers <- discordance$n_discordant[i]
    out$discordant_genes <- discordance$discordant_genes[i]
  }
  if (!is.null(split)) {
    i <- match(out$label, as.character(split$label))
    out$split_status <- split$split_status[i]
    out$n_material_clusters <- split$n_material_clusters[i]
    out$max_cluster_fraction <- split$max_cluster_fraction[i]
  }
  out$verdict <- mapply(function(lb, qn, rn, score, frac, diff, val,
                                 sc, def, att, ndisc) {
    if (!is.na(rn) && rn < rules$min_reference_cells) return("limited_reference")
    if (!is.na(val) && identical(as.character(val), "fail")) return("unresolved_validation")
    if (!is.na(sc) && grepl("^merged_with_", sc)) return("indistinct_in_scope")
    if (!is.na(def) && identical(as.character(def), "weak")) return("unresolved_reference_definition")
    if (qn == 0) {
      if (!is.na(att) && identical(as.character(att), "enriched")) return("unresolved_attrition")
      return("not_detected")
    }
    if (qn < rules$min_cells) {
      if (!is.na(att) && identical(as.character(att), "enriched")) return("unresolved_attrition")
      return("unresolved_low_confidence")
    }
    if (is.na(score) || score < rules$min_median_score) return("unresolved_low_confidence")
    if (!is.na(ndisc) && ndisc > 0) return("state_altered")
    if (!is.na(frac) && frac < rules$min_marker_fraction) return("unresolved_low_confidence")
    if (abs(diff) >= rules$shift_pp) return("composition_shifted")
    "supported"
  }, out$label, out$query_n, out$reference_n_matched, out$median_top_score,
    out$fraction_markers_enriched, out$difference_pp, out$validation,
    out$scope_status, out$definition_status, out$attrition_status,
    out$n_discordant_markers, USE.NAMES = FALSE)
  attr(out, "rules") <- rules
  out
}

rr_plot_composition <- function(composition, value = "query_fractions",
                                title = "Reference-label composition",
                                subtitle = "Percent of each sample's cells assigned to each reference label; columns sum to 100%.",
                                show_values = TRUE) {
  if (!requireNamespace("ggplot2", quietly = TRUE)) stop("Install ggplot2.")
  m <- 100 * composition[[value]]
  long <- do.call(rbind, lapply(colnames(m), function(g) {
    data.frame(label = rownames(m), group = g, percent = m[, g],
      stringsAsFactors = FALSE)
  }))
  long$label <- factor(long$label, levels = rownames(m))
  long$group <- factor(long$group, levels = colnames(m))
  p <- ggplot2::ggplot(long, ggplot2::aes(group, label, fill = percent)) +
    ggplot2::geom_tile() +
    ggplot2::scale_fill_gradient(low = "#f7f7f7", high = "#08519c") +
    ggplot2::theme_bw(base_size = 11) +
    ggplot2::labs(title = title, subtitle = subtitle, x = NULL,
      y = "Reference label", fill = "Percent of sample")
  if (show_values) {
    p <- p + ggplot2::geom_text(ggplot2::aes(
      label = ifelse(percent >= 0.5, sprintf("%.0f", percent), "")),
      size = 2.2, colour = "black")
  }
  p
}

rr_plot_crosstab <- function(crosstab,
                             title = "Query-cluster composition",
                             subtitle = "Percent of each query cluster's cells assigned to each reference label; query-cluster columns sum to 100%.",
                             show_values = FALSE, value_min = 20) {
  if (!requireNamespace("ggplot2", quietly = TRUE)) stop("Install ggplot2.")
  m <- crosstab$fractions
  long <- do.call(rbind, lapply(names(m)[-1], function(lb) {
    data.frame(cluster = m$cluster, label = lb, percent = 100 * m[[lb]],
      stringsAsFactors = FALSE)
  }))
  long$label <- factor(long$label, levels = rr_sort_labels(names(m)[-1]))
  long$cluster <- factor(long$cluster, levels = rr_sort_labels(m$cluster))
  p <- ggplot2::ggplot(long, ggplot2::aes(cluster, label, fill = percent)) +
    ggplot2::geom_tile() +
    ggplot2::scale_fill_gradient(low = "#f7f7f7", high = "#08519c") +
    ggplot2::theme_bw(base_size = 11) +
    ggplot2::labs(title = title, subtitle = subtitle, x = "Query cluster",
      y = "Reference label", fill = "Percent of query cluster")
  if (show_values) {
    p <- p + ggplot2::geom_text(ggplot2::aes(
      label = ifelse(percent >= value_min, sprintf("%.0f", percent), "")),
      size = 1.8, colour = "black")
  }
  p
}

rr_plot_cluster_status <- function(status,
                                   title = "Query-cluster status",
                                   subtitle = "Purity is the largest reference-label fraction in the cluster; dashed lines mark purity 0.7 and median score 0.5.") {
  if (!requireNamespace("ggplot2", quietly = TRUE)) stop("Install ggplot2.")
  if (!"partition" %in% names(status)) status$partition <- "all"
  status$partition <- factor(status$partition, levels = unique(status$partition))
  ggplot2::ggplot(status, ggplot2::aes(purity, median_top_score,
    colour = status, size = cells)) +
    ggplot2::geom_point(alpha = 0.85) +
    ggplot2::geom_vline(xintercept = 0.7, linetype = 2, colour = "grey50") +
    ggplot2::geom_hline(yintercept = 0.5, linetype = 2, colour = "grey50") +
    ggplot2::scale_size_area(max_size = 4) +
    ggplot2::facet_wrap(~partition) +
    ggplot2::theme_bw(base_size = 11) +
    ggplot2::labs(title = title, subtitle = subtitle, x = "Purity",
      y = "Median top label score", colour = "Status", size = "Cells")
}

rr_plot_marker_support <- function(markers,
                                   title = "Validated-marker support",
                                   subtitle = "Dot size: percent of validated markers enriched (at least 10 pp); colour: mean detection difference.") {
  if (!requireNamespace("ggplot2", quietly = TRUE)) stop("Install ggplot2.")
  markers$percent_enriched <- 100 * markers$fraction_enriched
  markers$label <- factor(markers$label, levels = rr_sort_labels(markers$label))
  ggplot2::ggplot(markers, ggplot2::aes(scope, label, size = percent_enriched,
    colour = mean_delta)) +
    ggplot2::geom_point() +
    ggplot2::scale_size_area(max_size = 5, limits = c(0, 100)) +
    ggplot2::scale_colour_gradient(low = "grey85", high = "forestgreen") +
    ggplot2::theme_bw(base_size = 11) +
    ggplot2::labs(title = title, subtitle = subtitle, x = NULL,
      y = "Reference label", size = "Percent enriched", colour = "Mean delta")
}

rr_query_cluster_status <- function(predictions, cluster, markers = NULL, counts = NULL,
                                    prediction_label = "predicted_label",
                                    rules = list()) {
  defaults <- list(min_cells = 10L, material_fraction = 0.1,
    purity_high = 0.7, mixed_fraction = 0.2,
    min_median_score = 0.5, min_marker_fraction = 0.5,
    min_marker_delta = 0.1)
  rules <- utils::modifyList(defaults, rules)
  rr_require_columns(predictions, c("cell", prediction_label, "top_score"), "predictions")
  cluster <- rr_align(cluster, predictions$cell, "cluster")
  labels <- rr_sort_labels(predictions[[prediction_label]])
  clusters <- rr_sort_labels(cluster)
  use_markers <- !is.null(markers) && !is.null(counts)
  if (use_markers) {
    rr_require_columns(markers, c("label", "gene"), "markers")
    if (!inherits(counts, "matrix") && !inherits(counts, "Matrix")) stop("counts must be a matrix.")
    if (!all(predictions$cell %in% colnames(counts))) stop("counts is missing prediction cells.")
  }
  out <- do.call(rbind, lapply(clusters, function(cl) {
    ix <- which(cluster == cl)
    frac <- table(factor(predictions[[prediction_label]][ix], levels = labels)) / length(ix)
    ord <- order(frac, decreasing = TRUE)
    dominant <- labels[ord[1]]
    purity <- as.numeric(frac[ord[1]])
    second_label <- if (length(labels) > 1) labels[ord[2]] else NA_character_
    second_fraction <- if (length(labels) > 1) as.numeric(frac[ord[2]]) else 0
    material <- frac[frac > 0]
    entropy <- if (length(material) > 1) -sum(material * log2(material)) / log2(length(labels)) else 0
    score <- stats::median(predictions$top_score[ix])
    margin <- if ("margin" %in% names(predictions)) stats::median(predictions$margin[ix]) else NA_real_
    marker_fraction <- NA_real_
    n_markers <- NA_integer_
    if (use_markers) {
      genes <- unique(as.character(markers$gene[as.character(markers$label) == dominant]))
      genes <- intersect(genes, rownames(counts))
      other <- setdiff(predictions$cell, predictions$cell[ix])
      if (length(genes) && length(other)) {
        det_own <- Matrix::rowMeans(counts[genes, predictions$cell[ix], drop = FALSE] > 0)
        det_other <- Matrix::rowMeans(counts[genes, other, drop = FALSE] > 0)
        d <- as.numeric(det_own - det_other)
        n_markers <- length(genes)
        marker_fraction <- mean(d >= rules$min_marker_delta)
      }
    }
    status <- if (length(ix) < rules$min_cells) {
      "limited_cluster"
    } else if (score < rules$min_median_score && purity < 0.5) {
      "not_explained_by_reference"
    } else if (score < rules$min_median_score ||
               (!is.na(marker_fraction) && marker_fraction < rules$min_marker_fraction)) {
      "unresolved"
    } else if (purity >= rules$purity_high) {
      "reference_dominated"
    } else if (second_fraction >= rules$mixed_fraction) {
      "mixed_reference"
    } else {
      "unresolved"
    }
    reason <- switch(status,
      limited_cluster = paste("fewer than", rules$min_cells, "cells"),
      not_explained_by_reference = "diffuse assignment with low score",
      unresolved = if (score < rules$min_median_score) "low median score" else
        "weak marker support or no dominant pair",
      reference_dominated = paste("label", dominant, "at", round(purity, 2)),
      mixed_reference = paste("labels", dominant, "and", second_label, "at",
        round(purity, 2), "and", round(second_fraction, 2)))
    data.frame(cluster = cl, cells = length(ix), dominant_label = dominant,
      purity = purity, second_label = second_label, second_fraction = second_fraction,
      n_labels_material = sum(frac >= rules$material_fraction), entropy = entropy,
      median_top_score = score, median_margin = margin, n_markers = n_markers,
      fraction_markers_enriched = marker_fraction, status = status,
      reason = reason, stringsAsFactors = FALSE)
  }))
  rownames(out) <- NULL
  attr(out, "rules") <- rules
  out
}

rr_signature_scores <- function(counts, markers, label = "label", gene = "gene") {
  rr_require_columns(markers, c(label, gene), "markers")
  if (!inherits(counts, "matrix") && !inherits(counts, "Matrix")) stop("counts must be a matrix.")
  out <- do.call(rbind, lapply(rr_sort_labels(markers[[label]]), function(lb) {
    genes <- intersect(unique(as.character(markers[[gene]][as.character(markers[[label]]) == lb])),
      rownames(counts))
    if (!length(genes)) return(NULL)
    data.frame(cell = colnames(counts), label = lb,
      score = as.numeric(Matrix::colMeans(counts[genes, , drop = FALSE])),
      n_genes = length(genes), stringsAsFactors = FALSE)
  }))
  if (is.null(out)) stop("No marker genes matched the count matrix.")
  rownames(out) <- NULL
  out
}

rr_expected_counts <- function(predictions, reference, matched_group,
                               label = "label", ref_group = "group",
                               query_sample = "sample",
                               prediction_label = "predicted_label") {
  rr_require_columns(predictions, c(query_sample, prediction_label), "predictions")
  rr_require_columns(reference, c(label, ref_group), "reference")
  labels <- rr_sort_labels(reference[[label]])
  samples <- rr_sort_labels(predictions[[query_sample]])
  ref_n <- table(factor(reference[[label]], levels = labels))
  matched_n <- table(factor(reference[[label]][reference[[ref_group]] == matched_group],
    levels = labels))
  if (sum(matched_n) == 0) stop("No reference cells in matched_group.")
  matched_fraction <- as.numeric(matched_n) / sum(matched_n)
  out <- do.call(rbind, lapply(samples, function(s) {
    ix <- predictions[[query_sample]] == s
    n <- sum(ix)
    observed <- table(factor(predictions[[prediction_label]][ix], levels = labels))
    data.frame(query_sample = s, label = labels,
      reference_n = as.integer(ref_n),
      reference_n_matched = as.integer(matched_n),
      reference_fraction = matched_fraction,
      query_cells = n,
      expected_n = matched_fraction * n,
      observed_n = as.integer(observed),
      obs_exp = ifelse(matched_fraction > 0,
        as.numeric(observed) / (matched_fraction * n), NA_real_),
      stringsAsFactors = FALSE)
  }))
  rownames(out) <- NULL
  out
}

rr_scope_adequacy <- function(full_labels, matched, refit_labels,
                              min_purity = 0.7, min_recall = 0.7,
                              min_reference_cells = 20L) {
  if (is.null(names(full_labels))) stop("full_labels must be named by cell.")
  if (is.logical(matched)) {
    if (length(matched) != length(full_labels)) stop("matched must align with full_labels.")
    matched_cells <- names(full_labels)[matched]
  } else {
    matched_cells <- intersect(as.character(matched), names(full_labels))
  }
  if (!length(matched_cells)) stop("No matched reference cells.")
  if (is.null(names(refit_labels))) stop("refit_labels must be named by cell.")
  refit <- refit_labels[intersect(names(refit_labels), matched_cells)]
  if (!length(refit)) stop("No refit labels for the matched cells.")
  labels <- rr_sort_labels(full_labels)
  out <- do.call(rbind, lapply(labels, function(lb) {
    cells <- matched_cells[as.character(full_labels[matched_cells]) == lb]
    n_matched <- length(cells)
    n_full <- sum(as.character(full_labels) == lb)
    if (!n_matched) {
      return(data.frame(label = lb, n_full = n_full, n_matched = 0L,
        matched_fraction = 0, recall = NA_real_, purity = NA_real_,
        best_refit_cluster = NA_character_, partner_label = NA_character_,
        partner_fraction = NA_real_, status = "limited",
        reason = "no matched cells", stringsAsFactors = FALSE))
    }
    tab <- table(factor(refit[intersect(names(refit), cells)]))
    best <- names(tab)[which.max(tab)]
    recall <- as.numeric(max(tab)) / n_matched
    members <- names(refit)[refit == best]
    member_labels <- as.character(full_labels[members])
    purity <- mean(member_labels == lb)
    other <- table(factor(member_labels[member_labels != lb]))
    partner <- if (length(other)) names(other)[which.max(other)] else NA_character_
    partner_fraction <- if (length(other)) as.numeric(max(other)) / length(members) else 0
    if (!is.na(purity) && purity >= min_purity && recall >= min_recall) {
      status <- "distinct"; reason <- "recovered as its own refit cluster"
    } else if (!is.na(purity) && purity < min_purity && recall >= min_recall) {
      status <- paste0("merged_with_", partner)
      reason <- paste("shares its refit cluster with", partner)
    } else if (!is.na(purity) && purity >= min_purity && recall < min_recall) {
      status <- "fragmented"; reason <- "split across refit clusters"
    } else {
      status <- "unstable"; reason <- "split and mixed"
    }
    if (n_matched < min_reference_cells) {
      status <- "limited"; reason <- "fewer matched cells than min_reference_cells"
    }
    data.frame(label = lb, n_full = n_full, n_matched = n_matched,
      matched_fraction = n_matched / length(matched_cells),
      recall = recall, purity = purity, best_refit_cluster = best,
      partner_label = partner, partner_fraction = partner_fraction,
      status = status, reason = reason, stringsAsFactors = FALSE)
  }))
  rownames(out) <- NULL
  attr(out, "rules") <- list(min_purity = min_purity, min_recall = min_recall,
    min_reference_cells = min_reference_cells)
  out
}

rr_attrition_check <- function(scores, retained, label = "label",
                               score_col = "score", min_delta = 0.1) {
  rr_require_columns(scores, c("cell", label, score_col), "scores")
  if (is.logical(retained)) {
    if (is.null(names(retained))) stop("retained must be named by cell.")
    retained_cells <- names(retained)[retained]
  } else {
    retained_cells <- as.character(retained)
  }
  scores$retained <- scores$cell %in% retained_cells
  out <- do.call(rbind, lapply(rr_sort_labels(scores[[label]]), function(lb) {
    d <- scores[scores[[label]] == lb, , drop = FALSE]
    r <- d[[score_col]][d$retained]
    e <- d[[score_col]][!d$retained]
    if (!length(r) || !length(e)) {
      return(data.frame(label = lb, n_retained = length(r), n_excluded = length(e),
        median_retained = if (length(r)) stats::median(r) else NA_real_,
        median_excluded = if (length(e)) stats::median(e) else NA_real_,
        delta = NA_real_, status = "not_assessed",
        reason = "no retained or excluded cells", stringsAsFactors = FALSE))
    }
    delta <- stats::median(e) - stats::median(r)
    data.frame(label = lb, n_retained = length(r), n_excluded = length(e),
      median_retained = stats::median(r), median_excluded = stats::median(e),
      delta = delta,
      status = if (delta >= min_delta) "enriched" else "not_enriched",
      reason = if (delta >= min_delta)
        "excluded cells score higher than retained" else
        "excluded cells do not score higher than retained",
      stringsAsFactors = FALSE)
  }))
  rownames(out) <- NULL
  attr(out, "rules") <- list(min_delta = min_delta)
  out
}

rr_marker_discordance <- function(counts, predictions, markers, reference_detection,
                                  label = "label", gene = "gene",
                                  prediction_label = "predicted_label",
                                  ref_min = 0.5, query_max = 0.1) {
  rr_require_columns(predictions, c("cell", prediction_label), "predictions")
  rr_require_columns(markers, c(label, gene), "markers")
  rr_require_columns(reference_detection, c(label, gene, "detection"), "reference_detection")
  if (!all(predictions$cell %in% colnames(counts))) stop("counts is missing prediction cells.")
  out <- do.call(rbind, lapply(rr_sort_labels(markers[[label]]), function(lb) {
    genes <- intersect(unique(as.character(markers[[gene]][as.character(markers[[label]]) == lb])),
      rownames(counts))
    cells <- predictions$cell[predictions[[prediction_label]] == lb]
    ref <- reference_detection[as.character(reference_detection[[label]]) == lb, , drop = FALSE]
    ref <- ref[match(genes, as.character(ref[[gene]])), , drop = FALSE]
    ok <- !is.na(ref$detection)
    if (!length(genes) || !any(ok) || !length(cells)) {
      return(data.frame(label = lb, n_markers = length(genes), n_assessed = sum(ok),
        n_discordant = NA_integer_, discordant_genes = NA_character_,
        status = "not_assessed", stringsAsFactors = FALSE))
    }
    genes <- genes[ok]; ref_det <- ref$detection[ok]
    query_det <- as.numeric(Matrix::rowMeans(counts[genes, cells, drop = FALSE] > 0))
    hit <- ref_det >= ref_min & query_det <= query_max
    data.frame(label = lb, n_markers = length(genes), n_assessed = length(genes),
      n_discordant = sum(hit),
      discordant_genes = if (any(hit)) paste(genes[hit], collapse = ";") else "",
      status = if (any(hit)) "discordant" else "concordant",
      stringsAsFactors = FALSE)
  }))
  rownames(out) <- NULL
  attr(out, "rules") <- list(ref_min = ref_min, query_max = query_max)
  out
}

rr_reference_label_split <- function(predictions, cluster,
                                     prediction_label = "predicted_label",
                                     rules = list()) {
  defaults <- list(min_cells = 10L, material_fraction = 0.1,
    majority_fraction = 0.7, split_fraction = 0.2)
  rules <- utils::modifyList(defaults, rules)
  rr_require_columns(predictions, c("cell", prediction_label), "predictions")
  cluster <- rr_align(cluster, predictions$cell, "cluster")
  labels <- rr_sort_labels(predictions[[prediction_label]])
  clusters <- rr_sort_labels(cluster)
  out <- do.call(rbind, lapply(labels, function(lb) {
    ix <- which(predictions[[prediction_label]] == lb)
    if (!length(ix)) return(NULL)
    share <- table(factor(cluster[ix], levels = clusters)) / length(ix)
    ord <- order(share, decreasing = TRUE)
    max_fraction <- as.numeric(share[ord[1]])
    material <- clusters[share >= rules$material_fraction]
    status <- if (length(ix) < rules$min_cells) {
      "limited_reference"
    } else if (max_fraction >= rules$majority_fraction) {
      "single_cluster"
    } else if (sum(share >= rules$split_fraction) >= 2) {
      "split"
    } else {
      "diffuse"
    }
    data.frame(label = lb, query_cells = length(ix), n_clusters = sum(share > 0),
      n_material_clusters = sum(share >= rules$material_fraction),
      dominant_cluster = clusters[ord[1]], max_cluster_fraction = max_fraction,
      material_clusters = paste(material, collapse = ";"), split_status = status,
      stringsAsFactors = FALSE)
  }))
  rownames(out) <- NULL
  attr(out, "rules") <- rules
  out
}
