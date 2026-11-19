## Cluster-level audits for lineage questions.
##
## Contract: every function takes plain vectors, matrices or data frames and
## returns a data frame. No object loading, no global state. Random subsampling
## is seeded and only controls cost, never the result.

lt_check_labels <- function(labels, n) {
  if (!is.character(labels) && !is.factor(labels)) {
    stop("labels must be character or factor")
  }
  labels <- as.character(labels)
  if (length(labels) != n) stop("labels length must match the input rows")
  if (anyNA(labels)) stop("labels contain NA")
  if (any(!nzchar(labels))) stop("labels contain empty strings")
  labels
}

lt_check_pairs <- function(pairs, labels) {
  pairs <- as.data.frame(pairs, stringsAsFactors = FALSE)
  if (ncol(pairs) < 2L) stop("pairs needs two columns of cluster labels")
  pairs <- pairs[, 1:2, drop = FALSE]
  names(pairs) <- c("a", "b")
  pairs[] <- lapply(pairs, as.character)
  if (anyNA(pairs$a) || anyNA(pairs$b)) stop("pairs contain NA")
  if (any(pairs$a == pairs$b)) stop("a pair must name two different clusters")
  bad <- setdiff(unique(c(pairs$a, pairs$b)), unique(labels))
  if (length(bad)) {
    stop("pairs name clusters absent from labels: ", paste(bad, collapse = ", "))
  }
  pairs
}

lt_knn_mixing <- function(knn_index, labels, pairs, k = ncol(knn_index)) {
  knn_index <- as.matrix(knn_index)
  if (!is.numeric(knn_index)) stop("knn_index must hold numeric indices")
  labels <- lt_check_labels(labels, nrow(knn_index))
  pairs <- lt_check_pairs(pairs, labels)
  if (k > ncol(knn_index)) stop("k exceeds the neighbour columns")
  k <- as.integer(k)
  out <- lapply(seq_len(nrow(pairs)), function(i) {
    a <- pairs$a[i]
    b <- pairs$b[i]
    ia <- which(labels == a)
    ib <- which(labels == b)
    nb <- matrix(labels[knn_index[ia, seq_len(k), drop = FALSE]], nrow = length(ia))
    na <- matrix(labels[knn_index[ib, seq_len(k), drop = FALSE]], nrow = length(ib))
    data.frame(
      pair = paste(a, b, sep = "->"),
      n_a = length(ia),
      n_b = length(ib),
      mixing_a_to_b = mean(nb == b),
      mixing_b_to_a = mean(na == a),
      stringsAsFactors = FALSE
    )
  })
  do.call(rbind, out)
}

lt_pair_geometry <- function(embedding, labels, pairs, max_cells = 4000L, seed = 1L) {
  embedding <- as.matrix(embedding)
  if (!is.numeric(embedding)) stop("embedding must be numeric")
  labels <- lt_check_labels(labels, nrow(embedding))
  pairs <- lt_check_pairs(pairs, labels)
  set.seed(seed)
  out <- lapply(seq_len(nrow(pairs)), function(i) {
    a <- pairs$a[i]
    b <- pairs$b[i]
    idx <- which(labels %in% c(a, b))
    if (length(idx) > max_cells) idx <- sort(sample(idx, max_cells))
    g <- labels[idx]
    d <- as.matrix(stats::dist(embedding[idx, , drop = FALSE]))
    same <- outer(g, g, "==")
    diag(same) <- NA
    n_same <- rowSums(same, na.rm = TRUE)
    n_other <- rowSums(!same, na.rm = TRUE)
    dist_same <- rowSums(d * same, na.rm = TRUE) / pmax(n_same, 1)
    dist_other <- rowSums(d * (!same), na.rm = TRUE) / pmax(n_other, 1)
    sil <- (dist_other - dist_same) / pmax(dist_same, dist_other)
    sil[!is.finite(sil)] <- 0
    ca <- colMeans(embedding[labels == a, , drop = FALSE])
    cb <- colMeans(embedding[labels == b, , drop = FALSE])
    data.frame(
      pair = paste(a, b, sep = "->"),
      n_a = sum(labels == a),
      n_b = sum(labels == b),
      centroid_distance = sqrt(sum((ca - cb)^2)),
      silhouette = mean(sil, na.rm = TRUE),
      stringsAsFactors = FALSE
    )
  })
  do.call(rbind, out)
}

lt_cluster_jaccard <- function(labels_a, labels_b) {
  if (length(labels_a) != length(labels_b)) {
    stop("label vectors must have equal length")
  }
  labels_a <- lt_check_labels(labels_a, length(labels_a))
  labels_b <- lt_check_labels(labels_b, length(labels_b))
  lev_a <- sort(unique(labels_a))
  lev_b <- sort(unique(labels_b))
  tab <- table(factor(labels_a, lev_a), factor(labels_b, lev_b))
  out <- lapply(lev_a, function(a) {
    inter <- tab[a, ]
    union_n <- rowSums(tab)[a] + colSums(tab) - inter
    j <- ifelse(union_n > 0, inter / union_n, 0)
    best <- which.max(j)
    data.frame(
      cluster = a,
      best_match = lev_b[best],
      jaccard = unname(j[best]),
      stringsAsFactors = FALSE
    )
  })
  do.call(rbind, out)
}

