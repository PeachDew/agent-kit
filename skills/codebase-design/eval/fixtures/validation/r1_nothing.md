I reviewed the package. The design is reasonable for its size: `run_example` reads in order, `make_optimizer` dispatches cleanly, and `LoggingSink` adapts the logger.

No functions or classes have design problems worth changing. `compute_metrics`, `fit_model` and `RunDirectory` are fine as they are.
