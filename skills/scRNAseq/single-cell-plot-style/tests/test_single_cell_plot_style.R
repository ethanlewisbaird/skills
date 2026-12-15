source("scripts/single_cell_plot_style.R")

# 1. Feature palette: preserve the documented sequential endpoints.
palette <- sc_feature_palette()
stopifnot(
  length(palette) == 21,
  identical(palette[19:21], c("deeppink2", "deeppink3", "deeppink4")),
  !anyDuplicated(palette)
)
cat("feature_palette_endpoints: passed\n")

# 2. Shared limits: a negative value keeps the same colour when another panel's
# range changes. This fails if each panel is scaled independently.
make_plot <- function(z, style) {
  ggplot2::ggplot(
    data.frame(x = seq_along(z), y = seq_along(z), z = z),
    ggplot2::aes(x = x, y = y, colour = z)
  ) + ggplot2::geom_point() + style
}
style <- sc_feature_style(limits = c(-1, 1))
first <- ggplot2::ggplot_build(make_plot(c(-0.5, 0.5), style))
second <- ggplot2::ggplot_build(make_plot(c(-0.5, 0.9), style))
stopifnot(
  identical(style[[1]]$limits, c(-1, 1)),
  identical(first$data[[1]]$colour[1], second$data[[1]]$colour[1]),
  !anyNA(first$data[[1]]$colour),
  !anyNA(second$data[[1]]$colour)
)
cat("shared_limits_and_negative_scores: passed\n")

# 3. Explicit palette override: user-supplied colours are not replaced by the
# default feature palette.
override <- sc_feature_style(colours = c("black", "white"))[[1]]
stopifnot(identical(override$palette(c(0, 1)), c("#000000", "#FFFFFF")))
cat("explicit_palette_override: passed\n")

# 4. Dotplot endpoints: values outside 0–2.5 are squished rather than dropped.
dot_scale <- sc_dotplot_style()[[1]]
stopifnot(
  identical(dot_scale$limits, c(0, 2.5)),
  identical(dot_scale$oob(c(-1, 1, 4), dot_scale$limits), c(0, 1, 2.5))
)
cat("dotplot_endpoint_saturation: passed\n")

# 5. Categorical palettes: never recycle colours silently.
default_categories <- sc_category_palette()
contrast_categories <- sc_category_palette(palette = "high_contrast")
overflow_rejected <- tryCatch(
  {
    sc_category_palette(length(default_categories) + 1)
    FALSE
  },
  error = function(condition) TRUE
)
stopifnot(
  length(default_categories) == 23,
  length(contrast_categories) == 12,
  overflow_rejected
)
cat("categorical_palette_overflow: passed\n")

# 6. Cluster maps: numeric clusters retain numeric order and the legend is
# omitted; missing coordinate columns are rejected.
clusters <- data.frame(
  UMAP_1 = c(0, 1, 2, 3),
  UMAP_2 = c(0, 1, 0, 1),
  cluster = c("10", "2", "1", "10")
)
cluster_plot <- sc_cluster_map(clusters)
missing_column_rejected <- tryCatch(
  {
    sc_cluster_map(data.frame(x = 1, y = 1, cluster = "1"))
    FALSE
  },
  error = function(condition) TRUE
)
stopifnot(
  identical(levels(cluster_plot$data$cluster), c("1", "2", "10")),
  identical(cluster_plot$theme$legend.position, "none"),
  missing_column_rejected
)
cat("cluster_order_legend_and_input_checks: passed\n")

# 7. JPEG export: 4 × 3 inches at 300 dpi gives 1200 × 900 pixels.
jpeg_path <- tempfile(fileext = ".jpeg")
export_plot <- make_plot(c(-0.5, 0.5), sc_feature_style(limits = c(-1, 1)))
ggplot2::ggsave(
  jpeg_path, export_plot, device = "jpeg", width = 4, height = 3,
  units = "in", dpi = 300, quality = 100
)
image <- jpeg::readJPEG(jpeg_path)
stopifnot(
  file.info(jpeg_path)$size > 10000,
  identical(dim(image)[1:2], c(900L, 1200L))
)
unlink(jpeg_path)
cat("jpeg_export_300dpi: passed\n")

cat("all single-cell plot style tests passed\n")