lt_cluster_flow <- function(transition, labels) {
  if (!requireNamespace("Matrix", quietly = TRUE)) stop("Matrix is required")
  if (nrow(transition) != ncol(transition)) stop("transition must be square")
  labels <- lt_check_labels(labels, nrow(transition))
  lev <- sort(unique(labels))
  ind <- Matrix::sparseMatrix(
    i = seq_along(labels), j = match(labels, lev), x = 1,
    dims = c(length(labels), length(lev))
  )
  f <- as.matrix(Matrix::t(ind) %*% transition %*% ind)
  from_n <- as.vector(table(factor(labels, levels = lev)))
  out <- expand.grid(from = lev, to = lev, stringsAsFactors = FALSE)
  out$flow <- as.vector(f)
  out$from_n <- from_n[match(out$from, lev)]
  out$to_n <- from_n[match(out$to, lev)]
  out$flow_per_cell <- ifelse(out$from_n > 0, out$flow / out$from_n, NA_real_)
  out[order(match(out$from, lev), match(out$to, lev)), , drop = FALSE]
}

lt_flow_direction <- function(flow, pairs) {
  need <- c("from", "to", "flow", "flow_per_cell")
  if (!all(need %in% names(flow))) {
    stop("flow needs columns: ", paste(need, collapse = ", "))
  }
  pairs <- as.data.frame(pairs, stringsAsFactors = FALSE)
  names(pairs)[1:2] <- c("a", "b")
  get <- function(from, to, col) {
    v <- flow[[col]][flow$from == from & flow$to == to]
    if (!length(v)) 0 else v[1]
  }
  out <- lapply(seq_len(nrow(pairs)), function(i) {
    a <- as.character(pairs$a[i])
    b <- as.character(pairs$b[i])
    fw <- get(a, b, "flow_per_cell")
    rv <- get(b, a, "flow_per_cell")
    data.frame(
      pair = paste(a, b, sep = "->"),
      from = a,
      to = b,
      forward = get(a, b, "flow"),
      reverse = get(b, a, "flow"),
      forward_per_cell = fw,
      reverse_per_cell = rv,
      D = fw - rv,
      ratio = (fw + 1e-12) / (rv + 1e-12),
      stringsAsFactors = FALSE
    )
  })
  do.call(rbind, out)
}

lt_sign_agreement <- function(flows, pairs) {
  if (!is.list(flows) || is.null(names(flows))) {
    stop("flows must be a named list of flow tables")
  }
  d <- lapply(names(flows), function(s) {
    x <- lt_flow_direction(flows[[s]], pairs)
    x$sample <- s
    x
  })
  d <- do.call(rbind, d)
  out <- lapply(split(d, d$pair), function(x) {
    pos <- sum(x$D > 0)
    neg <- sum(x$D < 0)
    n <- pos + neg
    data.frame(
      pair = x$pair[1],
      n_sample = n,
      n_positive = pos,
      n_negative = neg,
      agreement = if (n) max(pos, neg) / n else NA_real_,
      consistent = n > 0 && (pos == n || neg == n),
      stringsAsFactors = FALSE
    )
  })
  out <- do.call(rbind, out)
  rownames(out) <- NULL
  out
}

lt_bridge_doublets <- function(embedding, labels, pairs, score,
                               max_cells = 4000L, seed = 1L) {
  embedding <- as.matrix(embedding)
  labels <- lt_check_labels(labels, nrow(embedding))
  if (length(score) != nrow(embedding)) {
    stop("score length must match embedding rows")
  }
  if (anyNA(score)) stop("score contains NA")
  pairs <- lt_check_pairs(pairs, labels)
  set.seed(seed)
  out <- lapply(seq_len(nrow(pairs)), function(i) {
    a <- pairs$a[i]
    b <- pairs$b[i]
    ia <- which(labels == a)
    ib <- which(labels == b)
    ca <- colMeans(embedding[ia, , drop = FALSE])
    cb <- colMeans(embedding[ib, , drop = FALSE])
    axis <- cb - ca
    len2 <- sum(axis^2)
    idx <- c(ia, ib)
    if (length(idx) > max_cells) idx <- sort(sample(idx, max_cells))
    x <- embedding[idx, , drop = FALSE]
    centred <- x - matrix(ca, nrow = length(idx), ncol = ncol(x), byrow = TRUE)
    t_axis <- as.vector(centred %*% axis / len2)
    bridge <- t_axis > 0.2 & t_axis < 0.8
    s <- score[idx]
    if (is.logical(s)) {
      tab <- table(factor(bridge, c(FALSE, TRUE)), factor(s, c(FALSE, TRUE)))
      p <- suppressWarnings(stats::fisher.test(tab)$p.value)
      score_b <- if (sum(bridge)) mean(s[bridge]) else NA_real_
      score_o <- if (sum(!bridge)) mean(s[!bridge]) else NA_real_
    } else {
      p <- suppressWarnings(stats::wilcox.test(s[bridge], s[!bridge])$p.value)
      score_b <- if (sum(bridge)) stats::median(s[bridge]) else NA_real_
      score_o <- if (sum(!bridge)) stats::median(s[!bridge]) else NA_real_
    }
    data.frame(
      pair = paste(a, b, sep = "->"),
      n_bridge = sum(bridge),
      n_other = sum(!bridge),
      bridge_score = score_b,
      other_score = score_o,
      ratio = (score_b + 1e-12) / (score_o + 1e-12),
      p = p,
      stringsAsFactors = FALSE
    )
  })
  do.call(rbind, out)
}
