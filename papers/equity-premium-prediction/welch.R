# Runs the script that Ivo Welch published, unchanged, on the file it expects, and saves its forecast errors by year.
# The script needs two helpers of his own, which are not on his page: the environment `iaw` and the function `last`.
# Rscript welch.R <his script> <file to write>, in a folder that holds goyal-welch-a.csv
arguments <- commandArgs(trailingOnly = TRUE)
iaw <- new.env(parent = emptyenv())
iaw$residuals <- stats::residuals
iaw$pdf.end <- function() invisible(grDevices::dev.off())
last <- function(x, n) utils::tail(x, n)
source(arguments[1])
kept <- plotwork[-1, c("yyyy", "is.xyresid", "is.meanresid", "oos.xyresid", "oos.meanresid")]  # the first row is only the origin of his plot
write.csv(format(kept, digits = 17), arguments[2], row.names = FALSE, quote = FALSE)
