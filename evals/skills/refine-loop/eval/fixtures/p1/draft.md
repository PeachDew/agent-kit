# Retrying failed requests

It is important to note that network requests can fail for a variety of different reasons, and the implementation of a retry mechanism is something that should be given careful consideration. In order to facilitate the recovery of the client from transient failures, the utilization of exponential backoff is recommended, whereby the waiting period between successive attempts is doubled after each failure, starting from an initial delay of 200 milliseconds and being capped at a maximum of 10 seconds.

Furthermore, the addition of a random jitter to each delay is advisable, since in the absence of jitter, a large number of clients that experienced a failure at the same moment will be retrying in a synchronized fashion, leading to the overloading of the server at exactly the moment when it is attempting recovery. Jitter can be leveraged by selecting a delay at random between zero and the computed backoff value.

It should also be borne in mind that not every error is one that warrants a retry. Errors that are indicative of a problem with the request itself, such as a 400 or a 404 response, will not be resolved by repetition, whereas timeouts, connection resets, and 503 responses are generally considered to be transient in nature. A limit of five attempts in total is a sensible default, after which the error should be surfaced to the caller.
