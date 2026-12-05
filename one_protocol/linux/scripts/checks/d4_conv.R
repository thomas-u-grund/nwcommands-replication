# D4 (R1i, 20000 events, 100 actors): goldfish convergence information per engine.  Usage: Rscript d4_conv.R ENGINE
suppressMessages(library(goldfish)); a <- commandArgs(TRUE); engine <- a[1]; B <- Sys.getenv("BENCH"); source(file.path(B, "scripts", "benchmark", "dynam_sets.R"))
id <- "e20000_n100"; ev <- read.csv(file.path(B, "data", "dynam", paste0(id, "_events.csv"))); ac <- read.csv(file.path(B, "data", "dynam", paste0(id, "_actors.csv")))
actors <- data.frame(label = paste0("A", ac$actor), present = TRUE, group = ac$group, x = ac$x)
events <- data.frame(time = ev$eventtime, sender = paste0("A", ev$sender), receiver = paste0("A", ev$receiver), increment = 1)
net <- defineNetwork(nodes = actors, directed = TRUE); net <- linkEvents(x = net, changeEvent = events, nodes = actors)
dep <- defineDependentEvents(events = events, nodes = actors, defaultNetwork = net)
f <- as.formula(paste("dep ~", dsets$R1i$rhs))
t <- system.time(m <- estimate(f, model = "DyNAM", subModel = "rate", estimationInit = list(engine = engine)))[["elapsed"]]
cat("engine", engine, "secs", t, "\n"); print(str(m$convergence)); cat("nIterations", m$nIterations, "\nll", format(m$logLikelihood, digits = 12), "\nparameters", m$parameters, "\nSE", m$standardErrors, "\n")
print(summary(m)); cat("finalScore/convergence fields:\n"); print(m[setdiff(names(m), c("formula", "names"))][c("convergence")])
