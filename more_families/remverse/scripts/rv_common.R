# Shared helpers: data reading, effect formulas for the remverse side.  Env: BENCH (data), R_LIBS_USER (remverse lib first).
suppressMessages({library(remify); library(remstats); library(remstimate)})
B <- Sys.getenv("BENCH", file.path(Sys.getenv("HOME"), "nwtest/one"))
# remstats formulas matching the relevent / nwrem sets (see EFFECT_MATCHING.md)
fml <- list(
 S1_nodsnd_nidrec = ~ outdegreeSender(scaling="prop") + indegreeReceiver(scaling="prop"),
 S3_degree4_inertia = ~ outdegreeSender(scaling="prop") + indegreeReceiver(scaling="prop") + indegreeSender(scaling="prop") + outdegreeReceiver(scaling="prop") + inertia(scaling="prop") + reciprocity(scaling="prop"),
 S2_degree4 = ~ outdegreeSender(scaling="prop") + indegreeReceiver(scaling="prop") + indegreeSender(scaling="prop") + outdegreeReceiver(scaling="prop"),
 S4_recency = ~ outdegreeSender(scaling="prop") + indegreeReceiver(scaling="prop") + rrankSend() + rrankReceive(),
 S5_covariates = NULL)  # built per call (attributes are passed inside the effect functions)
# CovInt: relevent/nwrem use x_j + x_k, remstats average() = (x_j + x_k)/2, so coef(average) = 2 * coef(CovInt); handled in check/output code.
# map remstats statistic names -> relevent/nwrem names
nmap <- c(outdegreeSender="NODSnd", indegreeReceiver="NIDRec", indegreeSender="NIDSnd", outdegreeReceiver="NODRec", inertia="FrPSndSnd", reciprocity="FrRecSnd", rrankSend="RSndSnd", rrankReceive="RRecSnd", send_covsnd="CovSnd", receive_covrec="CovRec", average_covint="CovInt")
rd <- function(id) { ev <- read.csv(file.path(B, "data", "rem", paste0(id, "_events.csv"))); cv <- read.csv(file.path(B, "data", "rem", paste0(id, "_cov.csv"))); list(ev=ev, cv=cv) }
# one pipeline run; timed pieces returned separately.  d = rd(id).
pipeline <- function(d, st, first = 1) {
  n <- nrow(d$cv); el <- data.frame(time = d$ev$eventtime, actor1 = as.character(d$ev$sender), actor2 = as.character(d$ev$receiver))
  attr <- if (st == "S5_covariates") data.frame(name = as.character(seq_len(n)), time = 0, covsnd = d$cv$covsnd, covrec = d$cv$covrec, covint = d$cv$covint) else NULL
  t0 <- proc.time()[["elapsed"]]
  reh <- remify(el, directed = TRUE, ordinal = TRUE, model = "tie", actors = as.character(seq_len(n)), riskset = "full")
  t1 <- proc.time()[["elapsed"]]
  f <- if (st == "S5_covariates") eval(bquote(~ outdegreeSender(scaling="prop") + indegreeReceiver(scaling="prop") + send("covsnd", attr_actors = .(attr)) + receive("covrec", attr_actors = .(attr)) + average("covint", attr_actors = .(attr)))) else fml[[st]]
  stt <- remstats(reh, tie_effects = f, first = first)
  t2 <- proc.time()[["elapsed"]]
  fit <- remstimate(reh, stt, approach = "frequentist", method = "MLE", ncores = 1L)
  t3 <- proc.time()[["elapsed"]]
  list(reh = reh, stats = stt, fit = fit, t_remify = t1 - t0, t_remstats = t2 - t1, t_remstimate = t3 - t2)
}
